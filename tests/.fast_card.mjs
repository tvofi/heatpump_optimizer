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
// R11-OWNER-SETUP-PROCESS-VIEW P2: the setup tab's process view. Its population
// is tests/plant_cells.py, every install whose plant describe_setup publishes.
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
  const pvCollinear = (paths) => {
    const pieces = [];
    for (const [id, pts] of Object.entries(paths)) {
      for (let i = 1; i < pts.length; i++) pieces.push({ id, a: pts[i - 1], b: pts[i] });
    }
    const hits = [];
    for (let i = 0; i < pieces.length; i++) {
      for (let j = i + 1; j < pieces.length; j++) {
        const [p, q] = [pieces[i], pieces[j]];
        if (p.id === q.id) continue;
        const h1 = Math.abs(p.a[1] - p.b[1]) < 1e-6;
        const h2 = Math.abs(q.a[1] - q.b[1]) < 1e-6;
        if (h1 !== h2) continue;
        if (h1 && Math.abs(p.a[1] - q.a[1]) < 1e-6) {
          const lo = Math.max(Math.min(p.a[0], p.b[0]), Math.min(q.a[0], q.b[0]));
          const hi = Math.min(Math.max(p.a[0], p.b[0]), Math.max(q.a[0], q.b[0]));
          if (hi - lo > 0.5) hits.push(`${p.id}/${q.id} H`);
        } else if (!h1 && Math.abs(p.a[0] - q.a[0]) < 1e-6) {
          const lo = Math.max(Math.min(p.a[1], p.b[1]), Math.min(q.a[1], q.b[1]));
          const hi = Math.min(Math.max(p.a[1], p.b[1]), Math.max(q.a[1], q.b[1]));
          if (hi - lo > 0.5) hits.push(`${p.id}/${q.id} V`);
        }
      }
    }
    return hits;
  };
  const pvBoxHits = (paths, boxes) => {
    const hits = [];
    for (const [sid, pts] of Object.entries(paths)) {
      for (let i = 1; i < pts.length; i++) {
        const [a, b] = [pts[i - 1], pts[i]];
        const h = Math.abs(a[1] - b[1]) < 1e-6;
        for (const box of Object.values(boxes)) {
          if (h && a[1] > box.y + 1 && a[1] < box.y + box.h - 1) {
            if (Math.min(Math.max(a[0], b[0]), box.x + box.w - 1) - Math.max(Math.min(a[0], b[0]), box.x + 1) > 0.5) {
              hits.push(`${sid} in ${box.id}`);
            }
          } else if (!h && a[0] > box.x + 1 && a[0] < box.x + box.w - 1) {
            if (Math.min(Math.max(a[1], b[1]), box.y + box.h - 1) - Math.max(Math.min(a[1], b[1]), box.y + 1) > 0.5) {
              hits.push(`${sid} in ${box.id}`);
            }
          }
        }
      }
    }
    return hits;
  };
  const pvTopoBad = (pl, net, g) => {
    const bad = [];
    const jSet = new Set(net.junctions.map((j) => j.id));
    const portDeg = {};
    const partDeg = {};
    const jDeg = {};
    const adj = new Map();
    const nodeOf = (r) => (r === "cold" || r === "taps" ? null : jSet.has(r) ? r : r.split(".")[0]);
    for (const s of net.segments) {
      for (const ref of [s.from, s.to]) {
        if (ref === "cold" || ref === "taps") continue;
        if (jSet.has(ref)) jDeg[ref] = (jDeg[ref] || 0) + 1;
        else if (ref.includes(".")) {
          portDeg[ref] = (portDeg[ref] || 0) + 1;
          partDeg[ref.split(".")[0]] = (partDeg[ref.split(".")[0]] || 0) + 1;
        }
      }
      const [a, b] = [nodeOf(s.from), nodeOf(s.to)];
      if (a && b) {
        if (!adj.has(a)) adj.set(a, new Set());
        if (!adj.has(b)) adj.set(b, new Set());
        adj.get(a).add(b);
        adj.get(b).add(a);
      }
    }
    for (const [r, n] of Object.entries(portDeg)) if (n > 1) bad.push(`fanInOut ${r}=${n}`);
    for (const p of pl.parts) if ((p.ports || []).length > 0 && (partDeg[p.id] || 0) < 2) bad.push(`deg ${p.id}=${partDeg[p.id] || 0}`);
    for (const [j, n] of Object.entries(jDeg)) if (n > 4) bad.push(`jdeg ${j}=${n}`);
    const seen = new Set();
    let comps = 0;
    for (const k of adj.keys()) {
      if (seen.has(k)) continue;
      comps++;
      const st = [k];
      while (st.length) {
        const u = st.pop();
        if (seen.has(u)) continue;
        seen.add(u);
        for (const v of adj.get(u) || []) st.push(v);
      }
    }
    if (comps !== 1) bad.push(`components=${comps}`);
    const ov = pvCollinear(g.paths);
    if (ov.length) bad.push(`collinear=${ov[0]}`);
    const bh = pvBoxHits(g.paths, g.boxes);
    if (bh.length) bad.push(`boxHit=${bh[0]}`);
    if (g.width > 1120) bad.push(`vbW=${g.width}`);
    for (const [sid, pts] of Object.entries(g.paths)) {
      for (let i = 1; i < pts.length; i++) {
        if (Math.abs(pts[i][0] - pts[i - 1][0]) > 1e-6 && Math.abs(pts[i][1] - pts[i - 1][1]) > 1e-6) {
          bad.push(`diag=${sid}`);
        }
      }
    }
    return bad;
  };
  // C1's three properties of one geometry: no label on a pipe (each pipe
  // sampled every 3 units against label boxes widened by 2), no part box
  // overlapping another, and the drawn edge set equal to layout_edges.
  const pvSample = (pts) => {
    const out = [];
    for (let i = 1; i < pts.length; i++) {
      const [a, b] = [pts[i - 1], pts[i]];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      for (let t = 0; t <= len; t += 3) out.push([a[0] + ((b[0] - a[0]) * t) / len, a[1] + ((b[1] - a[1]) * t) / len]);
    }
    return out;
  };
  const pvC1 = (topo, net, g) => {
    const bad = [];
    for (const [id, pts] of Object.entries(g.paths)) {
      for (const l of g.labels) {
        if (pvSample(pts).some(([x, y]) => x > l.x - 2 && x < l.x + l.w + 2 && y > l.y - 2 && y < l.y + l.h + 2)) {
          bad.push(`label ${l.part}/${l.role} on ${id}`);
        }
      }
    }
    const boxes = Object.values(g.boxes);
    boxes.forEach((A, i) => boxes.slice(i + 1).forEach((B) => {
      if (A.x < B.x + B.w && B.x < A.x + A.w && A.y < B.y + B.h && B.y < A.y + A.h) bad.push(`overlap ${A.id}/${B.id}`);
    }));
    const drawn = new Set(net.segments.filter((s) => s.edge && g.paths[s.id]).map((s) => s.edge.join(">")));
    const want = new Set(topo.edges.map((e) => e.join(">")));
    if (drawn.size !== want.size || [...want].some((e) => !drawn.has(e))) bad.push(`edges ${[...drawn]} != ${[...want]}`);
    for (const s of net.segments) if (!g.paths[s.id]) bad.push(`no path ${s.from}>${s.to}`);
    for (const p of topo.plant.parts) if (!g.boxes[p.id]) bad.push(`no box ${p.id}`);
    return bad;
  };
  const c1Bad = [];
  const balBad = [];
  const measuredBad = [];
  const topoBad = [];
  const crossBad = [];
  for (const lang of ["en", "sv", "de", "fi", "nb", "da"]) {
    pvSetLang(lang);
    for (const c of pvCells) {
      const topo = c.setup_topology;
      const net = pvNet(topo.plant);
      const g = pvGeom(topo.plant, net);
      const bad = pvC1(topo, net, g);
      if (bad.length) c1Bad.push(`${lang} ${c.label}: ${bad.slice(0, 3).join("; ")}`);
      if (lang !== "en") continue;
      const tb = pvTopoBad(topo.plant, net, g);
      if (tb.length) topoBad.push(`${c.label}: ${tb.slice(0, 3).join("; ")}`);
      const hasWood = topo.plant.parts.some((p) => p.id === "wood_tank");
      const cp = (topo.plant.templates || {}).coupling;
      const nx = g.crossings.length;
      const cap = topo.layout === "no_valve" ? 2
        : topo.layout === "single_tank_valve" ? (hasWood ? 6 : 4)
          : topo.layout === "two_tank_4way" ? (cp && cp.inlet === "joining_pipe" ? 4 : cp && cp.tanks === "joined" ? 7 : 6)
            : 7;
      if (nx > cap) crossBad.push(`${c.label}: ${nx} > ${cap}`);
      for (const [run, vals] of Object.entries(PV_RUN)) {
        for (const dhwActive of [false, true]) {
          const f = pvFlows(topo.plant, net, pvRead(topo, vals).read, { dhwActive });
          const off = Object.entries(pvBalance(net, f.flows)).filter(([, v]) => Math.abs(v) > 1e-9);
          if (off.length || f.residualMax > 1e-9) balBad.push(`${c.label} ${run} dhw=${dhwActive}: ${JSON.stringify(off)} res=${f.residualMax}`);
          if (run === "none" && Object.values(f.labels).includes("measured")) measuredBad.push(c.label);
        }
      }
    }
  }
  pvSetLang("en");
  check(`process view C1: every cell (${pvCells.length}) in six languages has no label on a pipe, no part overlap, and draws exactly layout_edges`,
    pvCells.length > 0 && c1Bad.length === 0, c1Bad.slice(0, 4).join(" | "));
  check("process view topology invariants: every ported part has deg >= 2, single component, port fanInOut === 1, tee deg <= 4, zero collinear overlaps, zero box hits, zero diagonal pipes, vbW <= 1120",
    topoBad.length === 0, topoBad.slice(0, 4).join(" | "));
  check("process view crossing bounds: every layout family stays within its §8.A.2 crossing cap",
    crossBad.length === 0, crossBad.slice(0, 4).join(" | "));
  check("process view mass balance: every junction, tank and part sums to zero in every cell and run state (incl. vvcOff/vvcOn)",
    balBad.length === 0, balBad.slice(0, 3).join(" | "));
  check("process view null control: a cell with no optional sensor has zero measured labels", measuredBad.length === 0, measuredBad.slice(0, 3).join(","));
  // Unit normalization via tempToCelsius (°F and K -> °C) inside processReader.temp.
  {
    const refCell = pvCells.find((c) => c.label === "two tank + tanks joined, inlet joining_pipe, wood coil");
    const rF = pvRead(refCell.setup_topology, { dhw_temp_entity: "122", heat_pump_supply_temp_entity: "104", heat_pump_return_temp_entity: "86" },
      { dhw_temp_entity: { unit_of_measurement: "°F" }, heat_pump_supply_temp_entity: { unit_of_measurement: "°F" }, heat_pump_return_temp_entity: { unit_of_measurement: "°F" } }).read;
    const rK = pvRead(refCell.setup_topology, { dhw_temp_entity: "323.15" }, { dhw_temp_entity: { unit_of_measurement: "K" } }).read;
    check("process view units: processReader.temp normalizes °F and K to °C via tempToCelsius",
      rF.temp("dhw_temp_entity") === 50 && rF.temp("heat_pump_supply_temp_entity") === 40 && rK.temp("dhw_temp_entity") === 50,
      `${rF.temp("dhw_temp_entity")},${rK.temp("dhw_temp_entity")}`);
  }
  const owner = pvCells.find((c) => c.label === "two tank + tanks joined, inlet joining_pipe, wood coil");
  {
    // The checks' own controls: a label moved onto a pipe, and one segment's flow dropped, are found.
    const topo = owner.setup_topology;
    const net = pvNet(topo.plant);
    const g = pvGeom(topo.plant, net);
    const at = Object.values(g.paths)[0][1];
    g.labels[0] = { ...g.labels[0], x: at[0] - 4, y: at[1] - 4 };
    const f = pvFlows(topo.plant, net, pvRead(topo, PV_RUN.metered).read, {});
    const moving = net.segments.find((s) => Math.abs(f.flows[s.id]) > 0.05);
    const dropped = { ...f.flows, [moving.id]: 0 };
    check("process view controls: C1 finds a label shifted onto a pipe, the balance a dropped segment flow",
      pvC1(topo, net, g).some((b) => b.startsWith("label")) && Object.values(pvBalance(net, dropped)).some((v) => Math.abs(v) > 1e-9));
  }
  // C1 measures the text the SVG draws: every drawn title has a label box at
  // its anchor, at least as wide as its text at the template's character width.
  {
    const charW = vm.runInContext("PROCESS_GRID", ctx).charW;
    const short = [];
    for (const lang of ["en", "fi"]) {
      pvSetLang(lang);
      for (const c of pvCells) {
        const topo = c.setup_topology;
        const net = pvNet(topo.plant);
        const g = pvGeom(topo.plant, net);
        const svg = pvView(topo, {}, {});
        for (const m of svg.matchAll(/<text class="pv-title" x="([\d.]+)" y="([\d.]+)"[^>]*>([^<]*)</g)) {
          const [x, y, text] = [Number(m[1]), Number(m[2]), m[3].replace(/&amp;/g, "&")];
          const box = g.labels.find((l) => l.role === "title" && Math.abs(l.x + l.w / 2 - x) < 0.6 && y > l.y && y < l.y + l.h);
          if (!box || box.w < text.length * charW - 0.1) short.push(`${lang} ${c.label}: ${text}`);
        }
      }
    }
    pvSetLang("en");
    check("process view C1's labels: every drawn title sits in a label box as wide as its text", short.length === 0, short.slice(0, 3).join(" | "));
  }
  // Symbol presence: each kind draws its symbol (mock H's shapes).
  {
    const missing = [];
    for (const c of pvCells) {
      const { topo, states } = pvRead(c.setup_topology, PV_RUN.metered);
      const svg = pvView(topo, states, {});
      for (const p of topo.plant.parts) {
        const at = svg.indexOf(`data-part="${p.id}"`);
        const next = svg.indexOf('<g class="pv-part"', at);
        const g = svg.slice(at, next < 0 ? svg.length : next);
        const valves = (g.match(/class="pv-valve(?: active-[ab])?"/g) || []).length;
        const ok = {
          mixing_valve: valves === (p.ways === 4 ? 4 : 3) && /pv-cap[^>]*>M</.test(g), slab_shunt: valves === 3, diverter: valves === 3,
          pump: /<circle class="pv-eq"/.test(g) && /class="pv-pump/.test(g),
          buffer: p.presence === "absent" ? /stroke-dasharray="4 3"/.test(g) : /pv-sight-track/.test(g) && /clip-path="url\(#pv-clip-buffer_tank\)"/.test(g),
          wood_tank: /pv-sight-track/.test(g) && /clip-path="url\(#pv-clip-wood_tank\)"/.test(g),
          dhw_tank: /pv-sight-track/.test(g) && /clip-path="url\(#pv-clip-dhw_tank\)"/.test(g),
          wood_boiler: /pv-window/.test(g) && /height="10"/.test(g), heat_pump: /pv-grille/.test(g),
          zone: /pv-emit/.test(g) && /pv-comfort-track/.test(g) && (p.emitter === "floor" ? /h[\d.]+ v-8/.test(g) : /pv-eq/.test(g)),
        }[p.kind];
        if (ok === false) missing.push(`${c.label}:${p.id}`);
      }
    }
    check("process view symbols: every valve draws its 3- or 4-way, every pump its circle and triangle, every tank strata, the boiler its flue and window, the heat pump its grille, each emitter its own",
      missing.length === 0, missing.slice(0, 5).join(","));
  }
  // Acceptance (a): the owner's reference plant, as its cell, read on the geometry's pipe graph.
  const pvOwnerChecks = (cell) => {
    const topo = cell.setup_topology;
    const net = pvNet(topo.plant);
    const g = pvGeom(topo.plant, net);
    const seg = (pred) => net.segments.find(pred);
    const port = (ref) => {
      const [id] = ref.split(".");
      const s = seg((x) => x.from === ref || x.to === ref);
      if (!s) return null;
      return s.from === ref ? g.paths[s.id][0] : g.paths[s.id][g.paths[s.id].length - 1];
    };
    const lane = (j) => (net.junctions.find((x) => x.id === j) || {}).lane;
    const top = seg((s) => s.side === "coupling");
    const bottom = net.segments.filter((s) => lane(s.from) === "L" || lane(s.to) === "L");
    const ys = (s) => g.paths[s.id].map((p) => p[1]);
    const wood = g.boxes.wood_tank;
    const buf = g.boxes.buffer_tank;
    const valveOut = seg((s) => s.from === "mixing_valve.ab");
    const out = {};
    out[1] = !!top && top.from === "wood_tank.top" && top.to === "buffer_tank.top"
      && Math.min(...ys(top)) < Math.min(port("wood_tank.top")[1], port("buffer_tank.top")[1])
      && bottom.some((s) => s.to === "wood_tank.bottom") && bottom.some((s) => s.to === "buffer_tank.bottom")
      && Math.max(...bottom.flatMap(ys)) > Math.max(port("wood_tank.bottom")[1], port("buffer_tank.bottom")[1]);
    const tankPorts = net.segments.flatMap((s) => [s.from, s.to]).filter((r) => /^(wood_tank|buffer_tank)\.(top|mid|bottom)$/.test(r));
    out[2] = tankPorts.length > 0 && tankPorts.every((r) => port(r)[0] === (r.startsWith("wood") ? wood.x + wood.w : buf.x))
      && ["upper_zone.out", "lower_zone.out"].filter((r) => seg((s) => s.from === r)).every((r) => port(r)[0] === g.boxes[r.split(".")[0]].x + g.boxes[r.split(".")[0]].w);
    // The valve's outlet reaches one T (through the circulation pump) that feeds both floors; D-2 Option B j_buf_mid.
    const pumped = valveOut && seg((s) => s.from === valveOut.to.replace(/\.in$/, ".out"));
    const zoneT = valveOut && net.junctions.find((j) => j.id === valveOut.to || (pumped && pumped.to === j.id));
    out[3] = !!seg((s) => s.from === "wood_tank.mid" && s.to === "mixing_valve.a")
      && !!seg((s) => s.from === "buffer_tank.mid" && s.to === "j_buf_mid")
      && !!seg((s) => s.from === "j_buf_mid" && s.to === "mixing_valve.b")
      && !!seg((s) => lane(s.from) === "L" && s.to === "mixing_valve.c")
      && ["upper_zone.in", "lower_zone.in"].every((z) => seg((s) => s.to === z && s.from === (zoneT || {}).id));
    // D-2 Option B: diverter A lands on j_buf_mid, diverter B feeds dhw_tank.coil_in.
    out[4] = !!seg((s) => s.from === "diverter.a" && s.to === "j_buf_mid")
      && !!seg((s) => s.from === "diverter.b" && s.to === "dhw_tank.coil_in")
      && !net.segments.some((s) => s.from === "diverter.a" && s.to !== "j_buf_mid");
    // D-2 Option B: heat_pump.in on top face, fed by j_inlet receiving combined j_ret_hp (house + DHW return).
    const hpBox = g.boxes.heat_pump;
    out[5] = !!seg((s) => s.from === "j_inlet" && s.to === "heat_pump.in")
      && port("heat_pump.in")[1] === hpBox.y
      && net.segments.filter((s) => s.from === "dhw_tank.coil_out").map((s) => s.to).join() === "j_ret_hp"
      && !!seg((s) => s.from === "j_ret_hp" && s.to === "j_inlet");
    out[6] = ["upper_zone.out", "lower_zone.out"].every((z) => seg((s) => s.from === z && lane(s.to) === "L"));
    const hasVvc = net.parts.has("pump_dhw");
    out[7] = !!seg((s) => s.from === "cold" && s.to === "wood_tank.coil_in")
      && !!seg((s) => s.from === "wood_tank.coil_out" && s.to === "dhw_tank.cold_in")
      && (hasVvc
        ? !!seg((s) => s.from === "dhw_tank.hot_out" && s.to === "j_taps")
          && !!seg((s) => s.from === "j_taps" && s.to === "taps")
          && !!seg((s) => s.from === "j_taps" && s.to === "pump_dhw.in")
          && !!seg((s) => s.from === "pump_dhw.out" && s.to === "dhw_tank.recirc_in")
        : !!seg((s) => s.from === "dhw_tank.hot_out" && s.to === "taps"));
    out[8] = !!seg((s) => s.from === "wood_boiler.out" && s.to === "pump_boiler.in") && !!seg((s) => s.from === "pump_boiler.out" && s.to === "wood_tank.back_top")
      && !!seg((s) => s.from === "wood_tank.back_bottom" && s.to === "wood_boiler.in");
    out[9] = !!top && g.crossings.some((x) => x.under === top.id && x.over === (valveOut || {}).id)
      && g.crossings.every((x) => !Object.values(g.junctions).some((j) => j.x === x.x && j.y === x.y));
    return out;
  };
  {
    const got = pvOwnerChecks(owner);
    const failed = Object.entries(got).filter(([, v]) => !v).map(([k]) => k);
    check("process view (a): the owner's reference plant draws every hydraulics bullet (1-9)", failed.length === 0, failed.join(","));
    const perturbed = [["two tank + tanks joined, inlet buffer_bottom, wood coil", 5], ["two tank + tanks separate, inlet joining_pipe, wood coil", 1],
      ["two tank + tanks joined, inlet joining_pipe", 7]];
    const notRed = perturbed.filter(([label, n]) => pvOwnerChecks(pvCells.find((c) => c.label === label))[n]);
    check("process view (a) perturbations: inlet at the buffer bottom fails 5, separate tanks 1, no wood coil 7", notRed.length === 0, JSON.stringify(notRed));
    // VVC recirculation solver provenance: pump_dhw.out -> dhw_tank.recirc_in (0.05, assumed),
    // j_taps -> pump_dhw.in (0.05, assumed), dhw_tank.hot_out -> j_taps (0.05, calculated).
    const vvcCell = pvCells.find((c) => c.setup_topology.layout === "two_tank_4way"
      && c.setup_topology.plant.parts.some((p) => p.id === "pump_dhw"));
    if (vvcCell) {
      const vNet = pvNet(vvcCell.setup_topology.plant);
      const vOn = pvFlows(vvcCell.setup_topology.plant, vNet, pvRead(vvcCell.setup_topology, PV_RUN.vvcOn).read, {});
      const vOff = pvFlows(vvcCell.setup_topology.plant, vNet, pvRead(vvcCell.setup_topology, PV_RUN.vvcOff).read, {});
      const segOf = (f, t) => vNet.segments.find((s) => s.from === f && s.to === t);
      const sHot = segOf("dhw_tank.hot_out", "j_taps");
      const sIn = segOf("j_taps", "pump_dhw.in");
      const sOut = segOf("pump_dhw.out", "dhw_tank.recirc_in");
      check("process view VVC provenance: hot_out->j_taps is calculated, recirc loop is 0.05 kg/s assumed when on and 0 calculated when off",
        Math.abs(vOn.flows[sOut.id] - 0.05) < 1e-9 && vOn.labels[sOut.id] === "assumed"
        && Math.abs(vOn.flows[sIn.id] - 0.05) < 1e-9 && vOn.labels[sIn.id] === "assumed"
        && Math.abs(vOn.flows[sHot.id] - 0.05) < 1e-9 && vOn.labels[sHot.id] === "calculated"
        && Math.abs(vOff.flows[sOut.id]) < 1e-9 && vOff.labels[sOut.id] === "calculated",
        JSON.stringify({ on: [vOn.flows[sHot.id], vOn.labels[sHot.id], vOn.labels[sIn.id], vOn.labels[sOut.id]], off: vOff.flows[sOut.id] }));
    }
    const leak = JSON.stringify(owner.setup_topology.plant).match(/"(sensor|switch|binary_sensor|number)\.[a-z0-9_]+"/g) || [];
    check("process view (a) null control: the owner plant holds no entity id", leak.length === 0, leak.join(","));
    // The golden: the owner cell's process view, both themes, on synthetic states.
    const { topo, states } = pvRead(owner.setup_topology, PV_RUN.metered);
    const digest = [false, true].map((darkMode) => crypto.createHash("sha256").update(pvView(topo, states, { darkMode })).digest("hex").slice(0, 16));
    check("process view (a) golden: the owner cell's view in both themes", digest.join(",") === "3a7f113609d7f9e1,59137171cb5d4526", digest.join(","));
  }
  // (b2): the owner fixture is its enumerated cell, built from the same answers.
  {
    const cfg = { topology_layout: "two_tank_4way", two_zone_mode: "on", mixing_valve_mode: "manual", wood_furnace_enabled: true,
      wood_tank_top_entity: "sensor.w", buffer_tank_volume: 300.0, dhw_enabled: true, tank_coupling: "joined",
      pump_inlet: "joining_pipe", dhw_wood_coil_enabled: true };
    const built = JSON.parse(execFileSync("python3", ["-c", "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];"
      + "from heatpump_optimizer.topology import describe_setup;print(json.dumps(describe_setup(json.loads(sys.argv[1])),sort_keys=True))",
    JSON.stringify(cfg)], { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    const gOf = (plant) => JSON.stringify(pvGeom(plant, pvNet(plant)));
    check("process view (b2): the owner fixture's geometry equals its enumerated cell's, byte for byte",
      gOf(built.plant) === gOf(owner.setup_topology.plant) && JSON.stringify(built.plant) === JSON.stringify(owner.setup_topology.plant));
  }
  // (b1) locality: two cells one part kind apart move only what the collapsed column moves.
  {
    const byLabel = new Map(pvCells.map((c) => [c.label, c]));
    const bad = [];
    let pairs = 0;
    for (const c of pvCells) {
      for (const [axis, on, off] of [["wood", "wood=True", "wood=False"], ["dhw", "dhw=separate/", "dhw=none/"], ["zones", "zones=True", "zones=False"]]) {
        if (!c.label.includes(on)) continue;
        const other = byLabel.get(c.label.replace(on, off));
        if (!other) continue;
        pairs++;
        const [A, B] = [c, other].map((x) => pvGeom(x.setup_topology.plant, pvNet(x.setup_topology.plant)));
        const gone = Object.keys(A.cols).map(Number).filter((k) => !B.cols[k]);
        // Removing the wood tank and its boiler collapses their two columns.
        const woodGone = A.boxes.wood_tank && !B.boxes.wood_tank && !B.boxes.hybrid_source;
        if (woodGone && !(gone.includes(1) && gone.includes(2))) bad.push(`${c.label} -wood: columns ${gone} collapsed`);
        const bandNames = Object.keys(A.bands);
        for (const [id, a] of Object.entries(A.boxes)) {
          const b = B.boxes[id];
          if (!b) continue;
          const deltaW = (k) => (B.cols[k] ? A.cols[k].w - B.cols[k].w : A.cols[k].w);
          const shiftX = Object.keys(A.cols).map(Number).filter((k) => k < a.col).reduce((s, k) => s + deltaW(k), 0);
          const bIdx = bandNames.indexOf(a.band);
          const shiftY = bandNames.slice(0, bIdx).reduce((s, bn) => s + (A.bands[bn].h - (B.bands[bn] ? B.bands[bn].h : 0)), 0);
          if (b.w !== a.w || b.h !== a.h || Math.abs((a.x - b.x) - shiftX) > 1e-6 || Math.abs((a.y - b.y) - shiftY) > 1e-6) {
            bad.push(`${c.label} -${axis}: ${id} dx=${a.x - b.x} want=${shiftX} dy=${a.y - b.y} want=${shiftY}`);
          }
        }
      }
    }
    check(`process view (b1) locality: over ${pairs} cell pairs one part apart, every other box is identical or shifted by exactly the collapsed columns' width`,
      pairs > 0 && bad.length === 0, bad.slice(0, 4).join(" | "));
  }
  // (b3): the geometry reads the plant and the template only.
  {
    const names = ["processGeometry", "processLabelBoxes", "processSimplify", "processCrossings", "processCross"];
    const ids = new Set(pvCells.flatMap((c) => c.setup_topology.plant.parts.map((p) => p.id)));
    const bad = [];
    for (const name of names) {
      const src = P(name).toString().replace(/\/\/.*$/gm, "").replace(/\/\*[\s\S]*?\*\//g, "");
      for (const m of src.matchAll(/(?<![\w.$])(\d+(?:\.\d+)?)(?![\w.])/g)) if (!["0", "1", "2", "0.5"].includes(m[1])) bad.push(`${name}: ${m[1]}`);
      if (/\blayout\b|_entity\b/.test(src)) bad.push(`${name}: layout or entity`);
      for (const m of src.matchAll(/"(\w+)"/g)) if (ids.has(m[1])) bad.push(`${name}: "${m[1]}"`);
    }
    check("process view (b3): the geometry functions read no layout, entity or part id, and no number but 0, 1, 2 and 1/2", bad.length === 0, bad.join(","));
  }
  // R12 r2 pins. Zero <text>-vs-pipe stroke (+2 px) collisions across all 972 cells.
  // Jacket + wood_coil draws no internal coil inside dhw_tank (M15).
  // 3-way mixing_valve and slab_shunt match processPlace port triangles and labels.
  // Non-diverter installs with meter_leg === "a" read flow_meter_entity as measured (M01/M24).
  {
    const tpBad = [];
    for (const c of pvCells) {
      const net = pvNet(c.setup_topology.plant);
      const g = pvGeom(c.setup_topology.plant, net);
      const svg = pvView(c.setup_topology, {}, {});
      const texts = [...svg.matchAll(/<text([^>]*)>([^<]+)</g)].map((m) => {
        const attrs = m[1], txt = m[2];
        const x = parseFloat((/x="([-\d.]+)"/.exec(attrs) || [0, 0])[1]);
        const y = parseFloat((/y="([-\d.]+)"/.exec(attrs) || [0, 0])[1]);
        const anc = (/text-anchor="(\w+)"/.exec(attrs) || [0, "start"])[1];
        const central = /dominant-baseline="central"/.test(attrs);
        const w = txt.length * 6.0, h = 11;
        const x0 = anc === "middle" ? x - w / 2 : anc === "end" ? x - w : x;
        const y0 = central ? y - h / 2 : y - h;
        return { txt, x0, y0, x1: x0 + w, y1: y0 + h };
      });
      for (const s of net.segments) {
        const pts = g.paths[s.id] || [];
        for (let i = 1; i < pts.length; i++) {
          const [a, b] = [pts[i - 1], pts[i]];
          const isH = Math.abs(a[1] - b[1]) < 1e-6;
          for (const t of texts) {
            const hit = isH
              ? a[1] > t.y0 - 2 && a[1] < t.y1 + 2 && Math.min(Math.max(a[0], b[0]), t.x1 + 2) > Math.max(Math.min(a[0], b[0]), t.x0 - 2)
              : a[0] > t.x0 - 2 && a[0] < t.x1 + 2 && Math.min(Math.max(a[1], b[1]), t.y1 + 2) > Math.max(Math.min(a[1], b[1]), t.y0 - 2);
            if (hit) tpBad.push(`${c.label}: "${t.txt}" x ${s.from}->${s.to}`);
          }
        }
      }
    }
    check("process view r2: zero <text>-vs-pipe stroke (+2 px) collisions across all 972 cells",
      tpBad.length === 0, tpBad.slice(0, 4).join(" | "));
    const m15 = JSON.parse(execFileSync("python3", ["-c",
      "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from plant_cells import TWO_TANK;"
      + "from heatpump_optimizer.topology import describe_setup;"
      + "print(json.dumps(describe_setup({**TWO_TANK,'tank_coupling':'joined','pump_inlet':'joining_pipe','dhw_wood_coil_enabled':True,'dhw_exchanger':'jacket'})))"],
    { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    const m15Svg = pvView(m15, {}, {});
    const dAt = m15Svg.indexOf('data-part="dhw_tank"');
    const dNext = m15Svg.indexOf('<g class="pv-part"', dAt + 1);
    const dhwChunk = m15Svg.slice(dAt, dNext < 0 ? m15Svg.length : dNext);
    check("process view r2: jacket DHW tank with wood_coil draws shell and NO internal coil",
      /pv-shell/.test(dhwChunk) && !/pv-coil/.test(dhwChunk), dhwChunk.slice(0, 120));
    const singleMv = pvCells.find((c) => c.setup_topology.layout === "single_tank_valve");
    const mvSvg = pvView(singleMv.setup_topology, {}, {});
    const mvAt = mvSvg.indexOf('data-part="mixing_valve"');
    const mvNext = mvSvg.indexOf('<g class="pv-part"', mvAt + 1);
    const mvChunk = mvSvg.slice(mvAt, mvNext < 0 ? mvSvg.length : mvNext);
    const mvPorts = [...mvChunk.matchAll(/data-port="(\w+)"/g)].map((m) => m[1]).sort().join(",");
    check("process view r2: 3-way mixing_valve draws only a,ab,b triangles matching connected ports",
      mvPorts === "a,ab,b" && />AB</.test(mvChunk) && />A</.test(mvChunk) && />B</.test(mvChunk), mvPorts);
    const nv = pvCells.find((c) => c.setup_topology.layout === "no_valve" && c.setup_topology.plant.meter_leg === "a");
    if (nv) {
      const nvNet = pvNet(nv.setup_topology.plant);
      const nvF = pvFlows(nv.setup_topology.plant, nvNet, pvRead(nv.setup_topology, { flow_meter_entity: "14.5", heat_pump_switch_entity: "on" }).read, {});
      const hpOut = nvNet.segments.find((s) => s.from === "heat_pump.out");
      check("process view r2: non-diverter install with meter_leg=a reads flow_meter_entity as measured",
        nvF.labels[hpOut.id] === "measured" && Math.abs(nvF.flows[hpOut.id] - 14.5 / 60 * nv.setup_topology.plant.estimate.water_kg_per_l) < 1e-4,
        `${nvF.labels[hpOut.id]} ${nvF.flows[hpOut.id]}`);
    }
  }
  // Control (4): paint, type, strokes, motion and background, over the view's CSS and every cell's SVG.
  {
    const strokes = vm.runInContext("PROCESS_STROKES", ctx);
    const cssSrc = cardSrc.replace(/\$\{PROCESS_STROKES\.(\w+)\}/g, (_, k) => String(strokes[k]));
    const css = cssSrc.slice(cssSrc.indexOf("/* The setup tab's process view"), cssSrc.indexOf(".dlg-tabs {", cssSrc.indexOf("/* The setup tab's process view")));
    const known = new Set([...Object.keys(vm.runInContext("CARD_TOKENS", ctx)), ...Object.keys(vm.runInContext("CARD_SCALE_TOKENS", ctx))]);
    const bad = [];
    for (const m of css.matchAll(/([.\w\s,-]+)\{([^}]*)\}/g)) {
      const sel = m[1].trim();
      for (const decl of m[2].split(";").map((d) => d.trim()).filter(Boolean)) {
        const [prop, ...rest] = decl.split(":");
        const val = rest.join(":").trim();
        if (/^(fill|stroke|color)$/.test(prop.trim())) {
          const v = /^var\((--hpo-[\w-]+)/.exec(val);
          if (!(val === "none" || (v && known.has(v[1])))) bad.push(`${sel} ${decl}`);
        }
        if (/#[0-9a-f]{3,6}\b|rgb|hsl/i.test(val) || prop.trim() === "font-family") bad.push(`${sel} ${decl}`);
        if (prop.trim() === "font-size" && !/^(11px|12px|13px|18px|var\(--hpo-text-[\w-]+(, \d+px)?\))$/.test(val)) bad.push(`${sel} ${decl}`);
        if (prop.trim() === "font-weight" && !["400", "500", "600"].includes(val)) bad.push(`${sel} ${decl}`);
        if (prop.trim() === "stroke-width") {
          const ok = ["1", "1.5", "1.8", "2", "2.5", "3", "3.5", "4", "8"].includes(val);
          if (!ok) bad.push(`${sel} ${decl}`);
        }
        if (prop.trim() === "stroke-dasharray" && !((val === "4 10" && sel === ".pv-dots")
          || (val === "4 3" && (sel === ".pv-header" || sel === ".pv-laddomat" || sel === ".pv-host-link")))) bad.push(`${sel} ${decl}`);
        if (prop.trim() === "animation" && !sel.endsWith(".pv-dots") && val !== "none") bad.push(`${sel} ${decl}`);
      }
    }
    const frames = [...cardSrc.matchAll(/@keyframes ([\w-]+)/g)].map((m) => m[1]).filter((k) => k.startsWith("pv"));
    if (frames.join() !== "pv-flow") bad.push(`keyframes ${frames}`);
    const words = new Set();
    for (const lang of ["en", "sv", "de", "fi", "nb", "da"]) {
      const d = vm.runInContext("STRINGS", ctx)[lang];
      for (const [k, v] of Object.entries(d)) if (k.startsWith("process.") || k.startsWith("setup.")) words.add(v);
    }
    const svgBad = [];
    for (const c of pvCells) {
      for (const darkMode of [false, true]) {
        const { topo, states, read } = pvRead(c.setup_topology, PV_RUN.metered);
        const svg = pvView(topo, states, { darkMode });
        const tMax = vm.runInContext("processMaxTemp", ctx)(topo);
        for (const m of svg.matchAll(/(?:style="(fill|stroke):([^"]+)"|stop-color="([^"]+)") data-ramp="([\d.e-]+)"/g)) {
          const got = m[2] || m[3];
          if (got !== pvRamp(Number(m[4]), darkMode, tMax)) svgBad.push(`${c.label}: ${got}`);
        }
        if (/<pattern|class="[^"]*grid/.test(svg) || (svg.match(/class="pv-bg"/g) || []).length !== 1) svgBad.push(`${c.label}: background`);
        for (const m of svg.matchAll(/<text[^>]*>([^<]*)</g)) {
          const t = m[1].replace(/&amp;/g, "&");
          if (t && !words.has(t) && !/^(-?[\d.]+ °C|—|A|B|C|AB|[\d.]+ (kW|Hz|L|kWh|%)( · ([\d.]+ (kW|Hz|L|kWh|%)|COP [\d.]+))*|COP [\d.]+)$/.test(t)
            && !words.has(t.replace(/ \+\d+$/, ""))) svgBad.push(`${c.label}: text "${t}"`);
        }
        if (/animation/.test(svg.replace(/<path class="pv-dots"[^>]*>/g, ""))) svgBad.push(`${c.label}: animation off the dots`);
        void read;
      }
    }
    // Contrast: 11 ramp samples per theme against --hpo-surface reach 3:1 (non-text).
    const lum = (rgb) => {
      const [r, g, b] = rgb.map((v) => { const s = v / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; });
      return 0.2126 * r + 0.7152 * g + 0.0722 * b;
    };
    const toks = vm.runInContext("CARD_TOKENS", ctx);
    const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
    const lows = [];
    for (const darkMode of [false, true]) {
      const surf = lum(hex(darkMode ? toks["--hpo-plot"].dark : toks["--hpo-plot"].light));
      for (let i = 0; i <= 10; i++) {
        const c = pvRamp(10 + (i * 50) / 10, darkMode, 60).match(/\d+/g).map(Number);
        const l = lum(c);
        const ratio = (Math.max(l, surf) + 0.05) / (Math.min(l, surf) + 0.05);
        if (ratio < 3) lows.push(`${darkMode ? "dark" : "light"} ${i}: ${ratio.toFixed(2)}`);
      }
    }
    check("process view control (4): the view's CSS paints only --hpo tokens, its type, strokes, dashes and motion are the card's",
      bad.length === 0, bad.slice(0, 5).join(" | "));
    check("process view control (4): every cell's SVG paints the ramp only as the ramp, has one background and no grid, every text is a translated string, nothing but the dots animates",
      svgBad.length === 0, svgBad.slice(0, 5).join(" | "));
    check("process view control (4): 11 ramp samples per theme reach 3:1 against --hpo-surface", lows.length === 0, lows.join(", "));
  }
  // Vessels at one scale (tvofi's v11.0.3 review): the drawn cylinder, width squared times height, holds the configured
  // litres on every kind of tank, between two readable bounds.
  {
    const boxesOf = (label) => {
      const topo = pvCells.find((c) => c.label === label).setup_topology;
      return { topo, boxes: pvGeom(topo.plant, pvNet(topo.plant)).boxes };
    };
    const sizeOf = (b) => `${b.w}x${b.h}`;
    const equal = boxesOf("two tank + tanks 750/750/300 L").boxes;
    const apart = boxesOf("two tank").boxes;
    check("process view vessels: a 750 L wood tank and a 750 L buffer tank draw at equal size; 500 L and 300 L do not",
      sizeOf(equal.wood_tank) === sizeOf(equal.buffer_tank) && apart.wood_tank.h > apart.buffer_tank.h && apart.wood_tank.w > apart.buffer_tank.w,
      `${sizeOf(equal.wood_tank)} ${sizeOf(equal.buffer_tank)} ${sizeOf(apart.wood_tank)} ${sizeOf(apart.buffer_tank)}`);
    const perLitre = [];
    for (const c of pvCells) {
      const { plant } = c.setup_topology;
      const { boxes } = pvGeom(plant, pvNet(plant));
      for (const p of plant.parts) {
        if (!(p.volume_l >= 200 && p.volume_l <= 1000)) continue;
        perLitre.push({ at: `${c.label}:${p.id}`, k: (boxes[p.id].w ** 2 * boxes[p.id].h) / p.volume_l });
      }
    }
    const ks = perLitre.map((x) => x.k);
    const spread = Math.max(...ks) / Math.min(...ks);
    check(`process view vessels: over ${ks.length} buffer, wood and hot-water tanks of 200 to 1000 L the drawn cylinder holds the same litres per unit, within pixel rounding`,
      ks.length > 0 && spread < 1.05, String(spread));
    const [least, most] = ["two tank + tanks 120/120/60 L", "two tank + tanks 3000/3000/1500 L"].map((l) => boxesOf(l).boxes);
    const ids = ["wood_tank", "buffer_tank", "dhw_tank"];
    check("process view vessels: below and above the bounds every tank stops at the same smallest and largest readable size",
      new Set(ids.map((id) => sizeOf(least[id]))).size === 1 && new Set(ids.map((id) => sizeOf(most[id]))).size === 1
      && least.wood_tank.w === 72 && most.wood_tank.w > equal.wood_tank.w, `${sizeOf(least.wood_tank)} ${sizeOf(most.wood_tank)}`);
    const { topo } = boxesOf("two tank + tanks 750/750/300 L");
    const litres = [...pvView(topo, {}, {}).matchAll(/pv-litres"[^>]*>([^<]*)</g)].map((m) => m[1]).sort().join();
    // An external station holds no water of its own: the smallest size, and no litres.
    const station = pvCells.find((c) => c.setup_topology.plant.parts.some((p) => p.variant === "external_station")).setup_topology;
    const at = (v) => {
      const plant = { ...station.plant, parts: station.plant.parts.map((p) => (p.id === "dhw_tank" ? { ...p, volume_l: v } : p)) };
      const svg = pvView({ ...station, plant }, {}, {});
      const part = svg.slice(svg.indexOf('data-part="dhw_tank"')).split("</g>")[0];
      return [pvGeom(plant, pvNet(plant)).boxes.dhw_tank.w, /pv-litres/.test(part), /NaN/.test(svg)].join();
    };
    check("process view vessels: an exchanger with no volume of its own draws at the smallest size without litres, and an unknown volume never breaks the drawing",
      at(0) === "72,false,false" && at(30) === "72,true,false" && at(undefined).endsWith("false") && at("x").endsWith("false"), [at(0), at(30), at("x")].join(" | "));
    check("process view vessels: each tank carries its litres", litres === "300 L,750 L,750 L", litres);
  }
  // The house circulation pump (tvofi's v11.0.3 review): with nothing watching it, it is taken as running; a watched one keeps its reading.
  {
    const cases = [
      ["unwatched", { heat_pump_switch_entity: "off" }, true, "assumed"],
      ["unwatched, supply no warmer than the room", { house_supply_temp_entity: "20", indoor_temp_entity: "21" }, true, "assumed"],
      ["watched, on", { space_circulation_pump_entity: "on" }, true, "assumed"],
      ["watched, off", { space_circulation_pump_entity: "off" }, false, "calculated"],
      ["watched, reads nothing", { space_circulation_pump_entity: "unavailable" }, false, null],
      ["metered at rest", { house_flow_meter_entity: "0" }, false, "measured"],
      ["metered", { house_flow_meter_entity: "10" }, true, "measured"],
      ["metered, reads nothing", { house_flow_meter_entity: "unavailable" }, false, null],
    ];
    const bad = [];
    for (const c of pvCells) {
      const { plant } = c.setup_topology;
      const net = pvNet(plant);
      const out = net.segments.find((s) => s.from === "pump_space.out");
      for (const [name, vals, runs, label] of cases) {
        const { read, topo, states } = pvRead(c.setup_topology, vals);
        const f = pvFlows(plant, net, read, {});
        const off = Object.values(pvBalance(net, f.flows)).filter((v) => Math.abs(v) > 1e-9);
        if ((f.flows[out.id] >= 0.01) !== runs || (label ? f.labels[out.id] !== label : f.labels[out.id] === "measured") || off.length) bad.push(`${c.label} ${name}: ${f.flows[out.id]} ${f.labels[out.id]}`);
        if (c !== owner) continue;
        const svg = pvView(topo, states, {});
        const part = svg.slice(svg.indexOf('data-part="pump_space"')).split("</g>")[0];
        const pipe = svg.slice(svg.indexOf(`data-seg="${out.id}"`)).split("</g>")[0];
        if (/class="pv-pump on"/.test(part) !== runs || / data-on/.test(part) !== runs || /pv-dots/.test(pipe) !== runs || /pv-chevron/.test(pipe) !== runs) bad.push(`${name}: drawn otherwise`);
      }
    }
    check(`process view circulation pump: over ${pvCells.length} cells an unwatched pump runs, assumed, and draws running with flow; a watched or metered one keeps its reading`,
      bad.length === 0, bad.slice(0, 4).join(" | "));
    const { topo, states } = pvRead(owner.setup_topology, {});
    const bare = pvView(topo, states, {});
    check("process view circulation pump: the assumed house flow claims no heat output for a heat pump nobody reads",
      /Heat output<\/span><span class="tile-v"><span class="tile-n">—/.test(bare) && !/data-seg="s\d+"[^>]*data-label="measured"/.test(bare));
  }
  // The visual pass: one ramp for pipes, vessels and legend, readable ink on every tint, valve bodies that meet their pipes, whole CSS rules.
  {
    const rgb = (t, dark) => pvRamp(t, dark, 70).match(/\d+/g).map(Number);
    const at = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => 10 + i * 6);
    const grey = [];
    for (const dark of [false, true]) for (const t of at) { const c = rgb(t, dark); if (Math.max(...c) - Math.min(...c) < 70) grey.push(`${dark ? "dark" : "light"} ${t}: ${c}`); }
    const toks = vm.runInContext("CARD_TOKENS", ctx);
    // The control: a straight blend of the same tokens does fade at its middle.
    const blend = [1, 3, 5].map((i) => ["--hpo-series-outdoor", "--hpo-heat"].reduce((sum, n) => sum + parseInt(toks[n].light.slice(i, i + 2), 16) / 2, 0));
    check("process view ramp: no temperature between its two tokens fades to grey, as their straight blend does",
      grey.length === 0 && Math.max(...blend) - Math.min(...blend) < 70, `${grey.join(" | ")} control ${blend}`);
    const ends = [false, true].flatMap((dark) => [["--hpo-series-outdoor", 10], ["--hpo-heat", 70]].map(([name, t]) => {
      const lit = toks[name][dark ? "dark" : "light"];
      return Math.max(...rgb(t, dark).map((v, i) => Math.abs(v - parseInt(lit.slice(1 + i * 2, 3 + i * 2), 16))));
    }));
    check("process view ramp: its ends are the two tokens", Math.max(...ends) <= 1, ends.join());
    const bar = vm.runInContext("processRampBarHtml", ctx)(70, true);
    check("process view ramp: the legend's stops are the ramp's own colours", at.filter((_, i) => i % 2 === 0).every((t) => bar.includes(pvRamp(t, true, 70))), bar);
    const css = cardSrc.slice(cardSrc.indexOf("/* The setup tab's process view"), cardSrc.indexOf(".dlg-tabs {"));
    const tint = Number((/\.pv-vessel-tint \{ opacity: ([\d.]+)/.exec(css) || [])[1]);
    const lum = (c) => c.map((v) => { const x = v / 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
    const lit = (name, dark) => [1, 3, 5].map((i) => parseInt(toks[name][dark ? "dark" : "light"].slice(i, i + 2), 16));
    const low = [];
    for (const dark of [false, true]) {
      for (const t of at) {
        const under = rgb(t, dark).map((v, i) => v * tint + lit("--hpo-surface-2", dark)[i] * (1 - tint));
        const [a, b] = [lum(lit("--hpo-ink", dark)), lum(under)];
        const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        if (!(ratio >= 4.5)) low.push(`${dark ? "dark" : "light"} ${t}: ${ratio.toFixed(2)}`);
      }
    }
    check("process view vessels: readings reach 4.5:1 on every temperature's tint in both themes", low.length === 0, low.join(" | "));
    const flat = css.replace(/\$\{[\s\S]*?\}/g, "0");
    check("process view CSS: every rule closes once", !/\}\s*;/.test(flat) && (flat.match(/\{/g) || []).length === (flat.match(/\}/g) || []).length);
    const gaps = [];
    for (const c of pvCells) {
      const { plant } = c.setup_topology;
      const g = pvGeom(plant, pvNet(plant));
      const svg = pvView(c.setup_topology, {}, {});
      for (const p of plant.parts.filter((x) => ["mixing_valve", "slab_shunt", "diverter"].includes(x.kind))) {
        const b = g.boxes[p.id];
        const part = svg.slice(svg.indexOf(`data-part="${p.id}"`)).split("</g>")[0];
        for (const m of part.matchAll(/data-port="\w+" d="M([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) Z/g)) {
          const [cx, cy, x1, y1, x2, y2] = m.slice(1).map(Number);
          const [mx, my] = [(x1 + x2) / 2 - cx, (y1 + y2) / 2 - cy];
          if (Math.abs(Math.abs(mx) - b.w / 2) > 0.01 && Math.abs(Math.abs(my) - b.h / 2) > 0.01) gaps.push(`${c.label}:${p.id}`);
        }
      }
    }
    check("process view valves: each port's body reaches the pipe it meets", gaps.length === 0, gaps.slice(0, 3).join(" | "));
  }
  // The KPI strip's rows.
  {
    const two = pvCells.find((c) => c.label === "two tank");
    const tiles = (vals, opts = {}) => {
      const { topo, read } = pvRead(two.setup_topology, vals);
      const net = pvNet(topo.plant);
      const f = { ...pvFlows(topo.plant, net, read, {}), segments: net.segments };
      return pvTiles(topo.plant, f, read, { topo, ...opts });
    };
    const assumed = tiles({ heat_pump_power_entity: "2", heat_pump_switch_entity: "on" });
    const calc = tiles({ heat_pump_power_entity: "2", heat_pump_switch_entity: "on", heat_pump_thermal_power_entity: "6" });
    const twoCop = pvCells.find((c) => c.label === "two tank + cop sensor");
    const copRead = pvRead(twoCop.setup_topology, { heat_pump_power_entity: "2", heat_pump_switch_entity: "on", heat_pump_cop_entity: "3.7" });
    const copNet = pvNet(copRead.topo.plant);
    const copFlows = { ...pvFlows(copRead.topo.plant, copNet, copRead.read, {}), segments: copNet.segments };
    const directCop = pvTiles(copRead.topo.plant, copFlows, copRead.read, { topo: copRead.topo });
    check("process view KPI: COP now is omitted when Q is assumed, shown when Q is measured", !/COP now/.test(assumed) && /COP now/.test(calc) && /3\.0/.test(calc));
    check("process view KPI: direct heat_pump_cop_entity displays COP now as measured even when Q is assumed",
      /COP now/.test(directCop) && /3\.7/.test(directCop) && /measured/.test(directCop), directCop);
    const noReturn = tiles({ buffer_tank_temp_entity: "45" });
    const stored = tiles({ buffer_tank_temp_entity: "45", house_return_temp_entity: "30" });
    check("process view KPI: Stored is omitted without the return probe, and sums the stores above it",
      !/Stored/.test(noReturn) && /Stored/.test(stored));
    const both = tiles({ buffer_tank_temp_entity: "40", wood_tank_top_entity: "70", wood_tank_bottom_entity: "50", house_return_temp_entity: "30" });
    // 300 L at 10 K and 500 L at a mean 30 K over the return, by the plant's own water constants.
    const est = two.setup_topology.plant.estimate;
    const want = (((300 * 10 + 500 * 30) * est.water_kg_per_l * est.water_cp_kj_per_kg_k) / 3600).toFixed(1);
    check("process view KPI: Stored adds the wood tank's heat to the buffer's", both.includes(`>${want}<`) && /Buffer tank · Wood tank/.test(both), both);
    const bare = tiles({});
    check("process view KPI: a configured part whose probe is absent reads — and not configured, never a figure",
      /Hot water<\/span><span class="tile-v"><span class="tile-n">—/.test(bare) && /not configured/.test(bare) && /Outdoor/.test(bare) && /Indoor/.test(bare));
    const set = tiles({ dhw_temp_entity: "50" }, { dhwSetpoint: 55 });
    check("process view KPI: Hot water carries the published set-point", /set 55/.test(set));
    // The meter's leg: on the A leg it reads ~0 while hot water charges.
    const meterA = pvCells.find((c) => c.label === "two tank");
    const meterC = pvCells.find((c) => c.label === "two tank + meter sees dhw");
    const legs = (cell, meter) => {
      const { topo, read } = pvRead(cell.setup_topology, { flow_meter_entity: meter, heat_pump_switch_entity: "on", heat_pump_power_entity: "2" });
      const net = pvNet(topo.plant);
      const f = pvFlows(topo.plant, net, read, { dhwActive: true });
      const of = (pred) => { const s = net.segments.find(pred); return [f.flows[s.id], f.labels[s.id]]; };
      return { a: of((s) => s.leg === "a"), b: of((s) => s.leg === "b"), common: of((s) => s.from === "heat_pump.out") };
    };
    const la = legs(meterA, "0");
    const lc = legs(meterC, "12");
    check("process view meter leg: on the A leg the meter reads the A leg (~0, measured) while charging, B is estimated; on the common leg it measures the common",
      la.a[1] === "measured" && Math.abs(la.a[0]) < 1e-9 && la.b[1] !== "measured" && la.b[0] > 0 && lc.common[1] === "measured",
      JSON.stringify({ la, lc }));
  }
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
    // 1. Cooling, over every spelling the mode table reads.
    const cool = JSON.parse(execFileSync("python3", ["-c",
      "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from heatpump_optimizer import pump_mode;"
      + "from heatpump_optimizer.topology import describe_setup;"
      + "cfg={'topology_layout':'single_tank_valve','two_zone_mode':'on','mixing_valve_mode':'manual','buffer_tank_volume':200.0,'dhw_enabled':True,'heat_pump_mode_entity':'select.m'};"
      + "opts=[(o,m.cooling) for m in pump_mode.MODES.values() for o in (m.key,m.label,*m.options)];"
      + "print(json.dumps({'topo':describe_setup(cfg),'bare':describe_setup({**cfg,'no_cooling_circuit':True}),'opts':opts}))"],
    { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    const summer = { heat_pump_switch_entity: "on", heat_pump_power_entity: "2.1", heat_pump_thermal_power_entity: "7.4", flow_meter_entity: "14.5",
      heat_pump_supply_temp_entity: "12", heat_pump_return_temp_entity: "17", house_flow_meter_entity: "11.2" };
    const inMode = (mode, more = {}, topo = cool.topo) => view(topo, { ...summer, heat_pump_mode_entity: mode, ...more });
    const wrong = cool.opts.filter(([word, cooling]) => {
      const html = inMode(word);
      return />cooling</.test(partOf(html, "heat_pump")) !== cooling || / data-on/.test(partOf(html, "cooling")) !== cooling
        || (tileOf(html, "process.tile_cooling_output") !== null) !== cooling || (tileOf(html, "process.tile_heat_output") !== null) === cooling;
    });
    check(`process view cooling: over the ${cool.opts.length} words of the mode table a cooling mode names the heat pump, lights the Cooling box and names the tile, and no other mode does`,
      cool.opts.length >= 15 && wrong.length === 0, JSON.stringify(wrong));
    const pairs = [{}, { heat_pump_switch_entity: "off" }, { heat_pump_switch_entity: "unknown", heat_pump_power_entity: "unknown", heat_pump_thermal_power_entity: "unknown", flow_meter_entity: "unknown" }];
    check("process view cooling: the same readings with heat and with cool never draw the same picture, running, stopped or unread",
      pairs.every((more) => inMode("cool", more) !== inMode("heat", more)));
    const unread = ["unavailable", "unknown", "", "auto", "defrosting"].map((m) => inMode(m)).concat(view(cool.topo, summer));
    check("process view cooling: a mode nobody reads, or a word the mode table does not hold, is never called cooling",
      unread.every((h) => !/>cooling|Cooling output/.test(h) && !/ data-on/.test(partOf(h, "cooling"))));
    check("process view cooling: with no cooling circuit drawn the status still says so", />cooling</.test(partOf(inMode("cool", {}, cool.bare), "heat_pump")));
    const signed = inMode("cool", { heat_pump_thermal_power_entity: "-7.4" });
    const byFlow = inMode("cool", { heat_pump_thermal_power_entity: "unavailable" });
    const lift = (14.5 / 60) * cool.topo.plant.estimate.water_kg_per_l * cool.topo.plant.estimate.water_cp_kj_per_kg_k * 5;
    check("process view cooling: a meter that counts cooling as negative shows its size, and without a meter the figure uses the measured drop",
      tileOf(signed, "process.tile_cooling_output") === "7.4 kW measured" && tileOf(byFlow, "process.tile_cooling_output") === `${lift.toFixed(1)} kW calculated`,
      [tileOf(signed, "process.tile_cooling_output"), tileOf(byFlow, "process.tile_cooling_output"), lift].join(" | "));
    check("process view cooling: no COP is calculated from cooling", !/^\d/.test(tileOf(inMode("cool"), "process.tile_cop") || ""), String(tileOf(inMode("cool"), "process.tile_cop")));

    // 2. Every word the view can draw resolves, in every language: over the cells, each run state and the alerts.
    const raw = new Set();
    const seen = new Set();
    for (const lang of langs) {
      pvSetLang(lang);
      for (const c of pvCells) {
        for (const vals of [PV_RUN.none, PV_RUN.stopped, PV_RUN.metered, PV_RUN.vvcOn]) {
          const html = view(c.setup_topology, vals);
          for (const m of html.matchAll(/>([^<]*\b(?:process|setup)\.[a-z_.]+)/g)) raw.add(`${lang} ${m[1]}`);
          for (const m of html.matchAll(/data-label="(\w+)"/g)) seen.add(m[1]);
        }
      }
    }
    pvSetLang("en");
    const lost = langs.flatMap((lang) => [...seen].filter((l) => !strings[lang][`process.label_${l}`]).map((l) => `${lang}:${l}`));
    check("process view words: every flow label the solver writes is a word in all six languages, and no program key is drawn",
      ["measured", "calculated", "assumed", "set"].every((l) => seen.has(l)) && lost.length === 0 && raw.size === 0, [...lost, ...raw].slice(0, 6).join(" | "));

    // 3. The drawing is as wide as its localized labels.
    const cut = [];
    for (const lang of langs) {
      pvSetLang(lang);
      for (const c of pvCells) {
        const g = pvGeom(c.setup_topology.plant, pvNet(c.setup_topology.plant));
        const right = Math.max(...g.labels.map((l) => l.x + l.w), g.ends.taps ? g.ends.taps.x + 8 + strings[lang]["process.to_taps"].length * 6 : 0);
        if (right > g.width) cut.push(`${lang} ${c.label}: ${Math.round(right - g.width)}`);
      }
    }
    pvSetLang("en");
    check("process view width: in six languages no title, status or tap label passes the drawing's edge", cut.length === 0, cut.slice(0, 4).join(" | "));

    // 4. A silent sensor is not an empty slot.
    const slotted = pvCells.find((c) => c.label === "two tank + cop sensor").setup_topology;
    const tileKeys = { outdoor: "outdoor_temp_entity", heat_output: "heat_pump_thermal_power_entity", cop: "heat_pump_cop_entity", stored: "house_return_temp_entity",
      hot_water: "dhw_temp_entity", indoor: "indoor_temp_entity" };
    const silentAll = view(slotted, Object.fromEntries(Object.values(tileKeys).concat("buffer_tank_temp_entity", "heat_pump_power_entity").map((k) => [k, "unavailable"])));
    const none = view(slotted, {});
    const said = (html) => Object.fromEntries(Object.keys(tileKeys).map((k) => [k, tileOf(html, `process.tile_${k}`)]));
    check("process view silent sensors: every tile whose sensor is assigned and reads nothing stays and says no reading; an empty slot says not configured",
      Object.values(said(silentAll)).every((v) => v === "— no reading") && !/not configured<\/span>/.test(silentAll)
      && ["outdoor", "heat_output", "hot_water", "indoor"].every((k) => said(none)[k] === "— not configured") && !/no reading/.test(none),
      JSON.stringify([said(silentAll), said(none)]));
    const storeSilent = view(slotted, { house_return_temp_entity: "30", buffer_tank_temp_entity: "unavailable" });
    check("process view silent sensors: Stored says no reading when the return reads and the tanks do not", tileOf(storeSilent, "process.tile_stored") === "— no reading", String(tileOf(storeSilent, "process.tile_stored")));

    // 5. One heat figure: the cabinet's is the tile's, and electricity is named.
    const figures = [];
    for (const [name, vals] of [["electric only", { heat_pump_switch_entity: "on", heat_pump_power_entity: "2.1", flow_meter_entity: "14.5" }],
      ["heat meter", { heat_pump_switch_entity: "on", heat_pump_power_entity: "2.1", heat_pump_thermal_power_entity: "7.4" }],
      ["stopped", { heat_pump_switch_entity: "off", heat_pump_power_entity: "0.1" }], ["nothing", {}]]) {
      const html = view(slotted, vals);
      const hero = (/class="pv-hero[^>]*>([^<]*)</.exec(partOf(html, "heat_pump")) || [])[1];
      const tile = (tileOf(html, "process.tile_heat_output") || "").split(" ");
      const want = tile[0] === "—" ? "—" : `${tile[0]} kW`;
      const electric = "heat_pump_power_entity" in vals;
      if (hero !== want || new RegExp(`>electric ${vals.heat_pump_power_entity} kW<`).test(partOf(html, "heat_pump")) !== electric) figures.push(`${name}: ${hero} / ${tile.join(" ")}`);
    }
    check("process view heat pump: the figure on it is the Heat output tile's, and its electricity is named", figures.length === 0, figures.join(" | "));

    // 6. No COP out of heat that is not made.
    const cops = [["-3.2", "on"], ["0", "on"], ["7.4", "on"]].map(([q, sw]) => tileOf(view(slotted, { heat_pump_switch_entity: sw, heat_pump_power_entity: "2.1",
      heat_pump_thermal_power_entity: q, heat_pump_defrost_entity: "on" }), "process.tile_cop"));
    check("process view COP: none is calculated from heat at or below zero", cops.join() === "— no heat right now,— no heat right now,3.5 calculated", cops.join());

    // 11, 12, 13: what colour an unread pipe has, what the gauge shows, where the scale stops.
    const unreadPipes = pvCells.filter((c) => c.setup_topology.plant.parts.some((p) => p.kind === "dhw_tank")).flatMap((c) => [...pvView(c.setup_topology, {}, {})
      .matchAll(/data-seg="(\w+)"[\s\S]*?class="(pv-pipe[^"]*)"/g)].map(([, id, cls]) => ({ cls, cold: pvNet(c.setup_topology.plant).segments.find((s) => s.id === id).from === "cold" })));
    const cssRule = (sel) => (new RegExp(`\\n\\s*${sel.replace(/\./g, "\\.")} \\{([^}]*)\\}`).exec(cardSrc) || [])[1] || "";
    check("process view pipes: only the cold mains is blue without a sensor",
      unreadPipes.some((p) => p.cold) && unreadPipes.every((p) => /pv-mains/.test(p.cls) === p.cold)
      && /--hpo-accent/.test(cssRule(".pv-mains")) && !/stroke:/.test(cssRule(".pv-side-potable") + cssRule(".pv-side-recirc")));
    const gauge = view(owner.setup_topology, { wood_tank_top_entity: "76", wood_tank_bottom_entity: "41" });
    check("process view vessels: the gauge shows the mean of the tank's two sensors", /pv-sight-level"[^>]*data-ramp="58.5"/.test(partOf(gauge, "wood_tank")));
    check("process view vessels: the legend says between which volumes the scale holds", langs.every((lang) => {
      pvSetLang(lang);
      const note = (/<p class="pv-legend">([^<]*)/.exec(pvView(owner.setup_topology, {}, {})) || [])[1] || "";
      return /\b200\b.*\b1000 L/.test(note);
    }));
    pvSetLang("en");
    // 10. A standing pipe keeps its opacity and gains an outline in the equipment colour.
    const still = view(owner.setup_topology, PV_RUN.stopped);
    check("process view pipes: a standing pipe has a thin outline in the equipment colour, a running one its casing",
      [...still.matchAll(/<g class="pv-seg"[\s\S]*?<\/g>/g)].every(([g]) => /pv-pipe[^"]* still"/.test(g) === /pv-casing still"/.test(g) && /pv-core"/.test(g) === /pv-casing still"/.test(g))
      && /pv-casing still"/.test(still) && /--hpo-ink-2/.test(cssRule(".pv-casing.still")) && /opacity: 0\.45/.test(cssRule(".pv-pipe.still")));
    // 8. The scroll hint stands above the drawing.
    check("process view scroll hint: it stands before the drawing", none.indexOf("pv-scroll-hint") > 0 && none.indexOf("pv-scroll-hint") < none.indexOf('class="pv-canvas"'));
  }
  // The switch: Setup is the default and unchanged; Process draws the view.
  {
    const topo = owner.setup_topology;
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.setup_topology = topo;
    const p = build(st);
    p._onCardClick({});
    p.dialog.page = "setup";
    p._render();
    const setupHtml = p._setupPageHtml();
    const bare = { ...topo };
    delete bare.plant;
    st[DEFAULT_SPACE].attributes.setup_topology = bare;
    p._render();
    const without = p._setupPageHtml();
    st[DEFAULT_SPACE].attributes.setup_topology = topo;
    p.setupView = "process";
    p._render();
    const proc = p._setupPageHtml();
    check("process view switch: Setup is the default, and its page is the page without a plant plus the switch",
      /data-setup-view="setup"[^>]*>/.test(setupHtml) && /dlg-tab active[^>]*data-setup-view="setup"/.test(setupHtml)
      && setupHtml.replace(/<div class="dlg-tabs pv-switch"[\s\S]*?<\/button><\/div>/, "") === without && !/pv-switch/.test(without));
    check("process view switch: Process draws the KPI strip and the plant", /class="tiles pv-kpi"/.test(proc) && /class="pv-svg"/.test(proc) && !/setup-svg/.test(proc));
    check("process view switch: Process tab carries the BETA badge only when a plant is published",
      /data-setup-view="process"[^>]*>[^<]*<span class="pv-beta">BETA<\/span><\/button>/.test(setupHtml)
      && /data-setup-view="process"[^>]*>[^<]*<span class="pv-beta">BETA<\/span><\/button>/.test(proc)
      && !/pv-beta/.test(without));
  }
  // (e) The setup tab's plumbing editor (R11-OWNER-TWO-TANK-COUPLING-COP P3): an answer changed on the
  // Process view redraws the plant at once, and Save sends it through apply_topology with the stored layout.
  {
    const cellTopo = (label) => pvCells.find((c) => c.label === label).setup_topology;
    const clickOn = (el) => (el._listeners.click || []).map((f) => f({ stopPropagation() {}, preventDefault() {} }));
    const open = (topo, admin = true) => {
      const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
      st[DEFAULT_SPACE].attributes.setup_topology = topo;
      const p = build(st);
      if (!admin) p._hass.user = { is_admin: false };
      p._onCardClick({});
      p.dialog.page = "setup";
      p.setupView = "process";
      p._render();
      return p;
    };
    const svgOf = (html) => (html.match(/<svg[^>]*class="pv-svg"[\s\S]*?<\/svg>/) || [""])[0];
    const edit = async (topo, key, value) => {
      const p = open(topo);
      const before = p._setupPageHtml();
      const calls = [];
      p._hass.callService = async (domain, service, data) => { calls.push([domain, service, data]); };
      const answer = [...p.shadowRoot.querySelectorAll("[data-plumbing]")]
        .find((b) => b.dataset.plumbing === key && b.dataset.value === value);
      await Promise.all(clickOn(answer));
      const edited = p._setupPageHtml();
      await Promise.all(clickOn(p.shadowRoot.querySelector(".plumbing-save")));
      return { before, edited, calls, after: p._setupPageHtml() };
    };
    const two = cellTopo("two tank");
    const joined = await edit(two, "tank_coupling", "joined");
    check("(e) plumbing editor: joining the tanks redraws the plant as the stored answer will, before the save",
      svgOf(joined.before) !== "" && svgOf(joined.edited) !== svgOf(joined.before)
      && svgOf(joined.edited) === svgOf(open(cellTopo("two tank + tanks joined, inlet buffer_bottom"))._setupPageHtml()),
      `${svgOf(joined.edited).length} ${svgOf(joined.before).length}`);
    check("(e) plumbing editor: Save calls apply_topology with the stored layout and only the changed answer, then clears the edit",
      joined.calls.length === 1 && joined.calls[0][0] === "heatpump_optimizer" && joined.calls[0][1] === "apply_topology"
      && JSON.stringify(joined.calls[0][2]) === JSON.stringify({ layout: "two_tank_4way", tank_coupling: "joined" })
      && /class="plumbing-save" disabled/.test(joined.after), JSON.stringify(joined.calls));
    // The plant the coordinator publishes once the jacket answer is stored: the "two tank" cell's config plus the key.
    const storedJacket = JSON.parse(execFileSync("python3", ["-c",
      "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from plant_cells import TWO_TANK;"
      + "from heatpump_optimizer.topology import describe_setup;"
      + "print(json.dumps(describe_setup({**TWO_TANK,'dhw_exchanger':'jacket'})))"],
    { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    const jacket = await edit(two, "dhw_exchanger", "jacket");
    check("(e) plumbing editor: the separate tank's exchanger, answered jacket, draws the jacket and saves dhw_exchanger",
      svgOf(jacket.edited) !== svgOf(jacket.before) && /pv-shell/.test(svgOf(jacket.edited))
      && svgOf(jacket.edited) === svgOf(open(storedJacket)._setupPageHtml())
      && JSON.stringify(jacket.calls[0][2]) === JSON.stringify({ layout: "two_tank_4way", dhw_exchanger: "jacket" }),
      JSON.stringify(jacket.calls));
    const inlet = await edit(cellTopo("two tank + tanks joined, inlet buffer_bottom"), "pump_inlet", "joining_pipe");
    check("(e) plumbing editor: moving the inlet to the joining pipe draws the inlet tee and saves pump_inlet",
      svgOf(inlet.edited) === svgOf(open(cellTopo("two tank + tanks joined, inlet joining_pipe"))._setupPageHtml())
      && svgOf(inlet.edited) !== svgOf(inlet.before)
      && JSON.stringify(inlet.calls[0][2]) === JSON.stringify({ layout: "two_tank_4way", pump_inlet: "joining_pipe" }),
      JSON.stringify(inlet.calls));
    // Every cell: the editor offers the coupling answers only on two_tank_4way and the exchanger only on a
    // separate hot-water tank; an unanswered answer is shown as its typical value, and marked typical.
    const answersOf = vm.runInContext("plumbingAnswers", ctx);
    const drawnOf = vm.runInContext("plumbingDrawn", ctx);
    const offerBad = [];
    for (const c of pvCells) {
      const topo = c.setup_topology;
      if (!topo.plant) continue;
      const got = Object.keys(answersOf(topo.plant)).sort().join(",");
      const tank = topo.plant.parts.find((x) => x.kind === "dhw_tank");
      const want = [...(topo.layout === "two_tank_4way" ? ["pump_inlet", "tank_coupling"] : []),
        ...(tank && tank.variant === "separate" ? ["dhw_exchanger"] : [])].sort().join(",");
      if (got !== want) offerBad.push(`${c.label}: ${got} != ${want}`);
      if (drawnOf(topo.plant, {}) !== topo.plant) offerBad.push(`${c.label}: an empty edit redraws`);
    }
    check(`(e) plumbing editor census: over ${pvCells.length} cells, the answers offered are exactly the layout's and the tank's, and an unedited plant is drawn as published`,
      pvCells.length > 0 && offerBad.length === 0, offerBad.slice(0, 4).join(" | "));
    const typ = answersOf(two.plant);
    check("(e) plumbing editor: an unanswered install shows separate tanks, the buffer-bottom inlet and the coil, each typical",
      JSON.stringify(typ) === JSON.stringify({ tank_coupling: { value: "separate", typical: true },
        pump_inlet: { value: "buffer_bottom", typical: true }, dhw_exchanger: { value: "coil", typical: true } }),
      JSON.stringify(typ));
    const single = pvCells.find((c) => c.setup_topology.plant && c.setup_topology.layout !== "two_tank_4way"
      && !c.setup_topology.plant.parts.some((x) => x.kind === "dhw_tank"));
    const viewer = open(two, false)._setupPageHtml();
    check("(e) plumbing editor: absent on a layout with no answer to give, and for a non-admin; the drawing is the admin's",
      !/data-plumbing=/.test(open(single.setup_topology)._setupPageHtml()) && !/plumbing-bar/.test(viewer)
      && svgOf(viewer) === svgOf(joined.before), single.label);
  }
}
console.log("fails",fails);process.exit(fails?1:0);