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
const card = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
const dump = collect(card.shadowRoot).join("\n");

check("renders an <svg>", /<svg/.test(dump));
check("draws polyline/path data", /(<polyline|<path)/.test(dump));
check("draws heating bars", /<rect/.test(dump));
const scenario1Legend = expandedDump(card);
check("legend has all eight series", ["Electricity price","DHW heating","Space heating","Actioned power","Outdoor temperature","DHW tank temperature","House temperature","Solar irradiance"].every(l=>scenario1Legend.includes(l)));
check("shows a cost or energy summary", /kWh|SEK/.test(dump));
check("default entity ids match a real install", !/No plan data available yet/.test(dump));

// Toggling a series off must change the rendered output.
const before = dump;
card.legend.onChipClick({ currentTarget: { getAttribute: (k) => (k === "data-key" ? "dhw_temp" : null) } });
const after = collect(card.shadowRoot).join("\n");
check("toggling a series changes the chart", after !== before);
check("toggle persisted to localStorage", Object.keys(store).length > 0);

// --- Scenario 2: user renamed the entities; discovery via plan_kind --------
const renamed = build(mkStates("sensor.my_heat_plan", "sensor.my_water_plan", true));
const renamedDump = collect(renamed.shadowRoot).join("\n");
check("discovers renamed entities by plan_kind", !/No plan data available yet/.test(renamedDump) && /<svg/.test(renamedDump));

// --- Scenario 3: older integration without plan_kind; suffix fallback ------
const legacy = build(mkStates("sensor.space_heating_plan", "sensor.dhw_heating_plan", false));
const legacyDump = collect(legacy.shadowRoot).join("\n");
check("falls back to name-suffix discovery", !/No plan data available yet/.test(legacyDump) && /<svg/.test(legacyDump));

// --- Scenario 3b: id generations across the #1333 move ---------------------
// #1333 moved the two plan sensors' suggested ids (new installs only). An
// install upgraded from before keeps the OLD registry ids and may carry no
// plan_kind marker (that marker is #1227-era). So the card has to resolve
// the pre-#1333 pair by suffix alone. A fresh install resolves the new pair
// the same way. Pin both, and pin that the pair is what it was handed --
// a derivation or a scan that grabbed the other generation would still draw
// a chart, so the check reads the resolved id, not just "no error".
const pre1333 = build(mkStates(
  "sensor.heat_pump_optimizer_space_heating_plan",
  "sensor.heat_pump_optimizer_dhw_heating_plan", false));
check("resolves a pre-#1333 device-prefixed id with no marker",
  !/No plan data available yet/.test(collect(pre1333.shadowRoot).join("\n")) && /<svg/.test(collect(pre1333.shadowRoot).join("\n")));
check("the pre-#1333 pair resolves to the ids it was given",
  pre1333.plan.resolveEntity("space") === "sensor.heat_pump_optimizer_space_heating_plan" &&
  pre1333.plan.resolveEntity("dhw") === "sensor.heat_pump_optimizer_dhw_heating_plan",
  pre1333.plan.resolveEntity("space") + " / " + pre1333.plan.resolveEntity("dhw"));
const fresh = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, false));
check("the post-#1333 pair resolves to the ids it was given",
  fresh.plan.resolveEntity("space") === DEFAULT_SPACE &&
  fresh.plan.resolveEntity("dhw") === DEFAULT_DHW,
  fresh.plan.resolveEntity("space") + " / " + fresh.plan.resolveEntity("dhw"));

// --- Scenario 4: nothing published; message must be actionable -------------
const empty = build({});
const emptyDump = collect(empty.shadowRoot).join("\n");
check("reports missing entities clearly", /no entity found/.test(emptyDump) && /Developer Tools/.test(emptyDump));

// --- Scenario 5: explicit config overrides discovery -----------------------
const explicit = build(
  { ...mkStates("sensor.a_plan", "sensor.b_plan", true), ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true) },
  { space_entity: "sensor.a_plan", dhw_entity: "sensor.b_plan" }
);
check("explicit config is honoured", explicit.plan.resolveEntity("space") === "sensor.a_plan");

// --- Scenario 6: click to expand ------------------------------------------
const exp = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
const collapsed = collect(exp.shadowRoot).join("\n");
check("collapsed card offers an expand affordance",
  /class="expand"/.test(collapsed) && /ha-card class="clickable"/.test(collapsed));
check("no dialog is rendered until asked for", !/<dialog/.test(collapsed));

exp._onCardClick({});
const opened = collect(exp.shadowRoot).join("\n");
check("clicking the card opens a dialog", exp.dialog.expanded && /<dialog/.test(opened));
check("the dialog uses showModal-capable markup", /dialog class="expanded"/.test(opened));

// Lovelace does not only hand a card `hass` and `config`. `hui-card` writes
// its own properties straight onto the card element -- `preview`, `editMode`
// and `layout` among them -- and an element property the card also uses for
// its own state is simply overwritten. That is not hypothetical: it shipped.
// A real install's card carried
//
//   props: ...,_onCardClick,_onExpandClick,preview,editMode
//   hasLayout: false
//
// with `layout` still listed but holding Lovelace's value, so the first
// render that reached `attachBody` died on `this.layout.attach` -- and only
// the expanded view reaches it, because `sync` returns early when there is no
// dialog in the shadow root. The card looked perfect until it was expanded.
//
// So the contract this asserts is: the card keeps working after Lovelace has
// written the properties it writes. The names are taken from hui-card, and
// `layout` is the one that actually collided.
const hui = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
hui.preview = false;
hui.editMode = false;
hui.layout = undefined;           // what hui-card assigns in a sections view
hui._onCardClick({});
const huiOpened = collect(hui.shadowRoot).join("\n");
check("expanding survives the properties Lovelace writes onto the element",
  hui.dialog.expanded && /<dialog/.test(huiOpened));
check("and the layout editor is still the card's own, not Lovelace's",
  typeof hui.layoutEditor === "object" && hui.layoutEditor !== null
  && typeof hui.layoutEditor.attach === "function");
check("the dialog carries its own chart", (opened.match(/<svg/g) || []).length >
  (collapsed.match(/<svg/g) || []).length);
// data-key also appears on series paths, so count the legend containers: one,
// the dialog's own, since the folded card carries none (R10-CARD-COLLAPSE).
check("the dialog carries its own legend and close button",
  /class="close"/.test(opened) && (opened.match(/class="legend"/g) || []).length === 1);

// The enlarged chart has room for an hourly time axis rather than every third
// hour, so it must not be a pixel-identical copy of the inline one.
const svgs = opened.split("<svg").slice(1);
const labelCount = (s) => (s.match(/text-anchor="middle"/g) || []).length;
check("the enlarged chart labels more of the time axis",
  labelCount(svgs[svgs.length - 1]) > labelCount(svgs[0]));

// --- Scenario 7: toggles must not open the popup ---------------------------
const tog = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
let stopped = false;
tog.legend.onChipClick({
  stopPropagation: () => { stopped = true; },
  currentTarget: { getAttribute: (k) => (k === "data-key" ? "price" : null) },
});
check("a legend click stops propagating to the card", stopped);
check("a legend click does not expand the card", tog.dialog.expanded === false);

// Toggling while expanded must keep the popup open, not dismiss it.
tog._onCardClick({});
tog.legend.onChipClick({
  stopPropagation: () => {},
  currentTarget: { getAttribute: (k) => (k === "data-key" ? "price" : null) },
});
check("toggling inside the popup keeps it open",
  tog.dialog.expanded && /<dialog/.test(collect(tog.shadowRoot).join("\n")));

tog.dialog.close();
check("closing removes the dialog",
  !tog.dialog.expanded && !/<dialog/.test(collect(tog.shadowRoot).join("\n")));

// --- Scenario 8: nothing to show, nothing to expand ------------------------
const emptyExp = build({});
const emptyExpDump = collect(emptyExp.shadowRoot).join("\n");
// "clickable" also occurs in the stylesheet, so check the element's attribute.
check("the empty state is not clickable",
  !/class="expand"/.test(emptyExpDump) && !/<ha-card class="clickable"/.test(emptyExpDump));


// --- Scenario 9: solar irradiance series (item 2) --------------------------
//
// The value of this check is that it exercises *discovery*. Hardcoding
// `sensor.heat_pump_optimizer_solar_irradiance` is exactly the mistake that
// caused the v2.6.1 bug where the card never found its plan sensors. So the
// series has to be found by its `plan_kind` marker on a renamed entity too.
const solarCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
const solarDump = collect(solarCard.shadowRoot).join("\n");
check("solar series has data", solarCard._series.find(s => s.key === "solar").hasData);
check("the solar axis does not share the power scale",
  solarCard._plot.axes.solar !== null && solarCard._plot.axes.solar !== solarCard._plot.axes.power);
// R9-UI-4 (concept A): solar is a relative curve in the price panel, its
// scale's top at SOLAR_PANEL_SHARE of that panel and no axis of its own.
{
  const pl = solarCard._plot;
  const price = (pl.panels || []).find((p) => p.key === "price");
  const share = vm.runInContext("SOLAR_PANEL_SHARE", ctx);
  const topY = price && pl.scaleY(pl.axes.solar.max, "solar");
  const want = price && price.bottom - (price.bottom - price.top) * share;
  check("solar is drawn in the price panel, topping out at its share of it",
    price && Math.abs(topY - want) < 1e-9 && Math.abs(pl.scaleY(pl.axes.solar.min, "solar") - price.bottom) < 1e-9,
    price ? `solar max at y ${topY}, want ${want}` : "no price panel");
  check("solar gets no W/m2 axis title of its own",
    !/>W\/m²<\/text>/.test(solarDump));
}

// Turning the series off costs the plot nothing: no width is reserved for it.
const plotRWithSolar = solarCard._plot.plotR;
solarCard.legend.onChipClick({ currentTarget: { getAttribute: k => k === "data-key" ? "solar" : null } });
check("hiding solar leaves the plot width as it was", solarCard._plot.plotR === plotRWithSolar);
// R9-UI-4: a panel with nothing left to draw gives its height to the others.
// With solar already off, turning price off empties the price panel, so the
// power panel moves up to the top of the plot.
{
  const before = (solarCard._plot.panels || []).map((p) => p.key).join(",");
  solarCard.legend.onChipClick({ currentTarget: { getAttribute: k => k === "data-key" ? "price" : null } });
  const ps = solarCard._plot.panels || [];
  check("an emptied panel is dropped and the others take its height",
    before === "price,power,temps" && ps.map((p) => p.key).join(",") === "power,temps" &&
      Math.abs(ps[0].top - solarCard._plot.plotT) < 1e-9,
    `panels ${before} -> ${ps.map((p) => `${p.key} ${p.top.toFixed(1)}..${p.bottom.toFixed(1)}`).join(", ")}`);
  solarCard.legend.onChipClick({ currentTarget: { getAttribute: k => k === "data-key" ? "price" : null } });
}

const renamedSolar = build({
  ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
  "sensor.my_sun": { state:"90", attributes:{ forecast: solarForecast, plan_kind:"solar" } },
});
delete renamedSolar._hass.states[SOLAR_ID];
renamedSolar.plan.resolvedCache = null;
check("discovers a renamed solar sensor by plan_kind",
  renamedSolar.plan.resolveEntity("solar") === "sensor.my_sun");

// A missing solar sensor must not break the rest of the card.
const noSolar = build((() => { const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true); delete st[SOLAR_ID]; return st; })());
const noSolarDump = collect(noSolar.shadowRoot).join("\n");
check("a missing solar sensor degrades cleanly",
  /<svg/.test(noSolarDump) && !/No plan data available yet/.test(noSolarDump));

// --- Scenario 10: legend legibility in the popup (item 1) ------------------
//
// The legend is plain HTML, so it cannot literally be low resolution. What it
// was, was sized in em against the card's font, which does not grow with the
// dialog. The fix is a rule that scales it, so assert the rule exists and that
// it targets the dialog specifically.
const legendCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
legendCard._onCardClick({});
const legendDump = collect(legendCard.shadowRoot).join("\n");
check("the popup scales the legend up",
  /dialog\.expanded \.legend\s*\{[^}]*font-size/.test(legendDump));
check("the popup scales the legend chips and dots",
  /dialog\.expanded \.chip\s*\{[^}]*font-size/.test(legendDump) &&
  /dialog\.expanded \.chip \.dot\s*\{[^}]*width/.test(legendDump));

// SVG text is sized in viewBox units, so the same nominal size across a much
// larger chart reads as cramped. The expanded chart must use a larger one.
const expSvgs = legendDump.split("<svg").slice(1);
const maxFont = (s) => Math.max(0, ...[...s.matchAll(/font-size="(\d+)"/g)].map(m => Number(m[1])));
check("the popup chart uses a larger in-viewBox font",
  maxFont(expSvgs[expSvgs.length - 1]) > maxFont(expSvgs[0]));

// --- Scenario 11: plan reason codes (item 16) ------------------------------
//
// Without these an unexpected slot is indistinguishable from a bug, which is
// what makes bug reports weak and the optimizer hard to trust.
const reasonCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
const withReason = reasonHtml([
  { reason: "cheap_price" }, { reason: "cheap_price" }, { reason: "dhw_window" },
]);
check("reason codes render as readable text",
  /Cheapest hours/.test(withReason) && /Charging the tank inside a hot water window/.test(withReason));
check("a repeated reason is not repeated in the tooltip",
  (withReason.match(/Cheapest hours/g) || []).length === 1);
// R9-UX-1: reasonHtml still gives an idle step no reason LABEL ("Not
// heating" for every idle hour would bury the ones that matter); the idle
// step's explanation is idleWhyHtml's, below, which says why rather than what.
check("idle steps get no reason label",
  reasonHtml([{ reason: "idle" }, {}]) === "");
check("an unknown reason code still shows something",
  /brand_new_code/.test(reasonHtml([{ reason: "brand_new_code" }])));

// --- Scenario: R9-UX-1, why an idle step is idle ("likely because") --------
//
// The hover on an idle step used to say nothing. It now says why the plan
// likely left it idle, from the published per-step fields only. They are the step's
// price rank within the horizon, the run it coasts on and the next run, the
// tank against the published hot-water minimum, and the solar surplus ahead.
// The synthetic plan below has literal answers; local ISO times (no offset)
// keep the clock text independent of the runner's time zone.
{
  const idleWhyHtml = fn("idleWhyHtml");
  const p2 = (n) => String(n).padStart(2, "0");
  const at = (m) => `2026-01-15T${p2(Math.floor(m / 60))}:${p2(m % 60)}:00`;
  // The card's own clock format (the tooltip's time line uses the same).
  const clk = (m) => new Date(at(m)).toLocaleString("en",
    { hour: "2-digit", minute: "2-digit" });
  const SP = [
    [0.5, 2.0, "cheap_price", null], [0.5, 2.0, "cheap_price", null],
    [1.0, 0, "idle", null], [3.0, 0, "idle", null], [3.0, 0, "idle", null],
    [2.0, 0, "idle", 1.2], [0.8, 1.5, "cheap_price", 0.4], [1.0, 0, "idle", null],
  ].map(([price, space_power, reason, pv_surplus], i) => ({
    t: at(15 * i), price, price_known: true, outdoor: -3, space_power,
    room: 21, upper: 21, lower: 21, reason, pv_surplus }));
  const DH = SP.map((p, i) => ({ t: p.t, price: p.price, price_known: true,
    outdoor: -3, dhw_power: i === 0 ? 3 : 0, dhw_temp: i === 4 ? 43 : 55,
    dhw_temp_lo: 40, dhw_temp_hi: 60, reason: i === 0 ? "dhw_preheat" : "idle" }));
  const ctx = { space: SP, dhw: DH, dhwMin: 45, priceUnit: "SEK/kWh" };
  const row = (field, i, value, reason) =>
    ({ field, t: Date.parse(SP[i].t), value, reason });
  const dear = idleWhyHtml([row("space_power", 3, 0, "idle")], ctx);
  check("UX-1 an idle step is explained, as an inference",
    /Likely because/.test(dear) && /Space heating off/.test(dear), dear);
  check("UX-1 the explanation names the step's own quarter hour",
    dear.includes(`${clk(45)}\u2013${clk(60)}`), dear);
  check("UX-1 a dear idle step gives its price rank within the horizon",
    dear.includes("3.00 SEK/kWh") && dear.includes("most expensive 25 %") &&
      dear.includes("cheapest 0.50"), dear);
  check("UX-1 it names the run it coasts on and the next run",
    dear.includes(`${clk(0)}\u2013${clk(30)}`) &&
      dear.includes(`next heating run is at ${clk(90)}`) &&
      dear.includes("0.80 SEK/kWh"), dear);
  check("UX-1 it names the solar surplus ahead",
    dear.includes("1.2 kW") && dear.includes(clk(75)), dear);
  const both = idleWhyHtml([row("space_power", 3, 0, "idle"),
    row("dhw_power", 3, 0, "idle")], ctx);
  check("UX-1 both channels idle share one block and one price line",
    (both.match(/class="tt-why"/g) || []).length === 1 &&
      /Space heating and hot water off/.test(both) &&
      (both.match(/most expensive/g) || []).length === 1 &&
      /next heating run/.test(both) &&
      /tank was heated/.test(both), both);
  check("UX-1 nothing is claimed the published fields cannot show",
    !/floor|fuse/i.test(dear), dear);
  const cheap = idleWhyHtml([row("space_power", 2, 0, "idle")], ctx);
  check("UX-1 a step in the cheaper half claims no price reason",
    /Likely because/.test(cheap) && !/most expensive/.test(cheap), cheap);
  check("UX-1 an active step is not explained here",
    idleWhyHtml([row("space_power", 0, 2, "cheap_price")], ctx) === "");
  // A DHW step classified off the DHW path publishes no reason at all, so
  // only its power says it is running.
  check("UX-1 a running step with no published reason is not explained",
    idleWhyHtml([row("dhw_power", 0, 3, undefined)], ctx) === "");
  check("UX-1 a step the pump's mode blocks is reasonHtml's, not this",
    idleWhyHtml([row("space_power", 3, 0, "pump_mode")], ctx) === "");
  check("UX-1 a hidden channel is not explained",
    idleWhyHtml([row("room", 3, 21, "idle")], ctx) === "");
  const tank = idleWhyHtml([row("dhw_power", 3, 0, "idle")], ctx);
  check("UX-1 a hot-water step compares the tank with the published minimum",
    /Hot water off/.test(tank) && tank.includes("55.0 °C") &&
      tank.includes("45 °C"), tank);
  check("UX-1 no tank line when the minimum is not published",
    !/minimum/.test(idleWhyHtml([row("dhw_power", 3, 0, "idle")],
      { ...ctx, dhwMin: null })));
  check("UX-1 no tank line when the tank is below the minimum",
    !/minimum/.test(idleWhyHtml([row("dhw_power", 4, 0, "idle")], ctx)));
  check("UX-1 a step with nothing to say says nothing",
    idleWhyHtml([row("space_power", 3, 0, "idle")],
      { space: [SP[3]], dhw: [], dhwMin: null, priceUnit: "SEK/kWh" }) === "");
  const fused = idleWhyHtml([row("space_power", 3, 0, "idle_fuse")], ctx);
  check("UX-5 a published sub-code says because and replaces the inferred lines",
    /Because:/.test(fused) && !/Likely because/.test(fused) &&
      /fuse limit caps heating/.test(fused) && !/most expensive/.test(fused), fused);
  check("UX-5 an idle step with no sub-code still says likely because",
    /Likely because/.test(dear) && !/Because:/.test(dear));
  check("UX-5 an idle sub-code is not also a reason label",
    reasonHtml([{ reason: "idle_fuse" }]) === "");

  // Through the real hover, on the repository fixture: the dearest idle
  // space step (16:00 in plan_view.py's plan) gets the explanation.
  const hc = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  const fc = plan.space_plan.forecast;
  const maxP = Math.max(...fc.map((p) => p.price));
  const idle = fc.find((p) => p.price === maxP && !(p.space_power > 0.05));
  const VIEW_W = fn("VIEW_W");
  const hrect = { width: 900, height: 420, left: 0, top: 0 };
  const hx = (hc._plot.scaleX(Date.parse(idle.t)) / VIEW_W) * hrect.width;
  hc._onPointerMove({ clientX: hx,
    currentTarget: { getBoundingClientRect: () => hrect } });
  const htt = hc.shadowRoot.querySelector(".tooltip").innerHTML;
  const idleExact = typeof idle.reason === "string" && idle.reason.startsWith("idle_");
  check("UX-1 hovering the fixture's dearest idle step explains it",
    idleExact
      ? /Because:/.test(htt) && !/Likely because/.test(htt)
      : /Likely because/.test(htt) && htt.includes(maxP.toFixed(2)), htt);

  // Through the real hover on an idle hot-water step, with the minimum
  // published: the run it coasts on and the next run come from the DHW
  // plan, and the tank line from the published `dhw_min_temperature`. The
  // step is the warmest idle one past the first quarter that has a run on
  // each side (15:45 in plan_view.py's plan).
  const whyClock = fn("whyClock");
  const dfc = plan.dhw_plan.forecast;
  const on = (q) => q.dhw_power > 0.05;
  let di = -1;
  dfc.forEach((q, k) => {
    if (k < dfc.length / 4 || on(q) || !dfc.slice(0, k).some(on) ||
        !dfc.slice(k + 1).some(on)) return;
    if (di < 0 || q.dhw_temp > dfc[di].dhw_temp) di = k;
  });
  let dEnd = di - 1;
  while (!on(dfc[dEnd])) dEnd--;
  let dStart = dEnd;
  while (dStart > 0 && on(dfc[dStart - 1])) dStart--;
  const dNext = dfc.findIndex((q, k) => k > di && on(q));
  const ms = (k) => Date.parse(dfc[k].t);
  const dStep = ms(di + 1) - ms(di);
  const dMin = Math.floor(dfc[di].dhw_temp) - 5;
  const dst = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  dst[DEFAULT_SPACE].attributes.dhw_min_temperature = dMin;
  const dc = build(dst);
  const dx = (dc._plot.scaleX(ms(di)) / VIEW_W) * hrect.width;
  dc._onPointerMove({ clientX: dx,
    currentTarget: { getBoundingClientRect: () => hrect } });
  const dtt = dc.shadowRoot.querySelector(".tooltip").innerHTML;
  const dExact = typeof dfc[di].reason === "string" && dfc[di].reason.startsWith("idle_");
  check("UX-1 hovering an idle hot-water step names its own coast and next run",
    dExact
      ? /Because:/.test(dtt) && !/Likely because/.test(dtt)
      : dtt.includes(`tank was heated ${whyClock(ms(dStart))}\u2013` +
          `${whyClock(ms(dEnd) + dStep)}`) &&
        dtt.includes(`next hot-water run is at ${whyClock(ms(dNext))}`), dtt);
  check("UX-1 and compares the tank with the published minimum",
    dExact || dtt.includes(`tank is at ${dfc[di].dhw_temp.toFixed(1)} \u00b0C, ` +
      `above the ${dMin} \u00b0C`), dtt);
}

// --- Scenario 12: estimated prices are marked (item 7) ---------------------
//
// A plan that looks identical whether or not it rests on published prices
// cannot be audited, so the guessed stretch has to be visible.
const halfKnown = (() => {
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const fc = plan.space_plan.forecast.map((p, i) => ({ ...p, price_known: i < 40 }));
  st[DEFAULT_SPACE].attributes.forecast = fc;
  return st;
})();
const markedCard = build(halfKnown);
const markedDump = collect(markedCard.shadowRoot).join("\n");
check("the estimated stretch of the horizon is shaded",
  /class="estimated"/.test(markedDump) && /estimated prices/.test(markedDump));
check("the tooltip says a price is estimated",
  /estimated, not published/.test(reasonHtml([{ priceKnown: false }])));
check("a fully published horizon is not shaded",
  !/class="estimated"/.test(collect(build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)).shadowRoot).join("\n")));
{
  const esc = panelEscapes(markedCard);
  check("every series, band, wash and grid rule stays inside its own panel (estimated prices, R9-UI-4)",
    esc.panels === 3 && esc.measured > 0 && esc.out.length === 0,
    `${esc.measured} mark(s) measured in ${esc.panels} panel(s); ${esc.out.slice(0, 4).join("; ")}`);
}

// --- Scenario 13: what-if simulator ---------------------------------------
// The panel is on by default: editing a draft costs nothing, and only the
// Simulate and Save buttons reach Home Assistant. It can still be turned off.
const onCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
onCard._onCardClick({});
check("the schedule editor is available without extra configuration",
  /class="whatif"/.test(collect(onCard.shadowRoot).join("\n")));
check("and it is reachable in the expanded view specifically",
  /class="whatif"/.test(collect(onCard.shadowRoot).join("\n")) && onCard.dialog.expanded === true);

const offCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: false });
offCard._onCardClick({});
check("what_if: false still hides the panel",
  !/class="whatif"/.test(collect(offCard.shadowRoot).join("\n")));

let called = null;
const simResult = {
  // The plan's own spend is in every answer and is never the money shown
  // (#2257): the line reads the steady figure, here a schedule estimate's two
  // pricings, which round apart.
  monthly_cost_delta: -97.0,
  monthly_steady_cost_delta: -42.5,
  monthly_steady_cost_delta_shifted: -30.2,
  min_room_temperature: 19.4,
  baseline_min_room_temperature: 20.1,
  min_dhw_temperature: 46.0,
  baseline_min_dhw_temperature: 45.8,
  compressor_starts: 4,
  rate_limited: false,
};
const mkHass = (states, respond) => ({
  states,
  callService: async (domain, service, data) => {
    called = { domain, service, data };
    return respond ? respond() : { response: { results: { abc: simResult } } };
  },
});

// The plan sensors advertise the schedule the plan was made against, which is
// what the editor pre-fills from.
const slotStates = (() => {
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.day_start_hour = 7;
  st[DEFAULT_SPACE].attributes.day_end_hour = 22;
  st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
  return st;
})();

const whatIf = build(slotStates, { what_if: true });
whatIf._hass = mkHass(whatIf._hass.states);
whatIf._onCardClick({});
const whatIfDump = collect(whatIf.shadowRoot).join("\n");
check("the what-if panel appears when enabled",
  /class="whatif"/.test(whatIfDump) && /class="wi-temp"/.test(whatIfDump));
check("the panel offers heating hour editors",
  /class="wi-day-start"/.test(whatIfDump) && /class="wi-day-end"/.test(whatIfDump));
check("the panel offers hot water window editors",
  /class="wi-win-start"/.test(whatIfDump) && /class="wi-add"/.test(whatIfDump));
check("it distinguishes simulating from saving",
  /Simulating changes\s+nothing/.test(whatIfDump) &&
  /saving replaces your configured schedule/.test(whatIfDump));

// Item 22. The comfort slider used to sit alone in the scheduling section with
// no context, which is what made it read as a stray control. It now shares a
// "Temperatures" section with the hot water minimum.
check("the temperature sliders have a section of their own",
  /Temperatures/.test(whatIfDump) && /class="wi-dhw-min"/.test(whatIfDump));
check("each slider has its own readout",
  /wi-comfort-value/.test(whatIfDump) && /wi-dhw-value/.test(whatIfDump));

// The two sliders deliberately share one debounce timer: independent timers
// racing on one service call is how the delta ends up pricing the *previous*
// drag rather than the current one.
{
  const comfortBefore = whatIf.whatIf.draft().comfort;
  const timerBefore = whatIf.whatIf.timer;
  whatIf.whatIf.onInput({
    stopPropagation(){},
    target:{ value:"42", classList:{ contains:(c)=>c === "wi-dhw-min" } },
  });
  check("the hot water slider writes its own draft field, not the comfort one",
    whatIf.whatIf.draft().dhwMin === 42 &&
    whatIf.whatIf.draft().comfort === comfortBefore);
  check("moving either slider uses the one shared debounce",
    whatIf.whatIf.timer !== timerBefore && whatIf.whatIf.timer !== null);
  check("the hot water readout follows its own slider",
    /42/.test(whatIf.shadowRoot.querySelector(".wi-dhw-value").textContent) &&
    !/42/.test(whatIf.shadowRoot.querySelector(".wi-comfort-value").textContent));
  // Leave no armed timer behind: it would fire mid-await further down and
  // overwrite `called` with a simulate the next assertion never asked for.
  clearTimeout(whatIf.whatIf.timer);
  whatIf.whatIf.timer = null;
  whatIf.whatIf.draft().dhwMin = 45;
}

// The ceiling is published by the integration rather than recomputed here, so
// the card and the backend validator cannot drift apart. A stored minimum that
// the setpoint no longer allows is lowered *and* said out loud -- silently
// reducing someone's hot water is exactly the kind of quiet correction that
// gets reported as a bug months later.
{
  const clampStates = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.dhw_setpoint = 52;
    st[DEFAULT_SPACE].attributes.dhw_min_temperature_max = 47;
    st[DEFAULT_SPACE].attributes.dhw_min_temperature = 50;
    return st;
  })();
  const clamped = build(clampStates, { what_if: true });
  clamped._hass = mkHass(clamped._hass.states);
  clamped._onCardClick({});
  const dump = collect(clamped.shadowRoot).join("\n");
  check("a stored minimum above the ceiling is clamped to it",
    clamped.whatIf.draft().dhwMin === 47,
    `got ${clamped.whatIf.draft().dhwMin}`);
  check("and the clamp is visible rather than silent",
    /wi-warn/.test(dump) && /50/.test(dump));
  check("the slider's maximum comes from the published ceiling",
    /class="wi-dhw-min"[^>]*max="47"/.test(dump) ||
    /max="47"[^>]*class="wi-dhw-min"/.test(dump));
  check("the deadband is described from the setpoint actually in force",
    /52/.test(dump) && /5\s*&nbsp;°C band/.test(dump));
}

// Before the first plan arrives there is no setpoint to clamp against. The
// attribute is published as null in that case, and `Number(null)` is 0 -- a
// finite value that would sail through a naive isFinite guard and cap the
// slider at nothing.
{
  const blankStates = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.dhw_min_temperature_max = null;
    st[DEFAULT_SPACE].attributes.comfort_temp_day = null;
    return st;
  })();
  const blank = build(blankStates, { what_if: true });
  blank._hass = mkHass(blank._hass.states);
  check("a null ceiling falls back instead of collapsing to zero",
    blank.whatIf.dhwMinCeiling() === 45, `got ${blank.whatIf.dhwMinCeiling()}`);
  check("a null comfort target falls back instead of reading as 0 °C",
    blank.whatIf.draft().comfort === 21,
    `got ${blank.whatIf.draft().comfort}`);
}

// The comfort target must come from our own plan, not from whatever climate
// entity happens to be enumerated first. A frost-protection valve, an air
// conditioner or a towel rail would otherwise pin the slider to its setpoint,
// which is where the mystery "5" came from.
const strayStates = (() => {
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.comfort_temp_day = 19.5;
  st["climate.frost_protection_valve"] = {
    state: "heat",
    attributes: { temperature: 5 },
  };
  return st;
})();
const strayCard = build(strayStates, { what_if: true });
strayCard._hass = mkHass(strayCard._hass.states);
check("the comfort target comes from the plan, not a stray thermostat",
  strayCard.whatIf.draft().comfort === 19.5,
  `got ${strayCard.whatIf.draft().comfort}`);

// Pre-filling from the live plan matters: an editor that starts from defaults
// would silently propose changes the user never asked for.
check("the heating hours are pre-filled from the plan",
  /value="07:00"/.test(whatIfDump) && /value="22:00"/.test(whatIfDump));
check("the hot water windows are pre-filled from the plan",
  whatIf.whatIf.draft().dhwWindows.length === 2 &&
  whatIf.whatIf.draft().dhwWindows[0].start === "06:00" &&
  whatIf.whatIf.draft().dhwWindows[1].end === "22:00");

// Temperature: debounced, then reported.
whatIf.whatIf.onInput({ stopPropagation(){}, target:{ value:"19.5" } });
check("dragging does not call the service immediately", called === null);
check("the label follows the slider straight away",
  /19\.5/.test(whatIf.shadowRoot.querySelector(".wi-value").textContent));

await whatIf.whatIf.run();
check("the simulator calls the right service",
  called && called.domain === "heatpump_optimizer" && called.service === "simulate_plan");
check("the simulator sends the dragged temperature",
  called && called.data.target_temp === 19.5);
check("the simulator sends the heating hours",
  called && called.data.day_start_hour === 7 && called.data.day_end_hour === 22);
check("the simulator sends the hot water windows",
  called && called.data.dhw_windows === "06:00-08:30, 17:00-22:00");

const resultText = whatIf.shadowRoot.querySelector(".wi-result").textContent;
check("a cheaper answer is reported as a monthly saving",
  /30–43 less per month/.test(resultText));
check("#2257: a schedule estimate's money is the range between its two pricings and says what it is: " +
  "at the day's average weather and price, without the optimizer's load shifting",
  /30–43 less per month/.test(resultText) && !/97/.test(resultText)
  && /an estimate at the day's average weather and price that leaves out the optimizer's load shifting\./.test(resultText)
  && !/in steady state/.test(resultText));
{
  // The summary's own markup is matched as it is built: stripping tags out of
  // it is the shape of an HTML sanitiser (the note at `tableOf` below).
  const money = (answer) => whatIf.whatIf.summary({ ...simResult, ...answer });
  const opens = (amount, rest) => new RegExp(`^<div><b class="[a-z-]+">${amount}</b> ${rest}`);
  check("#2257: two pricings that round to one amount, or no second pricing, show one number, still as the estimate",
    opens("43 less per month", "than the current plan, an estimate").test(money({ monthly_steady_cost_delta_shifted: -42.9 }))
    && opens("43 less per month", "than the current plan, an estimate").test(money({ monthly_steady_cost_delta_shifted: null })));
  check("#2257: a dearer schedule estimate orders its range small to large",
    opens("12–19 more per month", "than the current plan, an estimate").test(
      money({ monthly_steady_cost_delta: 18.6, monthly_steady_cost_delta_shifted: 12.1 })));
  const pair = { ...simResult, monthly_steady_cost_delta: 13.0 };
  delete pair.monthly_steady_cost_delta_shifted;
  check("#2257: an answer priced by the two held plans has no second pricing and reads as steady state, one number",
    opens("13 more per month", "than the current plan, in steady state\\.").test(whatIf.whatIf.summary(pair)));
  const none = { ...simResult };
  delete none.monthly_steady_cost_delta;
  delete none.monthly_steady_cost_delta_shifted;
  check("#2257: an answer without the steady figure shows no money at all, never the plan's own spend",
    !/per month|97|same cost/.test(whatIf.whatIf.summary(none)));
}
// Reporting only the saving would invite the obvious mistake: a plan is always
// cheaper if it is allowed to be colder.
check("the comfort consequence is reported alongside the money",
  /Coldest the house gets: 19\.4/.test(resultText) && /-0\.7/.test(resultText));
check("the hot water consequence is reported too",
  /Lowest tank temperature: 46\.0/.test(resultText));

// --- Scenario 14: editing the slots ---------------------------------------
const editor = build(slotStates, { what_if: true });
editor._hass = mkHass(editor._hass.states);
editor._onCardClick({});

// Editing a time field updates the draft without triggering a solve: a
// half-typed time should not cost a multi-second optimization.
const root = editor.shadowRoot;
root.querySelector(".wi-day-start").value = "05:00";
called = null;
editor.whatIf.onSlotEdit({ stopPropagation(){} });
check("editing an hour does not simulate on its own", called === null);
check("editing an hour updates the draft", editor.whatIf.draft().dayStart === 5);

editor.whatIf.onAddWindow({ stopPropagation(){} });
check("a window can be added", editor.whatIf.draft().dhwWindows.length === 3);
check("the added window is rendered",
  (collect(editor.shadowRoot).join("\n").match(/class="wi-window"/g) || []).length === 3);

editor.whatIf.onRemoveWindow({
  stopPropagation(){},
  currentTarget: { getAttribute: (k) => (k === "data-index" ? "0" : null) },
});
const remaining = editor.whatIf.draft().dhwWindows;
check("a window can be removed", remaining.length === 2);
check("the right window was removed", remaining[0].start === "17:00");

await editor.whatIf.onApplySlots({ stopPropagation(){} });
check("applying sends the edited hours",
  called && called.data.day_start_hour === 5);
check("applying sends the edited windows",
  called && called.data.dhw_windows === "17:00-22:00, 06:00-08:00",
  );

// Removing every window is a legitimate thing to price ("what if I stopped
// guaranteeing hot water at fixed times?"), so it must be sent as an explicit
// empty schedule rather than omitted. Driven through the UI, because the
// editors are the source of truth on apply.
while (editor.whatIf.draft().dhwWindows.length) {
  editor.whatIf.onRemoveWindow({
    stopPropagation(){},
    currentTarget: { getAttribute: (k) => (k === "data-index" ? "0" : null) },
  });
}
check("all windows can be removed",
  !/class="wi-window"/.test(collect(editor.shadowRoot).join("\n")));
called = null;
await editor.whatIf.onApplySlots({ stopPropagation(){} });
check("an empty schedule is sent explicitly, not omitted",
  called && called.data.dhw_windows === "" && "dhw_windows" in called.data);

// A malformed time must be caught before a solve is spent on it.
editor.whatIf.draft().dhwWindows = [{ start: "notatime", end: "08:00" }];
called = null;
await editor.whatIf.run();
check("an invalid window is rejected without calling the service",
  called === null &&
  /not a valid time/.test(editor.shadowRoot.querySelector(".wi-result").textContent));

// Reset must restore the plan's own schedule, not a hardcoded default.
editor.whatIf.onReset({ stopPropagation(){} });
check("reset restores the live schedule",
  editor.whatIf.draft().dayStart === 7 &&
  editor.whatIf.draft().dhwWindows.length === 2);

// Controls must not reach the card's expand handler underneath.
// Without this, a click anywhere in the panel reaches the card handler and
// collapses the dialog the panel lives in.
for (const [name, handler] of [
  ["add", editor.whatIf.onAddWindow],
  ["reset", editor.whatIf.onReset],
  ["apply", editor.whatIf.onApplySlots],
  ["edit", editor.whatIf.onSlotEdit],
]) {
  let stopCount = 0;
  handler.call(editor, { stopPropagation: () => { stopCount++; } });
  check(`the ${name} control stops propagating to the card`, stopCount > 0);
}

// A refused simulation: the service raises a translated error for every
// answer carrying one, so an answer that still carries one is shown as the
// card's own localized no-answer line, never the server's English (#3798).
// Rows: each error answer async_simulate gives, in each language the card
// ships, read from STRINGS' own keys, never a list kept here. Null control:
// an accepted answer renders exactly its summary.
const wiLangs = Object.keys(vm.runInContext("STRINGS", ctx));
check("the refused-simulation rows run in every STRINGS language", wiLangs.length >= 6, wiLangs.join(","));
for (const lang of wiLangs) {
  vm.runInContext(`setLanguage(${JSON.stringify(lang)})`, ctx);
  try {
    const noAnswer = vm.runInContext('L("errors.no_answer")', ctx);
    for (const error of ["invalid_windows: bad", "no_plan", "no_prices", "invalid_wood_slots",
                         "wood_fuel_not_ready", "solver blew up", ""]) {
      editor._hass = mkHass(editor._hass.states, () => ({
        response: { results: { abc: { error, rate_limited: false } } },
      }));
      await editor.whatIf.run();
      const box = editor.shadowRoot.querySelector(".wi-result");
      check(`a refused simulation (${JSON.stringify(error)}) reads the ${lang} no-answer line, not the server's text`,
        box.textContent === noAnswer && box.className === "wi-result dearer",
        box.textContent);
    }
    const accepted = { cost_delta: -1.5, baseline_cost: 10, simulated_cost: 8.5, rate_limited: false };
    editor._hass = mkHass(editor._hass.states, () => ({ response: { results: { abc: accepted } } }));
    await editor.whatIf.run();
    const box = editor.shadowRoot.querySelector(".wi-result");
    check(`null control: an accepted simulation renders its summary in ${lang}`,
      box.className === "wi-result" && box.innerHTML === editor.whatIf.summary(accepted));
  } finally { vm.runInContext('setLanguage("en")', ctx); }
}

editor._hass = { states: editor._hass.states, callService: async () => { throw new Error("boom"); } };
await editor.whatIf.run();
check("a failed simulation is reported, not swallowed",
  /Could not simulate: boom/.test(editor.shadowRoot.querySelector(".wi-result").textContent));

// ---------------------------------------------------------------------------
// Saving the edited schedule
// ---------------------------------------------------------------------------
// Simulating is reversible; saving rewrites the schedule the house runs on, so
// it takes two deliberate presses and must not fire on the first one.
const saver = build(slotStates, { what_if: true });
saver.dialog.open();
saver._hass = mkHass(saver._hass.states, () => ({}));
called = null;

const saveRoot = saver.shadowRoot;
check("the expanded card offers a save button",
  !!saveRoot.querySelector(".wi-save"));
{
  const mk = (user) => {
    const k = build(slotStates, { what_if: true });
    k.dialog.open();
    k._hass = { ...mkHass(k._hass.states, () => ({})), user };
    k._render();
    return k;
  };
  const adm = mk({ is_admin: true });
  check("admin gate: admin what-if panel offers Save", !!adm.shadowRoot.querySelector(".wi-save"));
  const non = mk({ is_admin: false });
  check("admin gate: non-admin what-if panel omits Save but keeps Apply",
    !non.shadowRoot.querySelector(".wi-save") && !!non.shadowRoot.querySelector(".wi-apply"));
  called = null;
  await non.whatIf.onSaveSchedule({ stopPropagation() {} });
  await non.whatIf.onSaveSchedule({ stopPropagation() {} });
  check("admin gate: non-admin double press never calls apply_schedule", called === null, JSON.stringify(called));
  called = null;
}

await saver.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("the first press does not call the service", called === null);
check("the first press asks for confirmation",
  /Confirm/i.test(saveRoot.querySelector(".wi-save").textContent));
check("the first press says what saving will do",
  /replaces your configured/i.test(saveRoot.querySelector(".wi-result").textContent));

await saver.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("the second press calls apply_schedule",
  called && called.domain === "heatpump_optimizer" && called.service === "apply_schedule");
check("it sends the whole schedule, not a fragment",
  called && ["day_start_hour", "day_end_hour", "dhw_windows", "comfort_temp_day",
             "target_temperature", "dhw_min_temperature"]
    .every((k) => called.data[k] !== undefined)
    && called.data.target_temperature === called.data.comfort_temp_day);
check("the button returns to its resting label",
  !/Confirm/i.test(saveRoot.querySelector(".wi-save").textContent));

// An edit between the two presses invalidates the confirmation: the user would
// otherwise confirm one schedule and save a different one.
const armed = build(slotStates, { what_if: true });
armed.dialog.open();
armed._hass = mkHass(armed._hass.states, () => ({}));
called = null;
await armed.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("the confirmation is armed", armed.whatIf.pendingSave === true);
armed.shadowRoot.querySelector(".wi-day-start").value = "04:00";
armed.whatIf.onSlotEdit({ stopPropagation: () => {} });
check("editing a slot disarms the confirmation", armed.whatIf.pendingSave === false);
await armed.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("so the next press only re-arms, it does not save", called === null);

// Pressing save twice with no edit in between must still save: `_onSaveSchedule`
// runs `_onSlotEdit` itself, and an unchanged draft is not an edit.
called = null;
await armed.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("an unchanged draft still confirms on the second press",
  called && called.service === "apply_schedule");

// Nonsense must be caught here rather than written to the configuration, where
// it would fail on every subsequent load.
const bad = build(slotStates, { what_if: true });
bad.dialog.open();
bad._hass = mkHass(bad._hass.states, () => ({}));
called = null;
bad.shadowRoot.querySelector(".wi-day-start").value = "07:00";
bad.shadowRoot.querySelector(".wi-day-end").value = "07:00";
await bad.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("an empty comfort period is refused before it is saved",
  called === null && /no comfort period/i.test(bad.shadowRoot.querySelector(".wi-result").textContent));

const boom = build(slotStates, { what_if: true });
boom.dialog.open();
boom._hass = { states: boom._hass.states, callService: async () => { throw new Error("nope"); } };
await boom.whatIf.onSaveSchedule({ stopPropagation: () => {} });
await boom.whatIf.onSaveSchedule({ stopPropagation: () => {} });
check("a failed save is reported, not swallowed",
  /Could not save: nope/.test(boom.shadowRoot.querySelector(".wi-result").textContent));
check("and the button is usable again afterwards",
  boom.shadowRoot.querySelector(".wi-save").disabled === false);

// ---------------------------------------------------------------------------
// Chart text sizing
// ---------------------------------------------------------------------------
// Chart text is sized in viewBox units, and the whole chart geometry -- margins,
// tick spacing, legend rows -- is authored in those same units against a font of
// roughly that size. Sizing the font independently of the geometry is what made
// labels overlap, so the sizes are pinned here as part of the layout.
const svgFont = (expanded) => {
  const c = build(slotStates, {});
  if (expanded) c.dialog.open();
  const dump = collect(c.shadowRoot).join("\n");
  const wrap = expanded
    ? dump.slice(dump.indexOf('chartwrap big'))
    : dump.slice(0, dump.indexOf('chartwrap big') === -1 ? dump.length : dump.indexOf('chartwrap big'));
  const m = wrap.match(/font-size="([\d.]+)"/);
  return m ? Number(m[1]) : null;
};

// The real constraint is that labels must not run into each other. Label
// density used to be a fixed choice -- every hour when expanded -- which is
// comfortable over 12 hours and unreadable over 48, where labels sit 15 units
// apart and are 40 units wide. Measure the rendered labels instead of trusting
// the setting.
//
// #558 C2: the rendered box depends on the label's `text-anchor`, and the
// chart sets `start` / `end` for the labels it clamps to the plot edge. A
// reader that keys on `text-anchor="middle"` is blind to exactly the labels
// that can collide -- clamping moves a label toward its neighbour and spends
// the gap the density calculation reserved. This check reported zero overlaps
// while the clamped label ran into its neighbour by between 3.2u and 10.6u in
// five of the six horizon/view combinations below: it never looked at the
// clamped label at all.
const timeLabels = (svg) => {
  const out = [];
  const re =
    /<text x="([-\d.]+)" y="([-\d.]+)" font-size="([\d.]+)" text-anchor="(\w+)"[^>]*>(\d{1,2}[:.]\d{2}[^<]*)<\/text>/g;
  let m;
  while ((m = re.exec(svg))) {
    const [, x, , size, anchor, text] = m;
    const w = text.length * Number(size) * 0.55;
    const cx = Number(x);
    // `middle` centres the box on x; `start` puts its left edge there, `end`
    // its right edge.
    const left = anchor === "end" ? cx - w : anchor === "start" ? cx : cx - w / 2;
    out.push({ text, anchor, x: cx, size: Number(size), w, left, right: left + w });
  }
  return out.sort((a, b) => a.left - b.left);
};

const collisions = (labels) => {
  const bad = [];
  for (let i = 1; i < labels.length; i++) {
    const prev = labels[i - 1];
    const cur = labels[i];
    const gap = cur.left - prev.right;
    if (gap < 0)
      bad.push(
        `${prev.text}[${prev.anchor}]/${cur.text}[${cur.anchor}] overlap by ${(-gap).toFixed(1)}u`
      );
  }
  return bad;
};

// Every horizon, not only the default: the clamp fires wherever the first
// labelled tick lands within half a label of the plot edge, and which tick
// that is depends on the interval the width picked.
for (const hours of [12, 24, 48]) {
  for (const expanded of [false, true]) {
    const c = build(slotStates, { hours });
    if (expanded) c.dialog.open();
    const dump = collect(c.shadowRoot).join("\n");
    // The shadow root holds the inline chart and, once opened, the expanded one
    // too. Compare labels within a single chart, or every label pairs with its
    // twin in the other chart at the same coordinate.
    const cut = dump.indexOf("chartwrap big");
    const scoped = expanded ? dump.slice(cut) : dump.slice(0, cut === -1 ? dump.length : cut);
    const labels = timeLabels(scoped);
    const where = `${expanded ? "expanded" : "inline"} ${hours} h`;
    check(`the ${where} chart labels its time axis`, labels.length > 1,
      `found ${labels.length} time labels`);
    // This check's own anti-vacuity control. With no clamped label present it
    // would be measuring the case that never failed.
    check(`the ${where} chart really does clamp a label to the plot edge`,
      labels.some((l) => l.anchor !== "middle"),
      `anchors present: ${[...new Set(labels.map((l) => l.anchor))].join(", ")}`);
    const bad = collisions(labels);
    check(`the ${where} time axis labels do not overlap`, bad.length === 0,
      bad.join("; "));
    // Making room by dropping the clamped label passes the check above while
    // losing the window boundary, which is the only reason the clamp exists.
    // Derived rather than hardcoded: the ticks that were MEANT to carry a
    // label are readable off the chart. So the one at each end of the span
    // must still have a label sitting over it. That is also the invariant
    // that a label names the tick it stands on, since a clamped label is
    // moved but never past its own tick.
    //
    // The derivation moved when #558 C1 landed on top of this check. It used
    // to read heaviness -- `stroke-width="1" opacity="0.7"` against an
    // unlabelled tick's 0.5/0.35 -- because both kinds of tick were drawn.
    // C1 draws a vertical gridline ONLY inside `if (labelled)`, at one weight
    // over `--secondary-text-color`, having measured `--divider-color` at
    // 1.315:1 and unreadable. So `.grid.grid-v` IS the labelled set now, and
    // matching on it is the same derivation against the markup that exists,
    // not a relaxation. The old regex matched zero lines against C1's markup,
    // which failed this check rather than passing it vacuously -- the
    // `length > 1` arm below is what made the collision visible.
    const labelledGrid = [...scoped.matchAll(
      /<line class="grid grid-v" x1="([-\d.]+)"[^>]*\/>/g)]
      .map((m) => Number(m[1])).sort((a, b) => a - b);
    const covered = (g) => labels.some((l) => l.left - 0.01 <= g && g <= l.right + 0.01);
    check(`the ${where} time axis keeps a label over the tick at each end`,
      labelledGrid.length > 1 &&
        covered(labelledGrid[0]) && covered(labelledGrid[labelledGrid.length - 1]),
      `${labelledGrid.length} labelled gridlines, ends at ` +
      `${labelledGrid[0]} (${covered(labelledGrid[0]) ? "labelled" : "BARE"}) and ` +
      `${labelledGrid[labelledGrid.length - 1]} ` +
      `(${covered(labelledGrid[labelledGrid.length - 1]) ? "labelled" : "BARE"})`);
    // R10-CARD-COLLAPSE polish: a clamped label's neighbour keeps at least
    // half the gap the centred labels get at this step, so the end of the
    // axis does not read as one run of text ("06:00 AM08:00 AM").
    const gaps = labels.slice(1).map((l, i) => ({ gap: l.left - labels[i].right,
      clamped: l.anchor !== "middle" || labels[i].anchor !== "middle" }));
    const centred = gaps.filter((g) => !g.clamped).map((g) => g.gap).sort((x, y) => x - y);
    const typical = centred.length ? centred[Math.floor(centred.length / 2)] : 0;
    const tight = gaps.filter((g) => g.clamped && g.gap < typical / 2 - 0.01);
    check(`the ${where} time axis spaces a clamped label at least half its usual gap`,
      centred.length > 0 && tight.length === 0,
      `typical ${typical.toFixed(1)}u, beside a clamp: ${gaps.filter((g) => g.clamped).map((g) => g.gap.toFixed(1)).join(", ")}`);
  }
}

// The value-axis titles have the same problem as the time labels, in the one
// place the chart puts two axes on one side. The gap between the price axis and
// the solar axis is a fixed 46 viewBox units and does not grow with the font. So
// at the expanded size "SEK/kWh" is wider than the space it has and used to run
// straight through "W/m2".
const axisTitles = (svg) => {
  const out = [];
  const re =
    /<text x="([-\d.]+)" y="([-\d.]+)" font-size="([\d.]+)" text-anchor="(\w+)"[^>]*>([^<]*)<\/text>/g;
  let m;
  while ((m = re.exec(svg))) {
    const [, x, y, size, anchor, text] = m;
    if (!/^(kW|°C|SEK\/kWh|W\/m²)$/.test(text)) continue;
    const w = text.length * Number(size) * 0.55;
    const left = anchor === "end" ? Number(x) - w : Number(x);
    out.push({ text, anchor, x: Number(x), y: Number(y), left, right: left + w });
  }
  return out.sort((a, b) => a.left - b.left);
};

// `_hidden` is persisted in localStorage, which the stub shares across every
// build in this file. Force the series on: with solar hidden there is no second
// right-hand axis and this stops testing the case it exists for.
const withAllSeries = (config) => {
  const c = build(slotStates, config || {});
  c.legend.hidden = {};
  c._sig = null;
  return c;
};

for (const expanded of [false, true]) {
  const c = withAllSeries();
  if (expanded) c.dialog.open();
  else c._render();
  const dump = collect(c.shadowRoot).join("\n");
  const cut = dump.indexOf("chartwrap big");
  const scoped = expanded ? dump.slice(cut) : dump.slice(0, cut === -1 ? dump.length : cut);
  const titles = axisTitles(scoped);
  const where = expanded ? "expanded" : "inline";
  check(`the ${where} chart titles its value axes`, titles.length >= 3,
    `found ${titles.map((t) => t.text).join(", ")}`);
  // R9-UI-4: one unit per panel, each in the strip above its own frame.
  const panels = (c._plot && c._plot.panels) || [];
  const above = ["price", "power", "temps"].map((k) => {
    const unit = { price: "SEK/kWh", power: "kW", temps: "°C" }[k];
    const t = titles.find((x) => x.text === unit);
    const p = panels.find((x) => x.key === k);
    return { k, ok: !!(t && p && t.y < p.top && (p.key === "price" || t.y > panels[panels.indexOf(p) - 1].bottom)) };
  });
  check(`the ${where} chart writes each panel's unit above its own frame`,
    panels.length === 3 && above.every((x) => x.ok),
    `${panels.length} panels; ${above.filter((x) => !x.ok).map((x) => x.k).join(", ")} misplaced`);
  const bad = [];
  for (let i = 1; i < titles.length; i++) {
    if (Math.abs(titles[i].y - titles[i - 1].y) > 1) continue;
    const gap = titles[i].left - titles[i - 1].right;
    if (gap < 0)
      bad.push(`${titles[i - 1].text}/${titles[i].text} overlap by ${(-gap).toFixed(1)}u`);
  }
  check(`the ${where} value axis titles do not overlap`, bad.length === 0, bad.join("; "));
}

// Density must follow the space available, not a hardcoded interval, so the
// same code stays readable at any horizon.
check("label density is derived, not hardcoded",
  !/expanded \? 1 : 3/.test(cardSrc),
  "the time axis still picks a fixed label interval");

const inlineFont = svgFont(false);
check("chart text is sized in the units its layout was authored in",
  inlineFont !== null && inlineFont <= 12,
  `got ${inlineFont} units; the 92-unit left margin and 34-unit bottom margin ` +
  `are sized for about 10, so a larger font collides with its neighbours`);

// The chart is stretched from a fixed viewBox, so a given size in those units
// already renders larger in a wider container. That is the scaling; it does not
// need help from a larger unit count.
check("the chart scales by being stretched, not by inflating its font",
  /preserveAspectRatio="none"/.test(collect(build(slotStates, {}).shadowRoot).join("\n")));

// The chrome around the chart is plain HTML and cannot scale by itself, so the
// dialog font is set from the measured width. Clamped at both ends.
const fontCard = build(slotStates, {});
fontCard.dialog.open();
const dlgOf = (w) => {
  const d = fontCard.shadowRoot.querySelector("dialog");
  d.typeScaleSet = undefined;
  d.style = { setProperty(k, v) { if (k === "--hpo-type-scale") d.typeScaleSet = v; } };
  d.getBoundingClientRect = () => ({ width: w });
  if (!d.style) d.style = {};
  fontCard.dialog.fontPx = 0;
  fontCard.dialog.scaleFont();
  return fontCard.dialog.fontPx;
};
check("a wide dialog gets larger chrome than a narrow one",
  dlgOf(1800) > dlgOf(700));
check("a phone-width dialog stays legible", dlgOf(320) >= 12 - 1e-9);
check("a very wide dialog does not turn the legend into a headline",
  dlgOf(4000) <= 21 + 1e-9);
// R10-CARD-VOICE (the harmony study's H1, probe/card-harmony-design). An
// ENLARGED view never sets its chrome under the tile's own 14 px base, which
// it did at every dialog narrower than 1333 px. And its ceiling is one the
// dialog's 1700 px width cap can actually reach (C3), where 21 never was.
check("the dialog's chrome never renders under the tile's 14 px base",
  dlgOf(320) === 14 && dlgOf(737) === 14 && dlgOf(1229) === 14,
  `320 -> ${dlgOf(320)}, 737 -> ${dlgOf(737)}, 1229 -> ${dlgOf(1229)} px`);
check("and its ceiling is reachable inside the dialog's 1700 px cap",
  dlgOf(4000) === vm.runInContext("DIALOG_FONT_PX_MAX", ctx) &&
  dlgOf(1700) >= vm.runInContext("DIALOG_FONT_PX_MAX", ctx) - 0.2 &&
  /width: min\(96vw, calc\([^)]*\), 1700px\)/.test(cardSrc),
  `cap ${vm.runInContext("DIALOG_FONT_PX_MAX", ctx)}, 1700 px -> ${dlgOf(1700)} px`);
// The chrome's text tokens are `calc(<token> * var(--hpo-type-scale, 1))`, so
// without the write the dialog's legend and controls keep their 14 px base
// at every width while its font grows: the scale is the font over that base.
{
  const typeScaleOf = (w) => {
    const px = dlgOf(w);
    return { px, set: fontCard.shadowRoot.querySelector("dialog").typeScaleSet };
  };
  const narrow = typeScaleOf(320), wide = typeScaleOf(4000);
  const base = vm.runInContext("DIALOG_FONT_PX_MIN", ctx);
  check("the dialog scales its chrome's type tokens with its font: 1 at the 14 px base, font / base at the cap",
    narrow.set === "1.0000" && wide.set !== undefined && Number(wide.set) > 1 &&
      Math.abs(Number(wide.set) * base - wide.px) < 1e-3 &&
      /calc\(\$\{CARD_SCALE_TOKENS\[name\]\} \* var\(--hpo-type-scale, 1\)\)/.test(cardSrc),
    `320 px -> ${narrow.set}, 4000 px (${wide.px} px) -> ${wide.set}`);
}

// R10-HOTFIX-CARD-HEALTH-TEXT: no class or id the card writes may be a name
// an ad blocker's generic element-hiding rules target. EasyList's
// `##.adv-text` and `##.adv-label` (AdGuard Base carries both) hid every
// Health and Advisor label on the owner's v7.1.11 install (rca
// r10-card-health-text, third pass). The lists change daily, so the barrier
// is a deny set of ad-list-prone stems, not a copy of any list: a name that
// is one of them, or starts with one followed by `-` or `_`. The names read
// are every class and id attribute value, every className assignment and
// classList argument, and every `.name` / `#name` token anywhere in the
// card's source (cardNames in tests/card_rig.mjs, the one reader). The
// browser lane's blockerHide is the rendered proof of the same property.
{
  // The deny pattern over a generated spelling corpus. Every stem in three
  // cases, bare and with each separator and suffix, must be refused. The
  // near misses (a stem glued to a letter, or a word that merely contains
  // one) must not.
  const stems = ["ad", "ads", "adv", "advert", "banner", "sponsor", "promo"];
  const cases = (s) => [s, s.toUpperCase(), s[0].toUpperCase() + s.slice(1)];
  const deny = [], allow = [];
  for (const stem of stems) {
    for (const s of cases(stem)) {
      deny.push(s);
      for (const sep of ["-", "_"]) for (const suf of ["", "text", "label", "x-y", "1"]) deny.push(`${s}${sep}${suf}`);
      for (const glue of ["x", "ice", "ent", "1"]) allow.push(`${s}${glue}`, `${s}${glue}-text`);
      allow.push(`x-${s}`, `x${s}`, `fact-${s}`);
    }
  }
  allow.push("address", "add", "adjust", "header", "badge", "advice-text", "promote", "fact-text", "fact-label", "health-row");
  const missed = deny.filter((n) => !AD_PRONE_NAME.test(n));
  const wrong = allow.filter((n) => AD_PRONE_NAME.test(n));
  check("the ad-list-prone name pattern refuses every stem spelling and no near miss",
    missed.length === 0 && wrong.length === 0,
    `${deny.length} refused, ${allow.length} allowed; missed: ${missed.join(", ")}; wrongly refused: ${wrong.join(", ")}`);
  // The extractor reads each route a name reaches the DOM by.
  const probe = new Set(cardNames(`<i class="a b-\${x}"></i><p id='c'></p>x.className = "d";` +
    ` el.classList.toggle("e", on); const css = \`.f .g:hover, #h {}\`;`).map(([, n]) => n));
  const routes = ["a", "b-", "c", "d", "e", "f", "g", "h"].filter((n) => !probe.has(n));
  check("the card-name extractor reads class, id, className, classList and selector names",
    routes.length === 0, `not read: ${routes.join(", ")}`);
  const names = new Set(cardNames(cardSrc).map(([, n]) => n));
  const prone = [...names].filter((n) => AD_PRONE_NAME.test(n)).sort();
  check("no class or id in the card is a name generic ad-blocker hide rules target",
    names.size >= 100 && prone.length === 0,
    `${names.size} names read; ad-list-prone: ${prone.join(", ")}`);
}

// R10-CARD-VOICE, the harmony study's other carries (probe/card-harmony-
// design 6aea0d10, HARMONY.md section 4), read off the card's own stylesheet:
// the rule each names, not a restatement of it.
{
  const ruleOf = cssRule;
  // Every regex metacharacter, the backslash among them, so a selector
  // spliced into a RegExp matches itself literally (CodeQL js/incomplete-sanitization).
  const reEscape = (s) => s.replace(/[\\^$.*+?()[\]{}|]/g, "\\$&");
  check("a selector spliced into a RegExp matches only itself, backslash included",
    new RegExp(`^${reEscape("a\\.b c")}$`).test("a\\.b c") && !new RegExp(`^${reEscape("a\\.b c")}$`).test("a\\xb c"),
    reEscape("a\\.b c"));
  // H1 (b): no caption role on either surface renders under the ramp's
  // smallest step, 12 px.
  const captions = [".legend-note", ".hl-caveat", ".sb-text", ".viewctl button",
    ".setup-hint", ".setup-result", ".setup-dest", ".fact-basis", ".fact-note",
    ".fact-text .fact-sub", ".health-mark", ".whatif .wi-hint", ".fact-row.unpriced .fact-value"];
  // A caption reads a --hpo-text-* step (D4-s3-05), and every step is at or
  // over 12 px on :host; the dialog multiplies its steps by a scale of 1 or
  // more (DIALOG_FONT_PX_MIN is the floor scaleFont divides by).
  const steps = fn("CARD_SCALE_TOKENS");
  const stepPx = (c) => {
    const m = /font-size: var\((--hpo-text-[a-z]+), \d+px\)/.exec(ruleOf(c));
    return m && steps[m[1]] ? parseFloat(steps[m[1]]) : 0;
  };
  const unfloored = captions.filter((c) => !(stepPx(c) >= 12));
  check("every caption role is floored at the ramp's 12 px step",
    unfloored.length === 0, unfloored.length ? `unfloored: ${unfloored.join(", ")}` :
      `${captions.length} roles`);
  // H2: the dialog raises the layout bar's buttons with the chip the shared
  // rule names beside them, and on a phone with the legend's touch row.
  check("the layout bar's buttons take the chip's dialog size",
    (() => {
      const tok = (sel) => (/font-size: (var\(--hpo-text-[a-z]+, \d+px\))/.exec(ruleOf(sel)) || [])[1];
      const phone = (sel) => (new RegExp(`${reEscape(sel)} \\{ font-size: (var\\(--hpo-text-[a-z]+, \\d+px\\)); \\}`).exec(cardSrc) || [])[1];
      return !!tok("dialog.expanded .chip") && tok("dialog.expanded .layout-bar button") === tok("dialog.expanded .chip") &&
        !!phone("dialog.expanded .legend") && phone("dialog.expanded .layout-bar button") === phone("dialog.expanded .legend");
    })(),
    ruleOf("dialog.expanded .layout-bar button"));
  // H3a, H3b: the rows' surface is their ink's pair, the heading the card's
  // 600. The pair is asserted in ONE rule: the rule that gives a row the
  // darkMode-literal --hpo-surface-2 also re-points its text at the ink
  // literals. Asserting the surface alone passed while the rows drew the
  // theme's text on it at 1.24:1 (906fee95e, R10-HOTFIX-CARD-HEALTH-TEXT);
  // tests/card_browser.mjs's themeMismatch measures what is painted.
  const listing = (sel) => [...cardSrc.matchAll(/([^{};`]+)\{([^{}]*)\}/g)]
    .filter((m) => m[1].split(",").map((x) => x.trim()).includes(sel)).map((m) => m[2]);
  const paired = (decl) => /background: var\(--hpo-surface-2, #f7f9fb\)/.test(decl) &&
    /--hpo-text: var\(--hpo-ink, #212121\)/.test(decl) && /--hpo-text-2: var\(--hpo-ink-2, #727272\)/.test(decl);
  check("the health and advisor rows take their surface and its ink from one rule",
    [".health-row", ".fact-inbox-row"].every((c) => listing(c).some(paired) &&
      !listing(c).some((d) => /secondary-background-color/.test(d))),
    [".health-row", ".fact-inbox-row"].map((c) => `${c}: ${listing(c).map((d) => d.trim()).join(" + ")}`).join(" | "));
  check("the health headings are the card's 600, not the user agent's 700",
    /font-weight: 600/.test(ruleOf(".health-h")), ruleOf(".health-h"));
  // H4: the replay drawing scrolls on a phone instead of shrinking its
  // labels under the chart floor.
  check("the savings replay takes the setup map's phone treatment",
    /overflow-x: auto/.test(ruleOf(".replay")) &&
    /min-width: 560px/.test(ruleOf(".replay > svg")),
    `${ruleOf(".replay")} | ${ruleOf(".replay > svg")}`);
  // C1: the receipt's fallbacks agree with the token they stand in for.
  const sm = vm.runInContext("CARD_SCALE_TOKENS", ctx)["--hpo-text-sm"];
  check("the receipt's text-sm fallbacks are the token's own value",
    !/var\(--hpo-text-sm, (?!13px)/.test(cardSrc) && String(sm).includes("13"),
    `token ${JSON.stringify(sm)}`);
  // H3c: the savings page with nothing settled is the card's one empty shape.
  const empty = build(slotStates, {});
  empty._onCardClick({});
  empty.dialog.page = "savings";
  empty._render();
  const ep = collect(empty.shadowRoot).join("\n");
  check("the savings page's empty state is the card's one empty shape",
    /<div class="empty">No settled savings months yet\.<\/div>/.test(ep) &&
    !/savings-empty/.test(ep), (/<[^>]*>No settled savings[^<]*/.exec(ep) || ["(none)"])[0]);
}

// D4-01: the COMPACT chart's rendered font is floored, not left to shrink
// with the container. The audit measured a 287 px dashboard tile rendering
// axis text at 3.19 px glyph height -- the label outlines were gone. The
// card boosts the viewBox-unit font as the measured width falls, so the
// rendered size (font units x width / 900) stays >= the floor, and the
// margins scale with any boost so labels keep their relative space.
{
  const renderedFontOf = (w) => {
    const c = withAllSeries();
    // The CHART's width, not the host's: the floor divides by the box the
    // text is actually drawn in, which is 26 px narrower than the host
    // (D4-01, #256). The stub answers a constant 900x400 for every element,
    // so the width is injected on the svg the next render measures -- the
    // copy already in the DOM, which is the production path. The corrective
    // re-render is stood down for the same reason: it would re-measure the
    // FRESH svg, which the stub answers 900 for. Its own behaviour is
    // measured for real in tests/card_browser.mjs.
    c._refitCharts = () => {};
    const prior = chartSvgs(c.shadowRoot)[0];
    if (prior) {
      prior.getBoundingClientRect =
        () => ({ width: w, height: (w * 380) / 900, left: 0, top: 0 });
    }
    c._render();
    const dump = collect(c.shadowRoot).join("\n");
    const cut = dump.indexOf("chartwrap big");
    const scoped = cut === -1 ? dump : dump.slice(0, cut);
    const fonts = [...scoped.matchAll(/font-size="([\d.]+)"/g)].map((m) => Number(m[1]));
    return { max: Math.max(0, ...fonts), dump: scoped };
  };
  const wide = renderedFontOf(900);
  const phone = renderedFontOf(287);
  // 287 px: the floor demands 8 x 900 / 287 = 25.087 viewBox units, below
  // the 28-unit cap, so the floor is what the tile actually gets.
  check("a phone-width tile boosts the chart font to the floor",
    Math.abs(phone.max - (8 * 900) / 287) < 1e-9,
    `max font-size ${phone.max} at 287 px, floor ${(8 * 900) / 287}`);
  check("the rendered size at phone width is at least the 8 px floor",
    (phone.max * 287) / 900 >= 8 - 1e-9,
    `${((phone.max * 287) / 900).toFixed(2)} px rendered`);
  check("a 900 px chart is untouched (the historical 10-unit font)",
    wide.max <= 10 + 1e-9,
    `max font-size ${wide.max} at 900 px`);
  // The margins scale with the boost: the plot frame starts further right
  // than the authored 92-unit left margin, or the boosted labels would
  // collide with the axis they describe.
  const frameX = (dump) => {
    const m = dump.match(/<rect class="panel" data-panel="\w+" x="([\d.]+)"/);
    return m ? Number(m[1]) : null;
  };
  const left = vm.runInContext("MARGIN.left", ctx);
  check("the boosted font carries the left margin with it",
    frameX(phone.dump) > left + 1e-9 && Math.abs(frameX(wide.dump) - left) < 1e-9,
    `phone frame x ${frameX(phone.dump)}, wide ${frameX(wide.dump)}, authored ${left}`);
}
check("an unmeasured dialog is left alone rather than sized from zero",
  dlgOf(0) === 0);


// ---------------------------------------------------------------------------
// The slot model itself
// ---------------------------------------------------------------------------
// The editing rules are pure functions on plain arrays, exposed as a static so
// they can be exercised without a pointer, a chart or a clock.
{
  const S = Card.slots;
  const t0 = Date.parse("2026-08-22T00:00:00Z");
  const STEP = 15 * 60000;
  const H = (h) => t0 + h * 3600000;
  const bounds = [t0, H(24)];

  const fc = [];
  for (let i = 0; i < 96; i++) {
    fc.push({
      t: new Date(t0 + i * STEP).toISOString(),
      dhw_power: (i >= 8 && i < 12) || (i >= 40 && i < 44) ? 2 : 0,
      price: 1,
    });
  }
  const runs = S.runsFrom(fc, "dhw_power", 0.05, STEP);
  check("consecutive running steps collapse into one slot",
    runs.length === 2 && runs[0].start === H(2) && runs[0].end === H(3),
    JSON.stringify(runs));

  let r = S.move(runs, 0, 3600000, STEP, bounds);
  check("a slot moves without changing length",
    r[0].start === H(3) && r[0].end === H(4), JSON.stringify(r[0]));
  r = S.move(runs, 0, 1000 * 3600000, STEP, bounds);
  check("a slot pushed past the horizon stops there, unstretched",
    r[r.length - 1].end - r[r.length - 1].start === 3600000, JSON.stringify(r));
  r = S.move(runs, 0, 9 * 3600000, STEP, bounds);
  check("dragging a slot onto another merges them", r.length === 1, JSON.stringify(r));

  r = S.resize(runs, 0, "end", 3600000, STEP, bounds);
  check("resizing the end leaves the start alone",
    r[0].start === H(2) && r[0].end === H(4), JSON.stringify(r[0]));
  r = S.resize(runs, 0, "start", -3600000, STEP, bounds);
  check("resizing the start leaves the end alone",
    r[0].start === H(1) && r[0].end === H(3), JSON.stringify(r[0]));
  r = S.resize(runs, 0, "end", -99 * 3600000, STEP, bounds);
  check("a slot never collapses below one timestep",
    r[0].end - r[0].start === STEP, JSON.stringify(r[0]));
  r = S.resize(runs, 0, "start", -99 * 3600000, STEP, bounds);
  check("resizing cannot reach back before the editable range",
    r[0].start >= t0, JSON.stringify(r[0]));

  r = S.add(runs, H(20), STEP, bounds);
  check("a slot can be added in free space", r.length === 3, JSON.stringify(r));
  // Adding next to an existing slot must not swallow it: the new slot stops at
  // its neighbour, and the two then merge into one continuous block.
  r = S.add(runs, H(9), STEP, bounds, 4 * 3600000);
  const added = r.find((x) => x.start === H(9));
  check("a slot added beside another merges rather than swallowing it",
    r.length === 2 && added && added.end === H(11), JSON.stringify(r));
  r = S.add(runs, H(24), STEP, bounds);
  const last = r[r.length - 1];
  check("adding at the far edge still gives a usable slot",
    r.length === 3 && last.end === H(24) && last.end - last.start === STEP,
    JSON.stringify(last));

  check("a slot can be removed", S.remove(runs, 0).length === 1);
  check("a time resolves to the slot covering it",
    S.indexAt(runs, H(2) + 60000) === 0 && S.indexAt(runs, H(5)) === -1);

  const power = S.typicalPower(fc, "dhw_power");
  check("typical power is the mean of the running steps", power === 2, String(power));
  check("cost is power x time x price",
    Math.abs(S.cost(runs, fc, power, STEP) - 4) < 1e-9);
}

// ---------------------------------------------------------------------------
// Direct manipulation of today's slots
// ---------------------------------------------------------------------------
// The slots are edited by dragging them on the chart, so the interesting logic
// is geometric: a pointer position has to become a time, and a drag has to
// become a new arrangement. The stub reports the svg as 900px wide against a
// 900-unit viewBox, so a client x and a viewBox x coincide here; the card is
// still asked for the geometry it recorded rather than told what it should be.
const HOUR = 3600000;

// The captured plan is dated to the day it was recorded, so the clock has to
// be moved to the plan rather than the plan to the clock. Re-dating the plan
// against the real clock made these checks depend on what time of day the
// suite happened to run: the edit floor is "now", so the set of slots still in
// the future changed from one run to the next. Freeze time six hours into the
// captured day instead, which always leaves both a locked past and an
// editable future.
const RealDate = Date;
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
class FrozenDate extends RealDate {
  constructor(...a) { super(...(a.length ? a : [FROZEN])); }
  static now() { return FROZEN; }
}
ctx.Date = FrozenDate;

const drag = build(slotStates, { what_if: true });
drag._hass = mkHass(drag._hass.states);
drag._onCardClick({});

const laneDump = collect(drag.shadowRoot).join("\n");
check("the chart grows editable lanes", /class="lane"/.test(laneDump));
check("both channels get a lane",
  /data-channel="dhw"/.test(laneDump) && /data-channel="space"/.test(laneDump));
check("the plan is drawn as draggable slots", /class="slot"/.test(laneDump));
check("slots carry resize handles", /class="slot-handle"/.test(laneDump));

// R11-D12-apply-schedule-dhw: an install whose published topology says it has
// no hot water gets no hot-water lane, window editor or minimum slider, and
// neither the save nor the simulation sends the hot-water keys -- a stored
// `dhw_windows` is a presence key, so saving it configured a tank the install
// never had. Rows: hot water absent; present as a tank; present as a combi
// store; topology unpublished (unknown claims nothing, so as before).
for (const [name, topo, shown] of [
  ["absent", { dhw: false, slots: [] }, false],
  ["tank", { dhw: true, dhw_source: "tank", slots: [] }, true],
  ["combi", { dhw: true, dhw_source: "combi", slots: [] }, true],
  ["unpublished", null, true],
]) {
  const st = JSON.parse(JSON.stringify(slotStates));
  if (topo) st[DEFAULT_SPACE].attributes.setup_topology = topo;
  const k = build(st, { what_if: true });
  k._hass = { ...mkHass(k._hass.states, () => ({})), user: { is_admin: true } };
  k._onCardClick({});
  const dump = collect(k.shadowRoot).join("\n");
  const sim = k.whatIf.overrides();
  called = null;
  k.whatIf.pendingSave = true;
  await k.whatIf.onSaveSchedule({ stopPropagation: () => {} });
  const saved = called ? called.data : {};
  const has = [
    /data-channel="dhw"/.test(dump),
    /class="wi-win-start"/.test(dump) || /class="wi-add"/.test(dump),
    /class="wi-dhw-min"/.test(dump),
    "dhw_windows" in saved && "dhw_min_temperature" in saved,
    "dhw_windows" in sim && "dhw_min_temperature" in sim,
  ];
  check(`D12 hot-water axis, ${name}: lane, window editor, minimum, save and simulate keys ` +
    (shown ? "all present" : "all absent"),
    has.every((x) => x === shown) && /data-channel="space"/.test(dump) &&
      "day_start_hour" in saved && "comfort_temp_day" in saved,
    JSON.stringify({ has, saved: Object.keys(saved) }));
  called = null;
}

const svgOf = (card) => card.shadowRoot.querySelector(".chartwrap svg");
const fire = (el, type, ev) => (el._listeners[type] || []).forEach((f) => f(ev));

const geom = drag._geom;
check("the card records the geometry a pointer needs",
  !!geom && Number.isFinite(geom.plotL) && geom.plotW > 0);

const xOf = (t) =>
  geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW;

// Round-tripping a time through the geometry is the whole basis of dragging.
const probe = geom.windowStart + 5 * HOUR;
check("a screen position maps back to the time under it",
  Math.abs(timeAtClientX(svgOf(drag), xOf(probe), drag._geom) - probe) < 60000);

const evAt = (t, target) => ({
  clientX: xOf(t), clientY: 0, target,
  stopPropagation() {}, preventDefault() {},
});

// A slot that is entirely in the past cannot be rescheduled, so pick one that
// the editor will actually let us move.
const editable = () => {
  const runs = drag.manual.draft().dhw;
  const [lo] = drag.manual.bounds();
  const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
  return { runs, i };
};

{
  const { runs, i } = editable();
  check("there is a future hot water slot to edit", i >= 0);
  if (i >= 0) {
    const before = { ...runs[i] };
    const [lo0] = drag.manual.bounds();
    const pastBefore = JSON.stringify(runs.filter((r) => r.end <= lo0));
    const svg = svgOf(drag);
    const target = { dataset: { channel: "dhw", index: String(i) } };
    fire(svg, "pointerdown", evAt(before.start + 60000, target));
    fire(svg, "pointermove", evAt(before.start + 60000 + HOUR, target));
    const moved = drag.manual.draft().dhw[i];
    check("dragging a slot moves it",
      moved && moved.start === before.start + HOUR,
      `${before.start} -> ${moved && moved.start}`);
    check("and keeps its length",
      moved && moved.end - moved.start === before.end - before.start);
    // Making room for an edit must not rewrite what already happened: the
    // editable range starts at the present, and clamping every slot into it
    // would haul this morning's runs forward and merge them together.
    const history = drag.manual.draft().dhw.filter((r) => r.end <= lo0);
    check("editing leaves slots that have already run untouched",
      JSON.stringify(history) === pastBefore,
      `${pastBefore} -> ${JSON.stringify(history)}`);
    fire(svg, "pointerup", {});
  }
}

{
  // Re-seed from the plan so the resize starts from a known arrangement.
  drag.manual.reset();
  drag._render();
  const { runs, i } = editable();
  if (i >= 0) {
    const before = { ...runs[i] };
    const svg = svgOf(drag);
    const target = { dataset: { channel: "dhw", index: String(i), edge: "end" } };
    fire(svg, "pointerdown", evAt(before.end, target));
    fire(svg, "pointermove", evAt(before.end + HOUR, target));
    const sized = drag.manual.draft().dhw[i];
    check("dragging an edge resizes the slot",
      sized && sized.end === before.end + HOUR && sized.start === before.start,
      JSON.stringify(sized));
    fire(svg, "pointerup", {});
  }
}

// Editing must never rewrite history.
{
  drag.manual.reset();
  const [lo] = drag.manual.bounds();
  const past = drag.manual.draft().dhw.findIndex((r) => r.end <= lo);
  if (past >= 0) {
    const before = JSON.stringify(drag.manual.draft().dhw[past]);
    const svg = svgOf(drag);
    const target = { dataset: { channel: "dhw", index: String(past) } };
    fire(svg, "pointerdown", evAt(lo - HOUR, target));
    fire(svg, "pointermove", evAt(lo, target));
    check("a slot that has already happened cannot be dragged",
      JSON.stringify(drag.manual.draft().dhw[past]) === before);
    fire(svg, "pointerup", {});
  } else {
    check("a slot that has already happened cannot be dragged", true);
  }
}

// Right-click: add where there is nothing, remove where there is something.
{
  drag.manual.reset();
  drag._render();
  const svg = svgOf(drag);
  const runs = drag.manual.draft().space;
  const [lo, hi] = drag.manual.bounds();
  // A time inside the editable range that no slot covers, and that is clear of
  // its neighbours: a slot added flush against another correctly merges with
  // it, which is a different behaviour and is covered by the model checks.
  let gap = null;
  for (let t = lo + HOUR; t < hi - HOUR; t += 15 * 60000) {
    if ([-HOUR, 0, HOUR].every((d) => slotFree(runs, t + d))) { gap = t; break; }
  }
  function slotFree(list, t) { return !list.some((r) => t >= r.start && t < r.end); }

  check("there is a free stretch to add into", gap !== null);
  if (gap !== null) {
    fire(svg, "contextmenu", evAt(gap, { dataset: { channel: "space" } }));
    const menu = drag.shadowRoot.querySelector(".slot-menu");
    check("right-clicking an empty lane offers to add a slot",
      !!menu && /Add a heating slot here/.test(collect(menu).join("")));
    if (menu) {
      const n = drag.manual.draft().space.length;
      fire(menu, "click", { target: { dataset: { act: "add" } }, stopPropagation() {} });
      check("choosing add creates a slot",
        drag.manual.draft().space.length === n + 1,
        JSON.stringify(drag.manual.draft().space));
      check("and the menu closes", !drag.shadowRoot.querySelector(".slot-menu"));
    }
  }
}

{
  drag.manual.reset();
  drag._render();
  const svg = svgOf(drag);
  const { runs, i } = (() => {
    const list = drag.manual.draft().space;
    const [lo] = drag.manual.bounds();
    return { runs: list, i: list.findIndex((r) => r.end > lo) };
  })();
  if (i >= 0) {
    fire(svg, "contextmenu",
      evAt(runs[i].start + 60000, { dataset: { channel: "space" } }));
    const menu = drag.shadowRoot.querySelector(".slot-menu");
    check("right-clicking a slot offers to remove it",
      !!menu && /Remove this heating slot/.test(collect(menu).join("")));
    if (menu) {
      const n = drag.manual.draft().space.length;
      fire(menu, "click", { target: { dataset: { act: "remove" } }, stopPropagation() {} });
      check("choosing remove deletes it", drag.manual.draft().space.length === n - 1);
    }
  }
}

// R11-REINTAKE-card-slot-floor: every press on a target routes to the runs it
// stands for, never to whatever lies under the pointer's time. A grown
// target's margin is off its ink, so the time alone used to offer Add.
{
  drag.manual.reset();
  drag._render();
  const runs = drag.manual.draft().dhw;
  const [lo] = drag.manual.bounds();
  const free = runs.map((r, i) => i).filter((i) => runs[i].end > lo && runs[i].start >= lo);
  check("there are two editable hot water slots to share a target", free.length >= 2, String(free.length));
  const indexAt = (t) => runs.findIndex((r) => t >= r.start && t < r.end);
  const i = free[0], j = free[1];
  const offInk = [runs[i].start - 60000, runs[i].end + 60000].find((t) => t >= lo && indexAt(t) < 0);
  check("a time in the target's margin is off every ink", offInk !== undefined);
  const menuText = () => {
    const m = drag.shadowRoot.querySelector(".slot-menu");
    return m ? collect(m).join("") : "";
  };
  if (offInk !== undefined) {
    const one = { dataset: { channel: "dhw", index: String(i) } };
    fire(svgOf(drag), "pointerdown", evAt(offInk, one));
    fire(svgOf(drag), "pointerup", {});
    check("a tap in a slot target's margin offers to remove that slot",
      /Remove this hot water slot/.test(menuText()), menuText());
    drag.lanes.closeMenu();
    fire(svgOf(drag), "contextmenu", evAt(offInk, one));
    check("a right-click in a slot target's margin offers to remove that slot",
      /Remove this hot water slot/.test(menuText()), menuText());
    drag.lanes.closeMenu();
  }
  const pair = { dataset: { channel: "dhw", index: String(i), members: `${i} ${j}` } };
  const rowsOf = () => {
    const m = drag.shadowRoot.querySelector(".slot-menu");
    return m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
  };
  fire(svgOf(drag), "contextmenu", evAt(runs[i].start + 60000, pair));
  check("a right-click on a shared target lists one remove row per member",
    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
  check("and labels each row by its time",
    /Remove the hot water slot \d\d:\d\d[^–<]*–\d\d:\d\d/.test(menuText()), menuText());
  const before = drag.manual.draft().dhw.map((r) => `${r.start}-${r.end}`);
  const menu = drag.shadowRoot.querySelector(".slot-menu");
  if (menu) {
    fire(menu, "click", { target: { dataset: { act: "remove", index: String(j) } }, stopPropagation() {} });
    const after = drag.manual.draft().dhw.map((r) => `${r.start}-${r.end}`);
    check("choosing a member's row removes that member and no other",
      after.length === before.length - 1 && !after.includes(before[j]) && after.includes(before[i]),
      JSON.stringify(after));
  }
  // A drag on a shared target moves the member whose ink is nearest the press.
  drag.manual.reset();
  drag._render();
  const was = drag.manual.draft().dhw.map((r) => ({ ...r }));
  fire(svgOf(drag), "pointerdown", evAt(was[j].start + 60000, pair));
  fire(svgOf(drag), "pointermove", evAt(was[j].start + 60000 + HOUR, pair));
  const moved = drag.manual.draft().dhw;
  check("dragging a shared target moves the member under the press, not its first",
    moved.some((r) => r.start === was[j].start + HOUR && r.end === was[j].end + HOUR) &&
      moved.some((r) => r.start === was[i].start && r.end === was[i].end),
    JSON.stringify(moved.map((r) => [r.start, r.end])));
  fire(svgOf(drag), "pointerup", {});
  drag.lanes.closeMenu();
  drag.manual.reset();
  drag._render();
  fire(svgOf(drag), "pointerdown", evAt(runs[i].start + 60000, pair));
  fire(svgOf(drag), "pointerup", {});
  check("a tap on a shared target lists one remove row per member",
    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
  drag.lanes.closeMenu();

  // Delete on a shared target cannot know which slot is meant: it opens the
  // chooser with focus and removes nothing.
  const svg = svgOf(drag);
  const n = drag.manual.draft().dhw.length;
  svg._listeners.keydown.forEach((f) => f({ key: "Delete", target: pair, preventDefault() {}, stopPropagation() {} }));
  check("Delete on a shared target removes nothing",
    drag.manual.draft().dhw.length === n, `${n} -> ${drag.manual.draft().dhw.length}`);
  check("and opens the member chooser",
    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
  check("with focus on its first row",
    !!document.activeElement && document.activeElement.tagName === "BUTTON" &&
      (document.activeElement.dataset || {}).index === String(i));
  drag.lanes.closeMenu();
  svg._listeners.keydown.forEach((f) => f({ key: "Enter", target: pair, preventDefault() {}, stopPropagation() {} }));
  check("Enter on a shared target opens the same member chooser",
    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
  drag.lanes.closeMenu();

  // The renderer: under a floor wider than the free slots' space, they share
  // one target, emitted at its first member, and focus comes back to it for
  // any member (restoreFocus).
  // The dialog's chart is the editor; the inline tile's lanes take no press.
  const editorSvg = () => { const all = chartSvgs(drag.shadowRoot); return all[all.length - 1]; };
  const svgIndex = chartSvgs(drag.shadowRoot).indexOf(editorSvg());
  // A second editable heating slot, so the space lane has a crowd too.
  {
    const sp = drag.manual.draft().space;
    const [, hiB] = drag.manual.bounds();
    const clear = (t) => !sp.some((r) => r.start < t + 2 * HOUR && r.end > t - HOUR);
    let t = lo + HOUR;
    while (t < hiB - 2 * HOUR && !clear(t)) t += 15 * 60000;
    drag.lanes.commitRuns("space", fn("SlotModel").add(sp, t, 15 * 60000, drag.manual.bounds()));
  }
  const geomAt = drag.geomAt;
  drag.geomAt = (k) => ({ ...geomAt.call(drag, k), minTargetX: 900 });
  drag.lanes.refreshLanes();
  drag.geomAt = geomAt;
  const shared = [...editorSvg().querySelectorAll(".slot-hit")]
    .filter((e) => e.dataset.channel === "dhw" && e.dataset.members);
  check("a crowded lane draws one shared target carrying its members",
    shared.length === 1 && shared[0].dataset.members.split(" ").length === free.length &&
      shared[0].dataset.index === String(i),
    JSON.stringify(shared.map((e) => e.dataset.members)));
  check("whose spoken label offers the choice",
    shared.length === 1 && /Press Enter or Delete to choose a slot/.test(shared[0].getAttribute("aria-label")));
  if (shared.length === 1) {
    drag.lanes.restoreFocus("dhw", j, svgIndex);
    check("restoring focus to a non-first member lands on its shared target",
      document.activeElement === shared[0],
      document.activeElement && `${document.activeElement.tagName} ${document.activeElement.className}`);
  }
  // D12 row "space lane dense": the same pass on the heating channel, and its
  // own remove-row sentence.
  const spaceShared = [...editorSvg().querySelectorAll(".slot-hit")]
    .filter((e) => e.dataset.channel === "space" && e.dataset.members);
  const spaceFree = drag.manual.draft().space.filter((r) => r.end > lo && r.start >= lo).length;
  check("the heating lane shares a target the same way when crowded",
    spaceFree >= 2 && spaceShared.length === 1 && spaceShared[0].dataset.members.split(" ").length === spaceFree,
    `${spaceFree} free; ${JSON.stringify(spaceShared.map((e) => e.dataset.members))}`);
  if (spaceShared.length === 1) {
    fire(svgOf(drag), "contextmenu", evAt(drag.manual.draft().space[Number(spaceShared[0].dataset.index)].start,
      { dataset: { ...spaceShared[0].dataset } }));
    check("and its chooser reads the heating-slot sentence per member",
      /Remove the heating slot \d\d:\d\d[^–<]*–\d\d:\d\d/.test(menuText()) &&
        rowsOf().length === spaceFree, menuText());
    drag.lanes.closeMenu();
  }
  const noShare = drag.lanes.laneGroupInner(drag.geomAt(svgIndex));
  check("at the recorded floor no target carries data-members (singleton markup)",
    /class="slot-hit"/.test(noShare) && !/data-members/.test(noShare));
  const readOnly = drag.lanes.laneGroupInner({ ...drag.geomAt(svgIndex), minTargetX: 900, interactive: false });
  check("a read-only chart (what_if off) draws no target, shared or not",
    !namesSlotTarget(readOnly));
  drag.manual.reset();
  drag._render();
}

// openMenu reads the draft and the clock at the press, not at the render
// that drew the target. A member whose end has since passed the edit floor
// is left out; a member index the draft no longer holds is left out and
// does not throw. Both are the difference between the line and the mutant
// that drops that conjunct (M9 the floor, M11 and M12 the existence guard).
{
  drag.manual.reset();
  drag._render();
  const step = 15 * 60000;
  const snap = (ms) => Math.round(ms / step) * step;
  const [lo] = drag.manual.bounds();
  const grid = snap(lo);
  const dyingEnd = grid + 2 * step;
  const dying = { start: dyingEnd - step, end: dyingEnd };
  const live = { start: dyingEnd, end: dyingEnd + 4 * step };
  drag.manual.set("dhw", [dying, live]);
  const pair = { dataset: { channel: "dhw", index: "0", members: "0 1" } };
  const rowsOf = () => {
    const m = drag.shadowRoot.querySelector(".slot-menu");
    return m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
  };
  const press = (at) => {
    let threw = null;
    try {
      fire(svgOf(drag), "contextmenu", evAt(at, pair));
    } catch (e) {
      threw = e;
    }
    return { threw, rows: rowsOf() };
  };
  const at = live.start + 60000;
  const before = press(at);
  check("before the floor moves, a shared target lists both of its members",
    !before.threw && JSON.stringify(before.rows) === JSON.stringify(["remove:0", "remove:1"]),
    `${before.threw || ""} ${JSON.stringify(before.rows)}`);
  drag.lanes.closeMenu();
  const prevDate = ctx.Date;
  ctx.Date = frozenDateClass(RealDate, dyingEnd);
  let after = { threw: "date not restored", rows: [] };
  try {
    const [lo1] = drag.manual.bounds();
    check("the edit floor now sits on the earlier member's end",
      lo1 === dyingEnd, `${lo} -> ${lo1}, dying ends ${dyingEnd}`);
    after = press(at);
  } finally {
    ctx.Date = prevDate;
  }
  check("a member whose end passed between render and the press is left out of the chooser",
    !after.threw && JSON.stringify(after.rows) === JSON.stringify(["remove:1"]),
    `${after.threw || ""} ${JSON.stringify(after.rows)}`);
  drag.lanes.closeMenu();

  // The same target, then the draft loses index 1 with no redraw. Index 1 is
  // members[0], so both the editable-guard and the row filter see a hole.
  const kept = { start: grid + step, end: grid + 3 * step };
  const extra = { start: grid + 4 * step, end: grid + 6 * step };
  drag.manual.set("dhw", [kept, extra]);
  const stale = { dataset: { channel: "dhw", index: "1", members: "1 0" } };
  const pressStale = () => {
    let threw = null;
    try {
      fire(svgOf(drag), "contextmenu", evAt(kept.start + 60000, stale));
    } catch (e) {
      threw = e;
    }
    const m = drag.shadowRoot.querySelector(".slot-menu");
    const rows = m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
    return { threw, rows };
  };
  const both = pressStale();
  check("a target naming two runs the draft holds lists both",
    !both.threw && JSON.stringify(both.rows) === JSON.stringify(["remove:1", "remove:0"]),
    `${both.threw || ""} ${JSON.stringify(both.rows)}`);
  drag.lanes.closeMenu();
  drag.manual.set("dhw", [kept]);
  const gone = pressStale();
  check("a member index the draft no longer holds is left out of the chooser",
    !gone.threw && JSON.stringify(gone.rows) === JSON.stringify(["remove:0"]),
    `${gone.threw || ""} ${JSON.stringify(gone.rows)}`);
  drag.lanes.closeMenu();
  drag.manual.reset();
  drag._render();
}

// D4-s1-02: the slot-menu used to be placed at the raw tap point, unclamped
// -- opened near the right edge or the bottom of a short chart it spilled
// past its own chart and past the viewport. `offsetWidth`/`offsetHeight` are
// absent from the stub (0 before layout in a real browser too), so they are
// patched onto the prototype for this one measurement, the way the phone-
// width chart test above patches `getBoundingClientRect`.
//
// The patch belongs on `Node.prototype`, not `HTMLElement.prototype`: the
// stub's `document.createElement` returns `new Node(t)` (card_rig.mjs), so
// `menu` is a `Node` instance and never sees `HTMLElement`'s. Patching the
// wrong class left `menu.offsetWidth`/`offsetHeight` `undefined` the whole
// time, which openMenu's own `|| 180`/`|| 40` silently absorbed -- so this
// check was validating the CODE'S fallback constants against itself
// (180/40 in, 180/40 out) rather than a real clamp against a chosen menu
// size, and could not have told a real clamp apart from one stuck
// unclamped at the fallback's own numbers.
{
  drag.manual.reset();
  drag._render();
  const svg = svgOf(drag);
  const [, hi] = drag.manual.bounds();
  const realW = Node.prototype.offsetWidth;
  const realH = Node.prototype.offsetHeight;
  Node.prototype.offsetWidth = 220;
  Node.prototype.offsetHeight = 60;
  try {
    fire(svg, "contextmenu", evAt(hi - 60000, { dataset: { channel: "space" } }));
  } finally {
    Node.prototype.offsetWidth = realW;
    Node.prototype.offsetHeight = realH;
  }
  const menu = drag.shadowRoot.querySelector(".slot-menu");
  check("right-clicking near the chart's right edge opens a menu", !!menu);
  // This fixture's own editable-range geometry never taps past x=651 on a
  // 900-wide stub chart (its "hi" bound falls well short of the plot's own
  // right edge), so the raw tap position here never actually crossed the
  // clamp boundary either -- the check below could not have told a real
  // clamp apart from one that never engaged. Call `openMenu` directly with
  // an out-of-chart position instead, which forces the clamp regardless of
  // this fixture's geometry.
  drag.lanes.closeMenu();
  const realW2 = Node.prototype.offsetWidth;
  const realH2 = Node.prototype.offsetHeight;
  Node.prototype.offsetWidth = 220;
  Node.prototype.offsetHeight = 60;
  try {
    drag.lanes.openMenu("space", hi - 60000, 5000, 5000, svg);
  } finally {
    Node.prototype.offsetWidth = realW2;
    Node.prototype.offsetHeight = realH2;
  }
  const farMenu = drag.shadowRoot.querySelector(".slot-menu");
  check("an out-of-chart tap position still opens a menu (D4-s1-02)", !!farMenu);
  if (farMenu) {
    const left = parseFloat(farMenu.style.left);
    const top = parseFloat(farMenu.style.top);
    // The stub's chartwrap rect is 900x400 (dom_stub.mjs); a 220x60 menu
    // clamps to exactly (680, 340), never (5000, 5000) -- so this cannot
    // pass on an unclamped position the way the same bound could if the
    // raw tap had merely stayed inside it by coincidence.
    check("the menu is clamped to its chart's right/bottom edge, not the raw tap point (D4-s1-02)",
      left === 900 - 220 && top === 400 - 60,
      `left=${farMenu.style.left} top=${farMenu.style.top}`);
  }
}

// The price delta is the point of the exercise: it has to move, and in the
// right direction, when the arrangement changes.
{
  drag.manual.reset();
  const base = drag.manual.costDelta();
  check("an untouched arrangement costs the same as the plan",
    Math.abs(base.delta) < 1e-9, JSON.stringify(base));

  const runs = drag.manual.draft().dhw;
  const [lo] = drag.manual.bounds();
  const i = runs.findIndex((r) => r.end > lo);
  if (i >= 0) {
    drag.lanes.commitRuns("dhw", SlotModelOf(drag).remove(runs, i));
    const less = drag.manual.costDelta();
    check("removing a slot is reported as cheaper", less.delta < 0,
      JSON.stringify(less));
  }
  function SlotModelOf(card) { return card.constructor.slots; }
}

// Applying pins the arrangement through the service the backend exposes.
{
  drag.manual.reset();
  drag._render();
  called = null;
  drag.manual.apply();
  check("applying calls the manual plan service",
    called && called.domain === "heatpump_optimizer" &&
    called.service === "apply_manual_plan",
    JSON.stringify(called && { d: called.domain, s: called.service }));
  const sent = (called && called.data) || {};
  check("it sends both channels",
    Array.isArray(sent.dhw_slots) && Array.isArray(sent.space_slots));
  const [lo] = drag.manual.bounds();
  const allFuture = [...(sent.dhw_slots || []), ...(sent.space_slots || [])]
    .every((s) => Date.parse(s.end) > lo && Date.parse(s.start) >= lo);
  check("it never tries to reschedule the past", allFuture,
    JSON.stringify(sent.dhw_slots || []));
  const iso = (sent.dhw_slots || [])[0];
  check("slots are sent as ISO timestamps",
    !iso || (!Number.isNaN(Date.parse(iso.start)) && /T/.test(iso.start)),
    JSON.stringify(iso));
}

// #3636: a published plan reaching past the manual-plan window made "Apply this
// plan" fail every time, because `build_override` refuses a slot starting
// beyond now plus the window. The card trimmed at the edit floor only, so it
// sent runs the editor itself would not let the user touch. The captured plan
// is extended to 48 h past its first step with runs before, across, just
// inside and past the ceiling: the published window (`applyEnd`), not the
// zoomed visible end `editCeiling` also carries.
{
  const STEP = 15 * 60000;
  const ceiling = FROZEN + 20 * HOUR;
  const at = (h) => ceiling + h * HOUR;
  // The forecast's `t` is local wall time with no offset, as the sensor
  // publishes it, so extended steps are written the same way.
  const local = (ms) => {
    const d = new Date(ms);
    const p = (n) => String(n).padStart(2, "0");
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}` +
      `T${p(d.getHours())}:${p(d.getMinutes())}:00`;
  };
  // [start, end) in hours from the ceiling, per channel.
  const runs = {
    dhw_power: [[-4, -3], [-2, 0.5], [1, 2], [4, 6]],
    // Starts one step short of the ceiling: inside it on this clock, but past
    // the server's on a browser clock a step ahead -- the skew allowance.
    space_power: [[-4, -3], [-0.25, 1], [4, 6]],
  };
  const extended = (windowHours, seeded = runs) => {
    const st = JSON.parse(JSON.stringify(slotStates));
    const first = Date.parse(plan.dhw_plan.forecast[0].t);
    for (const [id, field] of [[DEFAULT_DHW, "dhw_power"],
                               [DEFAULT_SPACE, "space_power"]]) {
      if (windowHours !== undefined) {
        st[id].attributes.manual_plan_window_hours = windowHours;
      }
      const fc = st[id].attributes.forecast;
      const last = fc[fc.length - 1];
      for (let t = Date.parse(last.t) + STEP; t < first + 48 * HOUR; t += STEP) {
        fc.push({ ...last, t: local(t) });
      }
      for (const f of fc) {
        const t = Date.parse(f.t);
        if (t < at(-4.5)) continue;
        f[field] = seeded[field].some(([a, b]) => t >= at(a) && t < at(b)) ? 3 : 0;
      }
    }
    return st;
  };
  const applied = (states, geom) => {
    const c = build(states, { what_if: true });
    c._hass = mkHass(states);
    c._onCardClick({});
    if (geom) c.geomAt = () => geom;
    called = null;
    c.manual.apply();
    return { card: c, data: (called && called.data) || {} };
  };
  const { card, data } = applied(extended());
  const drafted = [...card.manual.draft().dhw, ...card.manual.draft().space];
  check("the extended plan drafts runs at and past the window (#3636)",
    drafted.some((r) => r.start >= ceiling), JSON.stringify(drafted));
  // Only the seeded tail: the captured plan's own earlier runs are untouched.
  const span = (slots) => (slots || [])
    .filter((sl) => Date.parse(sl.start) >= at(-4.5))
    .map((sl) => [Date.parse(sl.start), Date.parse(sl.end)].map(
      (ms) => (ms - ceiling) / HOUR));
  check("no slot sent starts at or after the manual-plan window (#3636)",
    [...(data.dhw_slots || []), ...(data.space_slots || [])]
      .every((sl) => Date.parse(sl.start) < ceiling),
    JSON.stringify(data));
  check("a run straddling the window is sent whole, later ones dropped (#3636)",
    JSON.stringify(span(data.dhw_slots)) === JSON.stringify([[-4, -3], [-2, 0.5]]),
    JSON.stringify(span(data.dhw_slots)));
  check("a run starting within one step of the window is held back for clock skew (#3636)",
    JSON.stringify(span(data.space_slots)) === JSON.stringify([[-4, -3]]),
    JSON.stringify(span(data.space_slots)));
  // The ceiling is the window, not the zoomed view: zoomed in so the visible
  // end falls 3 h before the window, `editCeiling` would drop the run that
  // straddles the window and the one before it. Design choice: what is applied
  // does not depend on the zoom.
  const zoomed = applied(extended(), { windowStart: 0, windowEnd: at(-3) });
  check("a zoomed-in view does not change the applied runs (#3636)",
    zoomed.card.manual.editCeiling() <= at(-3) &&
      JSON.stringify(span(zoomed.data.dhw_slots)) ===
        JSON.stringify([[-4, -3], [-2, 0.5]]),
    JSON.stringify({ editCeiling: (zoomed.card.manual.editCeiling() - ceiling) / HOUR,
                     dhw: span(zoomed.data.dhw_slots) }));
  // The skew allowance is one step, not more: a run starting two steps
  // before the window is inside the server's acceptance and is sent.
  const twoSteps = applied(extended(undefined, {
    dhw_power: [],
    space_power: [[-4, -3], [-0.5, 1]],
  })).data;
  check("a run starting two steps before the window is sent (#3636)",
    JSON.stringify(span(twoSteps.space_slots)) ===
      JSON.stringify([[-4, -3], [-0.5, 1]]),
    JSON.stringify(span(twoSteps.space_slots)));

  // Null control: the captured plan ends inside the window, so the payload
  // must be byte-identical to the one a window too wide to bind produces.
  check("the captured plan ends inside the window (#3636)",
    drag.manual.planEnd() < ceiling - STEP,
    new Date(drag.manual.planEnd()).toISOString());
  const inside = applied(slotStates).data;
  const unbound = (() => {
    const st = JSON.parse(JSON.stringify(slotStates));
    for (const id of [DEFAULT_DHW, DEFAULT_SPACE]) {
      st[id].attributes.manual_plan_window_hours = 1000;
    }
    return applied(st).data;
  })();
  check("a plan wholly inside the window sends the same payload (#3636)",
    (inside.dhw_slots || []).length > 0 &&
      JSON.stringify(inside) === JSON.stringify(unbound),
    JSON.stringify({ inside, unbound }));
}

// Prices are shown in the user's currency, not the author's.
{
  const saved = drag._hass;
  drag._hass = { ...saved, config: { currency: "EUR" } };
  check("Home Assistant's configured currency is used",
    /EUR/.test(drag.manual.deltaHtml()), drag.manual.deltaHtml());
  drag._config = { ...drag._config, currency: "NOK" };
  check("an explicit card setting still wins",
    /NOK/.test(drag.manual.deltaHtml()), drag.manual.deltaHtml());
  drag._config = { ...drag._config, currency: undefined };
  drag._hass = saved;
  check("with neither, it falls back rather than showing nothing",
    /SEK/.test(drag.manual.deltaHtml()), drag.manual.deltaHtml());
}

// Every reason the optimizer can emit needs a human label, or the tooltip
// falls back to showing a raw identifier.
check("the hand-scheduled reason has a label",
  /You scheduled this/.test(cardSrc) && /manual_plan:/.test(cardSrc));

// The plan is re-optimised every few minutes. The draft has to follow it,
// except where the user has said otherwise by editing.
{
  const fresh = build(slotStates, { what_if: true });
  fresh._hass = mkHass(slotStates);
  fresh._onCardClick({});
  const seeded = JSON.stringify(fresh.manual.draft().dhw);

  // A refresh carrying a different plan must be picked up.
  const moved = JSON.parse(JSON.stringify(slotStates));
  const fc = moved[DEFAULT_DHW].attributes.forecast;
  fc.forEach((f) => { f.dhw_power = 0; });
  for (let i = 60; i < 66; i++) fc[i].dhw_power = 3;
  fresh.hass = { ...mkHass(moved), states: moved };
  const followed = JSON.stringify(fresh.manual.draft().dhw);
  check("an untouched draft follows a newly published plan",
    followed !== seeded, followed);

  // But an edit in progress must not be thrown away by a refresh landing
  // mid-drag: that would discard work the user can see themselves doing.
  const edited = fresh.manual.draft().dhw;
  const [lo] = fresh.manual.bounds();
  const i = edited.findIndex((r) => r.end > lo && r.start >= lo);
  if (i >= 0) {
    fresh.lanes.commitRuns("dhw", Card.slots.move(
      edited, i, HOUR, 15 * 60000, fresh.manual.bounds()
    ));
    const mine = JSON.stringify(fresh.manual.draft().dhw);
    const again = JSON.parse(JSON.stringify(moved));
    again[DEFAULT_DHW].attributes.forecast[70].dhw_power = 2;
    fresh.hass = { ...mkHass(again), states: again };
    check("but edits in progress survive a refresh",
      JSON.stringify(fresh.manual.draft().dhw) === mine);
  }
}

// A channel with no plan data means "we do not know", which is not the same as
// "the user wants it off": sending [] would switch hot water off until midnight.
{
  const partial = JSON.parse(JSON.stringify(slotStates));
  partial[DEFAULT_DHW].attributes.forecast = [];
  const c = build(partial, { what_if: true });
  c._hass = mkHass(partial);
  c._onCardClick({});
  called = null;
  c.manual.apply();
  check("a channel with no plan data is left automatic",
    called && called.data && !("dhw_slots" in called.data),
    JSON.stringify(called && called.data));
  check("while the channel that does have a plan is still pinned",
    called && Array.isArray(called.data.space_slots));

  const blank = JSON.parse(JSON.stringify(slotStates));
  blank[DEFAULT_DHW].attributes.forecast = [];
  blank[DEFAULT_SPACE].attributes.forecast = [];
  const empty = build(blank, { what_if: true });
  empty._hass = mkHass(blank);
  empty._onCardClick({});
  called = null;
  empty.manual.apply();
  check("with no plan at all, nothing is pinned", called === null);
}

// An override now lasts a fixed window from the moment it is applied, so the
// chart must not let a slot be dragged past that: a slot shown as pinned that
// quietly does nothing would be worse than not offering the gesture at all.
//
// This used to recompute midnight by hand and assert the ceiling was below it,
// which said nothing once the rule changed. The ceiling is now clock-independent
// -- it is measured from `now` -- so it can be asserted directly.
{
  const [, hi] = drag.manual.bounds();
  const WINDOW_H = 20;
  const applyEnd = FROZEN + WINDOW_H * HOUR;
  check("editing stops at the window the card would actually send",
    hi <= applyEnd + 1000,
    `${new Date(hi).toISOString()} vs ${new Date(applyEnd).toISOString()}`);

  // The ceiling has to come from the integration, not from a literal in the
  // card, or the chart and the service's expiry default could drift apart and
  // the chart would show slots as pinned past the point the backend frees them.
  check("the window is read from the plan, not hardcoded in the card",
    /manual_plan_window_hours/.test(cardSrc),
    "the card should read the published window");

  // Deliberately not the active override's expiry. One applied 15 hours ago has
  // 5 left, but the user editing now is composing a new plan that will last the
  // full window from this moment -- deriving the ceiling from the old expiry
  // would shrink the editable window through the day.
  {
    // An override applied 15 hours ago, with 5 left to run.
    const stale = build((() => {
      const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
      const info = {
        active: true,
        expires_at: new Date(FROZEN + 5 * HOUR).toISOString(),
        space_slots: [], dhw_slots: [], released_space: [], released_dhw: [],
      };
      st[DEFAULT_SPACE].attributes.manual_override = info;
      st[DEFAULT_DHW].attributes.manual_override = info;
      return st;
    })(), { what_if: true });
    stale.dialog.open();
    const [, staleHi] = stale.manual.bounds();
    check("the ceiling ignores the expiry already in force",
      staleHi > FROZEN + 5 * HOUR,
      `ceiling ${new Date(staleHi).toISOString()} would shrink to the old expiry`);
  }

  // Dragging hard to the right must stop there rather than run past it.
  drag.manual.reset();
  const runs = drag.manual.draft().dhw;
  const [lo] = drag.manual.bounds();
  const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
  if (i >= 0) {
    const pushed = Card.slots.move(
      runs, i, 72 * HOUR, 15 * 60000, drag.manual.bounds()
    );
    check("a slot cannot be dragged past the expiry",
      pushed.every((r) => r.end <= hi), JSON.stringify(pushed));
  }

  // And nothing sent to the backend may reach past it either, since the
  // backend frees every step at or beyond the expiry.
  drag.manual.reset();
  called = null;
  drag.manual.apply();
  const sent = [
    ...((called && called.data && called.data.dhw_slots) || []),
    ...((called && called.data && called.data.space_slots) || []),
  ];
  check("there are slots to send in the first place", sent.length > 0);
  check("no slot is sent past the expiry",
    sent.every((sl) => Date.parse(sl.end) <= hi),
    JSON.stringify(sent.filter((sl) => Date.parse(sl.end) > hi)));
}

// An override is a state the user is in, not just an action they took, so the
// card has to show it -- including when the optimizer overruled part of it.
{
  check("with no override there is nothing to go back from",
    !drag.shadowRoot.querySelector(".wi-auto"));
  check("and no override banner", !drag.shadowRoot.querySelector(".wi-override"));

  const withOverride = (info) => {
    const states = JSON.parse(JSON.stringify(slotStates));
    for (const id of [DEFAULT_SPACE, DEFAULT_DHW]) {
      states[id].attributes.manual_override = info;
    }
    const c = build(states, { what_if: true });
    c._hass = mkHass(states);
    c._onCardClick({});
    return c;
  };

  const pinned = withOverride({
    active: true,
    expires_at: new Date(FROZEN + 6 * HOUR).toISOString(),
    space_slots: [], dhw_slots: [], released_space: [], released_dhw: [],
  });
  const banner = pinned.shadowRoot.querySelector(".wi-override");
  check("an active override is announced", !!banner);
  check("and says how long it lasts",
    !!banner && /pinned until \d/i.test(banner.textContent),
    banner && banner.textContent);
  check("and offers a way back to automatic",
    !!pinned.shadowRoot.querySelector(".wi-auto"));

  // The optimizer releases pins that would breach a safety limit. Staying
  // quiet about that would leave the user believing a plan that is not running.
  const released = withOverride({
    active: true,
    expires_at: new Date(FROZEN + 6 * HOUR).toISOString(),
    space_slots: [], dhw_slots: [],
    released_space: [{ start: "x", end: "y" }],
    released_dhw: [],
  });
  const note = released.shadowRoot.querySelector(".wi-override");
  check("a pin released for safety is reported, not hidden",
    !!note && /released to protect/i.test(note.textContent),
    note && note.textContent);
}

{
  called = null;
  drag.manual.clear();
  check("going back to automatic clears the override",
    called && called.service === "clear_manual_plan");
}

// ---------------------------------------------------------------------------
// Touch can edit too (field report: on a phone, existing slots could not be
// modified or removed at all — the menu lived behind right-click, which iOS
// Safari never synthesises, and the resize handles were ~7 px wide).
// ---------------------------------------------------------------------------
{
  drag.manual.reset();
  drag.view.range = null;
  drag._render();
  const svg = svgOf(drag);
  const { runs, i } = editable();
  check("(setup) a future slot exists to tap", i >= 0);
  if (i >= 0) {
    // Tap ON a slot: down + up with no movement opens the menu with Remove.
    const target = { dataset: { channel: "dhw", index: String(i) } };
    fire(svg, "pointerdown", evAt(runs[i].start + 60000, target));
    fire(svg, "pointerup", {});
    let menu = drag.shadowRoot.querySelector(".slot-menu");
    check("tapping a slot opens the slot menu (no right-click needed)",
      !!menu && /Remove this hot water slot/.test(collect(menu).join("")),
      menu ? collect(menu).join("") : "no menu");
    if (menu) {
      const n = drag.manual.draft().dhw.length;
      fire(menu, "click", { target: { dataset: { act: "remove" } }, stopPropagation() {} });
      check("and Remove removes it", drag.manual.draft().dhw.length === n - 1);
    }

    // Tap on an EMPTY editable stretch: the add menu, from a bare press.
    drag.manual.reset();
    drag._render();
    const [lo2, hi2] = drag.manual.bounds();
    const space = drag.manual.draft().space;
    let gap2 = null;
    for (let t = lo2 + HOUR; t < hi2 - HOUR; t += 15 * 60000) {
      if (!space.some((r) => t >= r.start - HOUR && t < r.end + HOUR)) { gap2 = t; break; }
    }
    check("(setup) an empty stretch exists", gap2 !== null);
    if (gap2 !== null) {
      fire(svgOf(drag), "pointerdown", evAt(gap2, { dataset: { channel: "space" } }));
      fire(svgOf(drag), "pointerup", {});
      menu = drag.shadowRoot.querySelector(".slot-menu");
      check("tapping an empty lane offers to add a slot",
        !!menu && /Add a heating slot here/.test(collect(menu).join("")));
      if (menu) fire(menu, "click", { target: { dataset: {} }, stopPropagation() {} });
      drag.lanes.closeMenu();
    }

    // A DRAG must not open the menu on release.
    drag.manual.reset();
    drag._render();
    const e2 = editable();
    if (e2.i >= 0) {
      const t2 = { dataset: { channel: "dhw", index: String(e2.i) } };
      fire(svgOf(drag), "pointerdown", evAt(e2.runs[e2.i].start + 60000, t2));
      fire(svgOf(drag), "pointermove", evAt(e2.runs[e2.i].start + 60000 + HOUR, t2));
      fire(svgOf(drag), "pointerup", {});
      check("a real drag does not open the menu on release",
        !drag.shadowRoot.querySelector(".slot-menu"));
    }
  }

  // Coarse pointers get finger-sized resize handles; fine pointers keep the
  // slim ones the mouse tests above rely on.
  drag.manual.reset();
  coarseTouch.on = true;
  drag._render();
  const dumpCoarse = collect(drag.shadowRoot).join("\n");
  coarseTouch.on = false;
  drag._render();
  const dumpFine = collect(drag.shadowRoot).join("\n");
  const widthOf = (dump) => {
    const m = dump.match(/class="slot-handle"[^>]*width="([0-9.]+)"/);
    return m ? Number(m[1]) : null;
  };
  check("touch widens the grab handles", widthOf(dumpCoarse) === 16,
    `coarse width ${widthOf(dumpCoarse)}`);
  check("mouse keeps the slim handles", widthOf(dumpFine) === 6,
    `fine width ${widthOf(dumpFine)}`);
}

// ---------------------------------------------------------------------------
// #936 (D4-03): the 24 px HTML target floor is not a touch-only courtesy.
//
// The floor (min-width/min-height 24 px on the zoom pair, the chips, the
// dialog tabs, ...) was emitted only inside `@media (pointer: coarse)` and
// its `_coarsePointer()` JS duplicate, so under a mouse -- the pointer a
// dashboard tile usually has -- the zoom pair laid out at 20.22x20.22 px
// with 22.22 px between centres: under SC 2.5.8's 24 px minimum AND inside
// the spacing exception's 24 px circle, so the exception rescued nothing.
// The audit's grid counted 364 fine-pointer targets failing the criterion
// against 2 on the coarse arm -- the floor worked exactly where it was
// applied. The card already floors its SVG-drawn targets at TARGET_MIN_PX
// for every pointer (`_targetMinPx()` adds the touch extra only under a
// coarse pointer); the HTML floor must not be coarse-gated either.
//
// STRUCTURAL PIN, not a rendered-size test: this stub has no layout
// engine, so what it can pin is the emission -- the floor must reach the
// stylesheet through a path a fine pointer applies, i.e. outside any
// `@media (pointer: coarse)` wrapper, in BOTH stub arms (the coarse arm
// guards against a later "fine-only" rewrite the way the fine arm guards
// against this defect). Real rendered geometry is card_browser.mjs's to
// measure.
// ---------------------------------------------------------------------------
{
  // 24, read from the card's own realm rather than restated here (#136).
  const FLOOR = fn("TARGET_MIN_PX");
  // 44, the card's coarse-pointer touch EXTRA (#1320), read the same way.
  const COARSE_FLOOR = fn("TARGET_MIN_PX_COARSE");
  // Remove every `@media (...) { ... }` block whose query matches. Balanced
  // braces by hand: the wrapped rules nest one brace deep, so a flat regex
  // cannot tell "inside the wrapper" from "after it closed".
  const stripMedia = (css, query) => {
    let out = "";
    let i = 0;
    while (i < css.length) {
      const at = css.indexOf("@media", i);
      if (at < 0) { out += css.slice(i); break; }
      const open = css.indexOf("{", at);
      const head = css.slice(at, open);
      let depth = 1;
      let j = open + 1;
      while (j < css.length && depth > 0) {
        if (css[j] === "{") depth += 1;
        else if (css[j] === "}") depth -= 1;
        j += 1;
      }
      out += css.slice(i, at);
      if (!query.test(head)) out += css.slice(at, j);
      i = j;
    }
    return out;
  };
  // Executes the production symbol in the card's own realm: the stylesheet
  // exactly as a render injects it, in the stub arm named.
  const styleIn = (coarse) => {
    coarseTouch.on = coarse;
    try { return fn("cardStyleBlock")(); } finally { coarseTouch.on = false; }
  };
  const fineCss = stripMedia(styleIn(false), /pointer:\s*coarse/);
  const coarseCss = stripMedia(styleIn(true), /pointer:\s*coarse/);
  // D4-s1-03: a fold's header is a full-width button, 32 px tall under a
  // mouse; under touch it owes the same 44 px the chips do.
  const foldMin = (css) => [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)]
    .filter((m) => m[1].split(",").some((s) => s.trim() === ".hl-fold-head"))
    .map((m) => (m[2].match(/min-height:\s*(\d+)px/) || [])[1]).filter(Boolean).map(Number);
  check("a fold header is 32 px tall under a mouse and takes the 44 px touch floor under touch (D4-s1-03)",
    foldMin(fineCss).join() === "32" && foldMin(coarseCss).join() === "44",
    `fine ${foldMin(fineCss).join()}, coarse ${foldMin(coarseCss).join()}`);
  // A selector is floored when some rule names it as a whole selector token
  // (a group counts) and that rule's body sets both min-width and
  // min-height to the floor asked for.
  const floored = (css, sel, floor) =>
    [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].some((m) =>
      m[1].split(",").some((s) => s.trim() === sel) &&
      new RegExp(`min-width:\\s*${floor}px`).test(m[2]) &&
      new RegExp(`min-height:\\s*${floor}px`).test(m[2]));

  check("under a mouse, the zoom pair's 24 px floor is emitted outside the coarse media query",
    floored(fineCss, ".viewctl button", FLOOR),
    "the .viewctl button floor appears only inside @media (pointer: coarse) in the fine-pointer arm");
  check("under a mouse, the chips share that floor",
    floored(fineCss, ".chip", FLOOR),
    "no .chip rule outside @media (pointer: coarse) carries min-width/min-height 24 in the fine-pointer arm");
  check("under touch, the same controls carry the card's coarse EXTRA (#1320)",
    floored(coarseCss, ".viewctl button", COARSE_FLOOR) && floored(coarseCss, ".chip", COARSE_FLOOR),
    "the coarse arm kept the every-pointer 24 px floor instead of the 44 px touch EXTRA");
  check("and the mouse arm is not handed that EXTRA",
    !floored(fineCss, ".viewctl button", COARSE_FLOOR) && !floored(fineCss, ".chip", COARSE_FLOOR),
    "the 44 px coarse floor leaked into the every-pointer arm");
  // R6-D4-01 (#1388): the headline score pill is a control (role="button",
  // tabindex="0", a click handler) but the R5-D4-02 padding rule alone
  // reaches 25 px under a fine pointer and never the 44 px coarse floor, so
  // under touch it is the one control on the surface below the floor. It
  // must sit in the same selector list, floored at the pointer in force, in
  // BOTH arms.
  check("under touch, the score pill joins the coarse floor (#1388)",
    floored(coarseCss, ".hl-stat.hl-score", COARSE_FLOOR),
    "the score pill never joined the 44 px coarse floor the other controls share");
  check("and under a mouse it still carries the every-pointer 24 px floor",
    floored(fineCss, ".hl-stat.hl-score", FLOOR) &&
    !floored(fineCss, ".hl-stat.hl-score", COARSE_FLOOR),
    "the score pill's floor must be the every-pointer 24 px, not the coarse 44 px");
}

// ---------------------------------------------------------------------------
// Zoom-limited editing: the ceiling names its cause, and dragging pans it
// away (user report on v4.0.0: "slots can only be edited until midnight" —
// a forgotten zoom had clamped the edit ceiling to the visible window).
// ---------------------------------------------------------------------------
{
  drag.manual.reset();
  drag.view.range = null;
  drag._render();
  const dump0 = collect(drag.shadowRoot).join("\n");
  check("an unzoomed card shows no view-limit hint", !/class="wi-viewlimit"/.test(dump0));
  check("and no lane chevron", !/class="lane-more"/.test(dump0));

  drag.view.zoom(0.25);
  const parts = drag.manual.ceilingParts();
  check("zoomed: the visible edge is the binding edit limit",
    drag.manual.editCeiling() === drag._geom.windowEnd &&
      parts.visibleEnd < Math.min(parts.applyEnd, parts.planEnd),
    JSON.stringify({ceiling: drag.manual.editCeiling(), parts}));
  const dump1 = collect(drag.shadowRoot).join("\n");
  check("the lanes flag the zoom with a chevron", /class="lane-more"/.test(dump1));
  check("the what-if panel says the zoom is the limit", /class="wi-viewlimit"/.test(dump1));

  // Auto-pan: grab a slot, park the pointer at the plot's right edge, and let
  // the interval carry the view forward.
  const zoomGeom = drag._geom;
  const zx = (t) =>
    zoomGeom.plotL +
    ((t - zoomGeom.windowStart) / (zoomGeom.windowEnd - zoomGeom.windowStart)) *
      zoomGeom.plotW;
  const zRuns = drag.manual.draft().dhw;
  const [zlo] = drag.manual.bounds();
  const zi = zRuns.findIndex((r) => r.end > zlo && r.start >= zlo && r.start < zoomGeom.windowEnd);
  check("there is a visible slot to drag against the edge", zi >= 0);
  if (zi >= 0) {
    const startView = drag.view.current().start;
    const target = { dataset: { channel: "dhw", index: String(zi) } };
    fire(svgOf(drag), "pointerdown", {
      clientX: zx(zRuns[zi].start + 60000), clientY: 0, target,
      stopPropagation() {}, preventDefault() {},
    });
    fireWindow("pointermove", { clientX: 897, clientY: 0, target: {} });
    tickIntervals();
    tickIntervals();
    tickIntervals();
    check("holding the drag at the edge pans the view forward",
      drag.view.current().start > startView,
      `${startView} -> ${drag.view.current().start}`);
    fireWindow("pointerup", {});
    check("releasing the drag stops the auto-pan", !drag.lanes.dragPan);
  }

  // Closing the dialog ends the session, and the view with it: one
  // accidental pinch used to cap editing for days on a wall-mounted
  // dashboard, because the view re-anchored to "now" and never expired.
  drag.view.zoom(0.25);
  check("(setup) the view is narrowed again", !!drag.view.range);
  drag.dialog.onDialogClose();
  check("closing the dialog discards the pan/zoom view", drag.view.range === null);
  // Reopen directly: the drag above armed the one-shot click suppression,
  // which would silently spend a simulated card click.
  drag.dialog.open();
  // Narrow again: the reset-button checks below need a zoomed card.
  drag.view.zoom(0.25);

  // The hint's button is the escape hatch: one press, whole plan back.
  drag._render();
  const resetBtn = drag.shadowRoot.querySelector(".wi-viewreset");
  check("the hint carries a reset button", !!resetBtn);
  if (resetBtn) {
    fire(resetBtn, "click", { stopPropagation() {} });
    check("pressing it clears the zoom", drag.view.range === null);
    const dump2 = collect(drag.shadowRoot).join("\n");
    check("and the hint disappears with it", !/class="wi-viewlimit"/.test(dump2));
  }
}

// ---------------------------------------------------------------------------
// Nothing painted over the lanes may eat pointer events (field report,
// Safari: hover, drags and right-click add all dead wherever a filled
// series body covered the lane strip — the series are painted after the
// lanes, and SVG fills capture events by default). The stub fires events
// with pre-built targets and does no real hit-testing, so this is pinned
// at the markup level: every chart-body overlay must declare itself inert.
// ---------------------------------------------------------------------------
{
  const dump = collect(drag.shadowRoot).join("\n");
  // Every path whose class STARTS with `series`, not only the ones whose
  // class is exactly that: a filled body drawn with a second class on it is
  // the same hazard and would have slipped past an equality match (#558 C2's
  // band envelope is one).
  const seriesTags = dump.match(/<path class="series[^"]*"[^>]*>/g) || [];
  check("the chart draws series paths at all", seriesTags.length > 0);
  check("every series path is pointer-inert",
    seriesTags.every((t) => t.includes('pointer-events="none"')),
    seriesTags.find((t) => !t.includes('pointer-events="none"')));
  for (const frag of [
    '<rect class="estimated" pointer-events="none"',
    '<line class="crosshair" pointer-events="none"',
  ]) {
    check(`source keeps ${frag.slice(1, 30)}… inert`, cardSrc.includes(frag));
  }
}

// ---------------------------------------------------------------------------
// R4-D4-01 (#935): the lane strip's own labels -- the words that name which
// lane is which, on the surface the what-if editor asks a user to drag --
// were the one chart text the 8 px floor never reached: they drew at 0.8 em
// of the axis font (6.4 px exactly where that floor binds, on a phone) and
// took their contrast from whatever slot happened to be painted beneath
// them (1.01:1 over the wood lane's blocks, where AA asks 4.5:1). Two pins
// at a phone-narrow chart: every label's own rendered size clears the same
// floor the axis text gets, and every label is backed by an opaque plate of
// the card's own background, painted after that lane's slots and inert to
// pointers, so the pixels behind the glyphs are the card's, never a slot's.
// ---------------------------------------------------------------------------
{
  const MIN_PX = fn("MIN_AXIS_FONT_PX");
  const VW = fn("VIEW_W");
  const CHAR_W = fn("CHAR_WIDTH_EM");
  // A phone tile's chart: 359 px host less ha-card's 26 px chrome. The stub
  // hands every element the same constant rect, so the narrow width has to
  // go on the prototype -- an override on one svg instance is measured by
  // the first render but not by `_refitCharts`' corrective pass, which then
  // re-renders back at the stub's 900. With the prototype patched, every
  // measurement in the card agrees and the corrective pass finds no drift.
  const W = 333;
  const realRect = Node.prototype.getBoundingClientRect;
  Node.prototype.getBoundingClientRect = function () {
    return { width: W, height: 148, left: 0, top: 0 };
  };
  let markup = "";
  try {
    const narrow = build(slotStates, { what_if: true });
    narrow._hass = mkHass(narrow._hass.states);
    markup = collect(narrow.shadowRoot).join("\n");
  } finally {
    Node.prototype.getBoundingClientRect = realRect;
  }
  const labels = [...markup.matchAll(
    /<text class="lane-label" x="([\d.]+)" y="([\d.]+)" font-size="([\d.]+)"[^>]*>([^<]*)<\/text>/g
  )].map((m) => ({ x: +m[1], y: +m[2], f: +m[3], text: m[4] }));
  check("a phone-narrow chart still draws its lane labels", labels.length >= 2,
    `${labels.length} label(s): ${labels.map((l) => l.text).join(", ")}`);
  if (labels.length) {
    const px = labels.map((l) => l.f * (W / VW));
    check("every lane label clears the 8 px rendered floor",
      px.every((v) => v >= MIN_PX - 0.05),
      `rendered ${px.map((v) => v.toFixed(2)).join(", ")} px (floor ${MIN_PX} px)`);
    const plates = [...markup.matchAll(/<rect class="lane-label-plate"[^>]*>/g)]
      .map((m) => m[0]);
    check("every lane label carries a backing plate of the card's background",
      plates.length === labels.length &&
        plates.every((p) =>
          p.includes('fill="var(--card-background-color,#fff)"') &&
          p.includes('pointer-events="none"')),
      `${plates.length} plate(s) for ${labels.length} label(s)`);
    if (plates.length === labels.length) {
      const num = (p, k) => +p.match(new RegExp(` ${k}="([\\d.]+)"`))[1];
      const covered = labels.map((l, i) => {
        const p = plates[i];
        const [px0, py0, pw, ph] = ["x", "y", "width", "height"].map((k) => num(p, k));
        // The label's ink extent from the card's own per-em width constant:
        // the plate must span it horizontally, and the font's ascent and
        // descent vertically.
        return px0 <= l.x && px0 + pw >= l.x + l.text.length * l.f * CHAR_W &&
          py0 <= l.y - 0.75 * l.f && py0 + ph >= l.y + 0.25 * l.f;
      });
      check("each plate spans the whole of the label it backs",
        covered.every(Boolean),
        labels.map((l, i) => `${l.text}:${covered[i] ? "ok" : "gap"}`).join(" "));
      // The plate has to be painted ABOVE the series: the chart draws the
      // lanes' group before the series paths, so a label drawn there sat
      // under whatever bar ran through the strip, whatever plate it carried.
      // The labels therefore live in their own group the chart emits after
      // the last series path.
      const lastSeries = markup.lastIndexOf('<path class="series');
      const labelGroup = markup.lastIndexOf('<g class="lane-labels">');
      check("the labels' layer is painted after the series paths",
        lastSeries < 0 ? labelGroup >= 0 : lastSeries < labelGroup,
        `last series path at ${lastSeries}, lane-labels group at ${labelGroup}`);
    }
  }
}

// ---------------------------------------------------------------------------
// Item 23: pan and zoom the plan window
// ---------------------------------------------------------------------------
{
  const zoom = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  zoom._hass = mkHass(zoom._hass.states);

  const windowOf = (card) => {
    const b = card._buildSeries();
    return { start: b.windowStart, end: b.windowEnd, span: b.windowEnd - b.windowStart };
  };

  const base = windowOf(zoom);
  check("an untouched card renders the default window",
    zoom.view.range === null && base.span > 0);

  // Zooming has to hold the pointed-at time still. Zooming about the centre
  // walks whatever the user is looking at off the edge, so repeated zooming
  // feels like it is fighting back.
  const anchor = base.start + base.span / 4;
  zoom.view.zoom(1 / 4, anchor);
  const zoomed = windowOf(zoom);
  check("zooming in narrows the window", zoomed.span < base.span,
    `${zoomed.span} vs ${base.span}`);
  check("the anchored time stays inside the new window",
    anchor >= zoomed.start - 1 && anchor <= zoomed.end + 1,
    `anchor ${anchor} not within ${zoomed.start}..${zoomed.end}`);
  check("zooming never starts before the default window does",
    zoomed.start >= base.start - 1, `${zoomed.start} < ${base.start}`);

  // Forward-only: there is no recorded history to scroll back into, so the
  // window must not be draggable to before the start of the plan.
  zoom.view.panBy(-base.span * 10);
  check("panning backwards stops at the start of the plan",
    windowOf(zoom).start >= base.start - 1);

  zoom.view.panBy(base.span * 10);
  const far = windowOf(zoom);
  check("panning forwards stops at the end of the plan",
    far.end <= base.end + 1, `${far.end} > ${base.end}`);
  check("and panning never changes the span it is panning",
    Math.abs(far.span - zoomed.span) < 2, `${far.span} vs ${zoomed.span}`);

  // Zooming out is bounded by the plan, not by the configured plot width: past
  // the optimizer's horizon there is empty chart, not more plan.
  zoom.view.zoom(1000, null);
  const out = windowOf(zoom);
  check("zooming out stops at the extent of the plan",
    out.span <= base.span + 1, `${out.span} > ${base.span}`);

  zoom.view.reset();
  const back = windowOf(zoom);
  check("reset restores the default window exactly",
    zoom.view.range === null &&
    back.start === base.start && back.end === base.end);

  // The controls are the only route for touch and keyboard users; a gesture
  // nobody can perform is not an affordance.
  const dump = collect(zoom.shadowRoot).join("\n");
  check("the chart offers zoom controls",
    /class="vc-in"/.test(dump) && /class="vc-out"/.test(dump) &&
    /class="vc-reset"/.test(dump));
  check("reset is disabled while the view is already the default",
    /vc-reset[^>]*disabled/.test(dump));
}

// A drag that starts on a lane belongs to the slot editor. If panning stole it
// the slots would stop being draggable, which is the entire point of the lanes.
{
  const guard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  guard._hass = mkHass(guard._hass.states);
  guard._buildSeries();
  const before = guard.view.range;
  guard.view.onPanDown({
    stopPropagation(){}, clientX: 400,
    target: { dataset: { channel: "space" } },
    currentTarget: { getBoundingClientRect: () => ({ width: 900, left: 0 }) },
  });
  check("a pointerdown on a lane does not start a pan",
    guard.view.panGesture === null && guard.view.range === before);

  // A pan finishes with a click on the chart, and a click on the chart opens
  // the expanded view. Without suppression, every drag would pop the dialog.
  const svgRect = { getBoundingClientRect: () => ({ width: 900, left: 0 }) };
  guard.view.onPanDown({
    stopPropagation(){}, preventDefault(){}, clientX: 400,
    target: { dataset: {} }, currentTarget: svgRect,
  });
  check("a pointerdown on the background does start a pan", guard.view.panGesture !== null);
  const pan = guard.view.panGesture;
  pan.move({ clientX: 340 });
  pan.up();
  check("a drag suppresses the click that ends it", guard._suppressClick === true);
  guard.dialog.expanded = false;
  guard._onCardClick({});
  check("so the drag does not open the expanded view", guard.dialog.expanded === false);
  check("and the suppression is spent, not sticky", guard._suppressClick === false);
  guard._onCardClick({});
  check("a real click still opens the expanded view", guard.dialog.expanded === true);

  // A click with no movement is not a pan and must stay a click.
  const still = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  still._hass = mkHass(still._hass.states);
  still._buildSeries();
  still.view.onPanDown({
    stopPropagation(){}, preventDefault(){}, clientX: 400,
    target: { dataset: {} }, currentTarget: svgRect,
  });
  if (still.view.panGesture) still.view.panGesture.up();
  check("a click that never moved is not treated as a pan",
    still._suppressClick === false);
}

{
  // The browser synthesises a click after a slot drag's pointerup —
  // preventDefault on pointerdown suppresses compatibility mouse events but
  // not click — and on the INLINE chart that click bubbles to ha-card.
  // Without suppression, every drag ended by popping the expanded dialog open.
  const inline = build(slotStates, { what_if: true });
  inline._hass = mkHass(inline._hass.states);
  inline._buildSeries();
  const g = inline._geom;
  const svg = svgOf(inline);
  const runs = inline.manual.draft().dhw;
  const [lo] = inline.manual.bounds();
  const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
  check("the inline chart has an editable slot to drag", i >= 0 && !!g && !!svg);
  if (i >= 0) {
    const at = (t) => ({
      clientX:
        g.plotL +
        ((t - g.windowStart) / (g.windowEnd - g.windowStart)) * g.plotW,
      clientY: 0,
      target: { dataset: { channel: "dhw", index: String(i) } },
      stopPropagation() {},
      preventDefault() {},
    });
    fire(svg, "pointerdown", at(runs[i].start + 60000));
    fire(svg, "pointermove", at(runs[i].start + 60000 + HOUR));
    fire(svg, "pointerup", {});
    check("a slot drag suppresses the click that ends it",
      inline._suppressClick === true);
    inline._onCardClick({});
    check("so the drag does not open the expanded view",
      inline.dialog.expanded === false);
    inline._onCardClick({});
    check("a real click after the drag still opens it",
      inline.dialog.expanded === true);
  }
}

{
  // A re-render replaces the <dialog> element wholesale, so the font memo has
  // to be forgotten or _scaleDialogFont skips the write and the fresh
  // dialog's chrome collapses back to card size mid-session.
  const refont = build(slotStates, {});
  refont.dialog.open();
  // Measured at the stub's constant width, as a real browser would measure a
  // constant viewport: a changed width would re-trigger the write and mask
  // exactly the bug this guards against.
  const size = (card) => {
    const d = card.shadowRoot.querySelector("dialog");
    if (!d.style) d.style = {};
    card.dialog.scaleFont();
    return d.style.fontSize;
  };
  const first = size(refont);
  check("the expanded dialog chrome is sized on open", !!first);
  refont._sig = null;
  refont._render();
  const second = size(refont);
  check("a re-render while the dialog is open re-applies its font",
    second === first, `first ${first}, after re-render ${second}`);
}

// --- Scenario: the setup page (item 33) ------------------------------------
{
  const TEMP = ["sensor", "number", "input_number"];
  const topo = {
    two_zone: true, dhw: true, valve_mode: "manual",
    buffer: { volume_l: 750, is_store: true, max_temp: 70 },
    wood: { present: true, volume_l: 500 },
    // v3.16.0: the coordinator publishes the active layout's drawn edges and
    // the card draws those, rather than hardcoding pipes that can drift from
    // the physics. This is what `describe_setup` sends for a single-tank
    // house with a throttling valve, two zones and a wood furnace.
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
        place: "upper_zone", entity: "sensor.livingroom", domains: TEMP },
      { key: "lower_floor_temp_entity", label: "Lower floor temperature",
        place: "lower_zone", entity: null, domains: TEMP },
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
        place: "buffer_tank", entity: "sensor.tank", domains: TEMP },
      { key: "wood_tank_top_entity", label: "Wood tank top",
        place: "wood_tank", entity: null, domains: TEMP },
      { key: "outdoor_temp_entity", label: "Outdoor temperature",
        place: "outdoor", entity: "sensor.outside", domains: TEMP },
      { key: "heat_pump_switch_entity", label: "Heat pump switch",
        place: "heat_pump", entity: null,
        domains: ["switch", "input_boolean", "climate"] },
    ],
  };
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = topo;
  states["sensor.livingroom"] = {
    state: "21.3", attributes: { unit_of_measurement: "°C" } };
  states["sensor.tank"] = {
    state: "47.5", attributes: { unit_of_measurement: "°C" } };
  states["sensor.outside"] = { state: "unavailable", attributes: {} };
  const su = build(states);
  su._onCardClick({});
  const planPage = collect(su.shadowRoot).join("\n");
  check("the dialog offers plan and setup tabs",
    /dlg-tab[^>]*data-page="plan"/.test(planPage) &&
    /dlg-tab[^>]*data-page="setup"/.test(planPage));

  check("the dialog offers a savings tab",
    /dlg-tab[^>]*data-page="savings"/.test(planPage));

  su.dialog.page = "savings";
  su._render();
  const savingsEmpty = collect(su.shadowRoot).join("\n");
  const savingsBody = collect(
    su.shadowRoot.querySelector(".dlg-body") || su.shadowRoot
  ).join("\n");
  check("savings tab empty copy when the attribute is missing",
    /No settled savings months yet/.test(savingsEmpty));
  check("savings tab does not invent zero rows",
    !/0\.00/.test(savingsBody) && !/<tbody>\s*<tr/.test(savingsBody));
  check("legend stays off the savings page",
    !/Electricity price/.test(savingsEmpty));

  const savStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  savStates["sensor.heat_pump_optimizer_monthly_savings"] = {
    state: "100.00",
    attributes: {
      unit_of_measurement: "SEK",
      savings_months: [
        {
          month: "2026-02",
          baseline_sek: 800,
          actual_sek: 700,
          savings_sek: 100,
          savings_pct: 12,
          estimated: true,
        },
      ],
    },
  };
  const sav = build(savStates);
  sav._onCardClick({});
  sav.dialog.page = "savings";
  sav._render();
  const savingsFilled = collect(sav.shadowRoot).join("\n");
  check("savings tab draws the estimated current-month row",
    /2026-02/.test(savingsFilled) &&
    /800\.00/.test(savingsFilled) &&
    /700\.00/.test(savingsFilled) &&
    /100\.00/.test(savingsFilled) &&
    /12%/.test(savingsFilled) &&
    /estimated/.test(savingsFilled));

  // R9-UX-6: the closed month's receipt, where its spot money went, and
  // yesterday's plan against what was measured -- all from the backend.
  const rcpStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const rcpRoom = Array.from({ length: 97 }, (_, i) => 21 - 0.01 * i);
  const rcpCost = Array.from({ length: 97 }, (_, i) => 0.5 * i);
  rcpStates["sensor.heat_pump_optimizer_monthly_savings"] = {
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
        reasons: { scheduled: { kwh: 200, sek: 96 }, cheap_price: { kwh: 900, sek: 312 },
          boost: { kwh: 30, sek: 21 }, comfort_mode: { kwh: 20, sek: 14 },
          system_identification: { kwh: 10, sek: 7 }, untagged: { kwh: 5, sek: 3 } },
      }],
      plan_replay: {
        day: "2026-02-14", start: "2026-02-14T00:05:00+01:00", step_minutes: 15,
        room: rcpRoom, cost: rcpCost,
        measured: { t: [6, 12, 24], room: [20.7, 20.4, 20.0], cost: [13, 25, 50] },
      },
    },
  };
  const rcp = build(rcpStates);
  rcp._onCardClick({});
  rcp.dialog.page = "savings";
  rcp._render();
  const rcpPage = collect(rcp.shadowRoot).join("\n");
  check("UX-6: the receipt shows the backend's total and the lines it adds",
    /612\.00 SEK/.test(rcpPage) && /Spot energy/.test(rcpPage) &&
    /Grid energy fee/.test(rcpPage) && /Capacity charge/.test(rcpPage) &&
    /peak 5\.8 kW/.test(rcpPage) && !/360\.00/.test(rcpPage) && !/646\.00/.test(rcpPage),
    "space and savings_baseline restate spot; the receipt must not list them");
  check("UX-6: unpriced wear says so instead of a zero",
    /Compressor wear/.test(rcpPage) && /212 starts/.test(rcpPage) && /not priced/.test(rcpPage));
  check("UX-6: the note names what the total covers",
    /Covers spot energy, grid energy fee, capacity charge\. The savings figure compares only the spot price and the per-kWh grid fee\./.test(rcpPage));
  check("UX-6: the saving against a thermostat is the month's own row",
    /Saved 148\.00 SEK \(19 %\) against a plain thermostat/.test(rcpPage));
  // R10-SAV-WOOD-HEAT (owner ruling, 2026-11-04; amended 2026-12-02): the
  // reference has no wood, so on a house with wood configured the saving
  // subtracts an estimated firewood cost, labelled estimated; a month whose
  // cost is not counted states no saving, is badged, and says why. Each label
  // is the month row's own: the sensor's attribute, which follows the price in
  // force now, is set to the other label and must not move a note. The null
  // control is the page above: no wood, no note and no badge.
  // removed: wood taken out of the config after the month was booked, so the
  // sensor carries no label and the plan no wood view; only the row does.
  const rcpWood = (lang, rowCost, removed = false) => {
    const st = JSON.parse(JSON.stringify(rcpStates));
    const sav = st["sensor.heat_pump_optimizer_monthly_savings"].attributes;
    sav.saving_wood_cost = rowCost === "estimated" ? "not_counted" : "estimated";
    Object.assign(sav.savings_months[0], { saving_wood_cost: rowCost },
      rowCost === "not_counted" ? { savings_sek: null, savings_pct: null } : {});
    if (removed) delete sav.saving_wood_cost;
    else st[DEFAULT_SPACE].attributes.wood_fuel = { ready: true, cheaper: false, show_whatif: true, slots: [] };
    const c = build(st);
    c.hass = { states: st, language: lang };
    c._onCardClick({});
    c.dialog.page = "savings";
    c._render();
    return collect(c.shadowRoot).join("\n");
  };
  const rcpWoodNotes = (page) => [
    (page.match(/receipt-wood-note">([^<]*)/) || [])[1] || "",
    (page.match(/savings-wood-note"[^>]*>([^<]*)/) || [])[1] || "",
    (page.match(/savings-wood">([^<]*)/) || [])[1] || "",
  ];
  const woodNoteEn = "The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.";
  const woodNoteSv = "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte: dess pris eller givarna som uppskattar den saknas.";
  const woodEstEn = "The saving subtracts an estimated firewood cost.";
  const woodEstSv = "Sparandet drar av en uppskattad vedkostnad.";
  const rcpWoodUnEn = rcpWoodNotes(rcpWood("en", "not_counted"));
  const rcpWoodUnSv = rcpWoodNotes(rcpWood("sv-SE", "not_counted"));
  check("a wood month whose firewood cost is not counted states no saving, is badged, and says why on the receipt and the table (en, sv), by its own row",
    rcpWoodUnEn.join("|") === `${woodNoteEn}|${woodNoteEn}|firewood not counted` &&
    rcpWoodUnSv.join("|") === `${woodNoteSv}|${woodNoteSv}|ved ej räknad` &&
    !/Saved [0-9.]+ SEK/.test(rcpWood("en", "not_counted")),
    `${rcpWoodUnEn.join("|")} || ${rcpWoodUnSv.join("|")}`);
  const rcpWoodEstEn = rcpWoodNotes(rcpWood("en", "estimated"));
  const rcpWoodEstSv = rcpWoodNotes(rcpWood("sv-SE", "estimated"));
  check("a wood month with an estimated cost says on the receipt and the table that it is subtracted and estimated (en, sv), unbadged, by its own row",
    rcpWoodEstEn.join("|") === `${woodEstEn}|${woodEstEn}|` &&
    rcpWoodEstSv.join("|") === `${woodEstSv}|${woodEstSv}|` &&
    /Saved 148\.00 SEK/.test(rcpWood("en", "estimated")),
    `${rcpWoodEstEn.join("|")} || ${rcpWoodEstSv.join("|")}`);
  check("no wood note and no wood badge without wood",
    rcpWoodNotes(rcpPage).join("") === "");
  const rcpWoodGone = ["not_counted", "estimated"].map((cost) => rcpWoodNotes(rcpWood("en", cost, true)).join("|"));
  check("a month booked with wood keeps its note and badge once wood is removed from the config, by its own row",
    rcpWoodGone[0] === rcpWoodUnEn.join("|") && rcpWoodGone[1] === rcpWoodEstEn.join("|") &&
    /Saved 148\.00 SEK/.test(rcpWood("en", "estimated", true)) && !/Saved [0-9.]+ SEK/.test(rcpWood("en", "not_counted", true)),
    rcpWoodGone.join(" || "));
  // R11-OUTSIDE-HYBRID-SOURCE-P4 (p2-card / carry 2acc8dde): hybrid source
  // cost note and badge on both the savings receipt and the monthly table.
  const rcpHybrid = (lang, cost, removed = false) => {
    const st = JSON.parse(JSON.stringify(rcpStates));
    const savAttr = st["sensor.heat_pump_optimizer_monthly_savings"].attributes;
    if (removed) delete savAttr.hybrid_source;
    Object.assign(savAttr.savings_months[0], {
      saving_hybrid_cost: cost,
      savings_sek: cost === "not_counted" ? null : 148.0,
      savings_pct: cost === "not_counted" ? null : 50.0,
    });
    const c = build(st);
    c.hass = { states: st, language: lang };
    c._onCardClick({});
    c.dialog.page = "savings";
    c._render();
    return collect(c.shadowRoot).join("\n");
  };
  const rcpHybridNotes = (page) => [
    (page.match(/receipt-hybrid-note">([^<]*)/) || [])[1] || "",
    (page.match(/savings-hybrid-note"[^>]*>([^<]*)/) || [])[1] || "",
    (page.match(/savings-hybrid">([^<]*)/) || [])[1] || "",
  ];
  const hyNoteEn = "The saving includes heat from the second heat source. Its cost is not counted: the price or the interval's modelled heat is missing.";
  const hyNoteSv = "Sparandet inkluderar värme från den extra värmekällan. Dess kostnad räknas inte: priset eller intervallets modellerade värme saknas.";
  const hyEstEn = "The saving subtracts the second heat source's fuel cost.";
  const hyEstSv = "Sparandet drar av den extra värmekällans bränslekostnad.";
  const rcpHyUnEn = rcpHybridNotes(rcpHybrid("en", "not_counted"));
  const rcpHyUnSv = rcpHybridNotes(rcpHybrid("sv-SE", "not_counted"));
  check("a hybrid month whose cost is not counted states no saving, is badged, and says why on the receipt and the table (en, sv)",
    rcpHyUnEn.join("|") === `${hyNoteEn}|${hyNoteEn}|second source not counted` &&
    rcpHyUnSv.join("|") === `${hyNoteSv}|${hyNoteSv}|extrakälla ej räknad` &&
    !/Saved [0-9.]+ SEK/.test(rcpHybrid("en", "not_counted")),
    `${rcpHyUnEn.join("|")} || ${rcpHyUnSv.join("|")}`);
  const rcpHyEstEn = rcpHybridNotes(rcpHybrid("en", "estimated"));
  const rcpHyEstSv = rcpHybridNotes(rcpHybrid("sv-SE", "estimated"));
  check("a hybrid month with an estimated cost says on the receipt and the table that it subtracts fuel (en, sv), unbadged",
    rcpHyEstEn.join("|") === `${hyEstEn}|${hyEstEn}|` &&
    rcpHyEstSv.join("|") === `${hyEstSv}|${hyEstSv}|` &&
    /Saved 148\.00 SEK/.test(rcpHybrid("en", "estimated")),
    `${rcpHyEstEn.join("|")} || ${rcpHyEstSv.join("|")}`);
  check("all 6 card languages translate hybrid savings strings cleanly",
    ["en", "sv-SE", "de", "fi", "nb", "da"].every((lang) => {
      const un = rcpHybridNotes(rcpHybrid(lang, "not_counted"));
      const est = rcpHybridNotes(rcpHybrid(lang, "estimated"));
      return un.every((s) => s.length > 0 && !s.startsWith("savings.")) && est[0].length > 0 && est[1].length > 0 && !est[0].startsWith("savings.");
    }));
  check("no hybrid note and no hybrid badge without hybrid",
    rcpHybridNotes(rcpPage).join("") === "");
  const rcpHyGone = ["not_counted", "estimated"].map((cost) => rcpHybridNotes(rcpHybrid("en", cost, true)).join("|"));
  check("a month booked with hybrid keeps its note and badge once hybrid is removed, by its own row",
    rcpHyUnEn[0].length > 0 && rcpHyGone[0] === rcpHyUnEn.join("|") && rcpHyGone[1] === rcpHyEstEn.join("|") &&
    /Saved 148\.00 SEK/.test(rcpHybrid("en", "estimated", true)) && !/Saved [0-9.]+ SEK/.test(rcpHybrid("en", "not_counted", true)),
    rcpHyGone.join(" || "));
  // R10-SAV-METER-FLOOR: a month whose booked reference fell under the meter
  // floor states no saving; the receipt and the table say why, in en and sv.
  // The null control is the page above: no row under the floor, no note.
  const rcpFloor = (lang) => {
    const st = JSON.parse(JSON.stringify(rcpStates));
    Object.assign(st["sensor.heat_pump_optimizer_monthly_savings"].attributes.savings_months[0],
      { savings_sek: null, savings_pct: null, below_meter_floor: true });
    const c = build(st);
    c.hass = { states: st, language: lang };
    c._onCardClick({});
    c.dialog.page = "savings";
    c._render();
    return collect(c.shadowRoot).join("\n");
  };
  const rcpFloorNotes = (page) => [
    (page.match(/receipt-floor-note">([^<]*)/) || [])[1] || "",
    (page.match(/savings-floor-note"[^>]*>([^<]*)/) || [])[1] || "",
    (page.match(/savings-floor">([^<]*)/) || [])[1] || "",
  ];
  const rcpFloorEn = rcpFloorNotes(rcpFloor("en"));
  const rcpFloorSv = rcpFloorNotes(rcpFloor("sv-SE"));
  const floorEn = "No saving is stated for a month whose baseline used under half the energy the meter recorded: a baseline that low is a fault, not a saving.";
  const floorSv = "Inget sparande anges för en månad vars referens använde under hälften av den energi mätaren registrerade: en så låg referens är ett fel, inte ett sparande.";
  check("a month under the meter floor states no saving and says why on the receipt and the table (en, sv); none above it",
    rcpFloorEn[0] === floorEn && rcpFloorEn[1] === floorEn && rcpFloorEn[2] === "no saving stated" &&
    rcpFloorSv[0] === floorSv && rcpFloorSv[1] === floorSv && rcpFloorSv[2] === "inget sparande anges" &&
    !/floor-note|savings-floor/.test(rcpPage.replace(/<style>[\s\S]*?<\/style>/g, "")) &&
      !/Saved 148\.00/.test(rcpFloor("en")),
    JSON.stringify([rcpFloorEn, rcpFloorSv]));
  check("UX-6: the money goes by reason, largest first",
    /Where the money went/.test(rcpPage) &&
    rcpPage.indexOf("Cheapest hours") < rcpPage.indexOf("Keeping the house at target"));
  // R10-SAV-REASONS carry (#2256): the settlement's whole-action causes are
  // named on the receipt, not printed as the raw token.
  const rcpBars = (rcpPage.match(/receipt-bar"><span>[^<]*/g) || []).map((b) => b.split("<span>")[1]);
  check("UX-6: boost, comfort mode, step-response and unattributed money are named on the receipt",
    ["A boost you turned on", "Comfort mode you selected",
      "Measuring the house (step-response test)", "No plan step to attribute it to"]
      .every((l) => rcpBars.includes(l))
    && !rcpBars.some((l) => /^[a-z_]+$/.test(l)), rcpBars.join(" | "));
  // The class, not the instance: every reason code the integration publishes
  // has a label, read off payload.py's REASON_ constants. The idle sub-codes
  // are the one exception: they carry no money and the card words them
  // through IDLE_SUB_ORDER, never this map.
  {
    const payloadSrc = fs.readFileSync("custom_components/heatpump_optimizer/payload.py", "utf8");
    const codes = [...payloadSrc.matchAll(/^REASON_[A-Z_]+ = "([a-z_]+)"$/gm)].map((m) => m[1]);
    const labels = fn("REASON_LABELS");
    const idleSub = new Set(fn("IDLE_SUB_ORDER"));
    const unlabelled = codes.filter((c) => !idleSub.has(c) && !labels[c]);
    check("every reason code payload.py publishes has a card label (idle sub-codes aside)",
      codes.length > 0 && unlabelled.length === 0, `codes ${codes.length}; unlabelled ${unlabelled.join(",")}`);
  }
  check("UX-6: yesterday's replay names the promise and the measurement",
    /Yesterday: the plan against reality/.test(rcpPage) &&
    /Promised by the plan at 00:05/.test(rcpPage) && /Measured/.test(rcpPage) &&
    /It cost 50\.00 SEK against 48\.00 SEK promised\./.test(rcpPage) &&
    (rcpPage.match(/stroke-dasharray="6 4"/g) || []).length >= 2);
  check("UX-6: the monthly table and its estimate badge still draw",
    /2026-02/.test(rcpPage) && /estimated/.test(rcpPage) && /12%/.test(rcpPage));
  delete rcpStates["sensor.heat_pump_optimizer_monthly_savings"].attributes.plan_replay.measured.cost;
  const rcpNoMeter = build(rcpStates);
  rcpNoMeter._onCardClick({});
  rcpNoMeter.dialog.page = "savings";
  rcpNoMeter._render();
  check("UX-6: without a power meter the replay says the cost was not measured",
    /No power meter, so the cost was not measured\./.test(collect(rcpNoMeter.shadowRoot).join("\n")));

  su.dialog.page = "setup";
  su._render();
  const setupPage = collect(su.shadowRoot).join("\n");
  check("the setup page draws the system", /setup-svg/.test(setupPage) &&
    /Buffer tank \(750 L\)/.test(setupPage) && /Wood furnace tank/.test(setupPage));
  check("the setup page offers add/remove tank toggles",
    /data-tank="dhw"/.test(setupPage) && /data-tank="wood"/.test(setupPage)
    && /aria-pressed="true"/.test(setupPage));
  const tankCalls = [];
  su._hass.callService = async (domain, service, data) => {
    tankCalls.push([domain, service, data]);
  };
  const dhwBtn = su.shadowRoot.querySelector('[data-tank="dhw"]');
  if (dhwBtn) await Promise.all(
    (dhwBtn._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("toggling the DHW tank calls apply_topology",
    tankCalls.length === 1 && tankCalls[0][0] === "heatpump_optimizer"
    && tankCalls[0][1] === "apply_topology"
    && tankCalls[0][2].dhw === false
    && tankCalls[0][2].wood === true,
    JSON.stringify(tankCalls));
  check("live values are read straight from hass states",
    /21\.3 °C/.test(setupPage) && /47\.5 °C/.test(setupPage));
  // R10-UX-SETUP: one precision per unit. Home Assistant formats every entity
  // at the precision that entity sets for itself, so the owner's screenshot
  // read "19.30 °C" beside "20.8 °C" on one diagram. The control is the unit
  // the rule does not name: it must come through exactly as Home Assistant
  // spelled it.
  {
    const prec = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    prec[DEFAULT_SPACE].attributes.setup_topology = topo;
    prec["sensor.livingroom"] = { state: "19.30",
      attributes: { unit_of_measurement: "°C" } };
    prec["sensor.tank"] = { state: "20.8",
      attributes: { unit_of_measurement: "°C" } };
    prec["sensor.outside"] = { state: "3.14159",
      attributes: { unit_of_measurement: "ppm" } };
    const p = build(prec);
    p._onCardClick({});
    p.dialog.page = "setup";
    p._render();
    const dump = collect(p.shadowRoot).join("\n");
    check("two temperatures on one drawing are spelled to one precision",
      /19\.3 °C/.test(dump) && /20\.8 °C/.test(dump) &&
      !/19\.30/.test(dump),
      "19.30 °C beside 20.8 °C is two spellings of one unit");
    check("a unit the rule does not name is left as Home Assistant spelled it",
      /3\.14159 ppm/.test(dump),
      "a precision invented for a unit nobody named is a wrong number");
  }
  check("an unavailable sensor says so instead of a stale number",
    /unavailable/.test(setupPage));
  // R10-UX-SETUP: a label that does not fit its line WRAPS, and an unset
  // input is not a row at all -- the two things the owner's screenshot asked
  // for by name ("Stove or flu…", "not configured" rows in the weight of a
  // reading). Measured on the rendered rows: each carries its published label
  // whole, none carries an ellipsis, at least one is on two lines, and no row
  // is a value-less "not configured" line.
  {
    const rows = [...setupPage.matchAll(
      /<text class="setup-slot" x="[^"]*" y="[^"]*">([\s\S]*?)<\/text><rect class="setup-hit" data-key="([^"]+)"/g)];
    const labelOf = (body) => [...body.matchAll(
      /<tspan(?! class="setup-value")[^>]*>([^<]*)<\/tspan>/g)]
      .map((t) => t[1]).join(" ");
    const published = new Map(topo.slots.map((s) => [s.key, s.label]));
    check("a slot label is drawn whole, wrapped rather than cut",
      rows.length === 3 && rows.every(([, body, key]) =>
        labelOf(body) === published.get(key)) &&
      rows.some(([, body]) =>
        (body.match(/<tspan(?! class="setup-value")/g) || []).length === 2) &&
      !/…/.test(setupPage),
      rows.map(([, body, key]) => `${key}=${JSON.stringify(labelOf(body))}`).join(" | "));
    check("an unset input folds into its box's one muted line, not a row",
      !/setup-slot empty/.test(setupPage) &&
      (setupPage.match(/setup-slot folded/g) || []).length === 3 &&
      // R10-CARD-VOICE: the Configure button is every card's, not the
      // folded block's, so there is one per box.
      (setupPage.match(/class="setup-chip"/g) || []).length ===
        (su.layoutEditor.boxes || []).length &&
      (setupPage.match(/class="setup-chip-hit"/g) || []).length ===
        (su.layoutEditor.boxes || []).length,
      `${(setupPage.match(/setup-slot folded/g) || []).length} folded blocks `
      + `and ${(setupPage.match(/class="setup-chip"/g) || []).length} Configure chips`);
  }
  // Issue #40: the drawn hydronics must match the model. The model computes
  // one t_mix and feeds both circuits from it in parallel, so with a valve
  // BOTH floor boxes hang off the mixing valve; the old drawing ran the
  // slab straight from the tank, which is a different (unmodelled) system.
  const edges = (html) =>
    (html.match(/data-edge="([^"]+)"/g) || []).map((m) => m.slice(11, -1));
  const drawn = edges(setupPage);
  check("with a valve, one shared flow feeds both floors",
    drawn.includes("mixing_valve>upper_zone") &&
    drawn.includes("mixing_valve>lower_zone") &&
    drawn.includes("buffer_tank>mixing_valve") &&
    !drawn.includes("buffer_tank>lower_zone"),
    `edges drawn: ${drawn.join(", ")}`);
  // v4.0.0 (#40 feedback, item 3): the wood chain is tank to tank; the
  // wood-side blending valve is no longer a box of its own.
  check("and the wood chain is drawn tank to tank from the published edges",
    drawn.includes("wood_tank>buffer_tank") &&
    !/Wood mixing valve/.test(setupPage),
    `edges drawn: ${drawn.join(", ")}`);
  // #40 feedback, item 2: the DHW tank used to float unconnected.
  check("the heat pump visibly feeds the hot water tank",
    drawn.includes("heat_pump>dhw_tank"),
    `edges drawn: ${drawn.join(", ")}`);
  // R10-UX-SETUP: every place wears the product's own card. v4.3.0's
  // per-place silhouettes are gone -- they drew a second outline over the
  // geometry carrier's edge (the owner's "wobbly double borders") and their
  // ink crossed the rows painted around it. "Outside air is drawn open,
  // tanks are drawn closed" went with them: a card is a surface for readings
  // and makes no claim about what the place contains, so there is nothing
  // left for the open-tray silhouette to be honest about.
  {
    const cardR = vm.runInContext("SETUP_CARD_R", ctx);
    check("each box is one card, with no second silhouette over it",
      (setupPage.match(/class="setup-box"/g) || []).length ===
        (su.layoutEditor.boxes || []).length &&
      !/setup-contour/.test(setupPage) && !/setup-coil/.test(setupPage) &&
      !/setup-accent hub/.test(setupPage),
      `${(setupPage.match(/class="setup-box"/g) || []).length} cards for `
      + `${(su.layoutEditor.boxes || []).length} boxes, `
      + `${(setupPage.match(/setup-contour/g) || []).length} contours`);
    check("the card is painted from the product's surface, border and radius",
      /\.setup-box \{[^}]*fill: var\(--hpo-surface-2/.test(cardSrc) &&
      /\.setup-box \{[^}]*stroke: var\(--hpo-divider/.test(cardSrc) &&
      !/\.setup-box \{ fill: none; stroke: none; \}/.test(cardSrc) &&
      new RegExp(`<rect class="setup-box"[^>]*rx="${cardR}"`).test(setupPage),
      "one rect is both the geometry carrier the editor reads and the paint, "
      + "which is what makes one border per box possible");
  }
  // Endpoint dots and flow chevrons are ornament: none of them may carry
  // `data-edge`, or every scrape of the drawn topology inflates. Scoped to
  // the diagram's own svg -- the plan lanes elsewhere in the shadow root
  // legitimately use data-edge for their drag handles.
  {
    const svgOnly =
      (setupPage.match(/<svg class="setup-svg[\s\S]*?<\/svg>/) || [""])[0];
    check("pipe decorations never carry data-edge",
      (svgOnly.match(/data-edge=/g) || []).length === topo.edges.length &&
      (svgOnly.match(/<path class="setup-pipe/g) || []).length ===
        topo.edges.length,
      `${(svgOnly.match(/data-edge=/g) || []).length} data-edge and `
      + `${(svgOnly.match(/<path class="setup-pipe/g) || []).length} pipes `
      + `for ${topo.edges.length} edges`);
  }
  // Designer QA: the drawing's ink keeps out of its own text.
  {
    const svgOnly =
      (setupPage.match(/<svg class="setup-svg[\s\S]*?<\/svg>/) || [""])[0];
    // R10-UX-SETUP: a pipe endpoint sits ON a card's border. Every endpoint
    // used to be pulled inside by a per-place `inset`, so a pipe met the
    // shape's ink rather than the rectangle. With one flat card the border
    // IS the ink, and no endpoint may reach past it into a row of text.
    const boxes = su.layoutEditor.boxes || [];
    const inside = [];
    for (const seg of svgOnly.split('<path class="setup-pipe').slice(1)) {
      const d = (/d="([^"]*)"/.exec(seg) || [, ""])[1];
      const n = (d.match(/-?[\d.]+/g) || []).map(Number);
      if (n.length < 4) continue;
      for (const [x, y] of [[n[0], n[1]], [n[n.length - 2], n[n.length - 1]]]) {
        const b = boxes.find((c) =>
          x > c.x + 0.01 && x < c.x + c.w - 0.01 &&
          y > c.y + 0.01 && y < c.y + c.h - 0.01);
        if (b) inside.push(`${x},${y} is inside ${b.place}`);
      }
    }
    check("no pipe endpoint lands inside a card",
      inside.length === 0, inside.join("; "));
    // Every pipe carries its flow chevron: the valve's bowtie accent, whose
    // apex used to merge with the chevron on the pipe into it, went with the
    // silhouette vocabulary.
    check("every pipe carries its flow chevron",
      (svgOnly.match(/class="setup-flow"/g) || []).length === topo.edges.length,
      `${(svgOnly.match(/class="setup-flow"/g) || []).length} chevrons for `
      + `${topo.edges.length} edges`);
    // Every card has something under its title -- at the least its
    // Configure button (R10-CARD-VOICE) -- so every card draws the rule that
    // divides the two. The row-less 32-unit card that once drew none no
    // longer exists; the valve here has no live reading at all.
    const cardGs = svgOnly.split("<g>").filter((g) => /class="setup-box"/.test(g));
    const valveBoxG = cardGs.find((g) => g.includes("Mixing valve")) || "";
    check("every card divides its title from what is under it",
      valveBoxG !== "" && cardGs.length > 0 &&
      cardGs.every((g) => /setup-accent divider/.test(g)),
      `${cardGs.filter((g) => /setup-accent divider/.test(g)).length} of `
      + `${cardGs.length} cards draw the rule`);
  }
  {
    // A coordinator from before v4.0.0 still publishes the wood-valve hop
    // and a slot placed on it. The pipes anchor where the slot went — the
    // wood tank — so a stale payload degrades to the new drawing instead of
    // dropping its wood chain or losing the outlet sensor.
    const stale = JSON.parse(JSON.stringify(topo));
    stale.edges = [
      ["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"],
      ["mixing_valve", "upper_zone"],
      ["mixing_valve", "lower_zone"],
      ["wood_tank", "wood_valve"],
      ["wood_valve", "buffer_tank"],
    ];
    stale.slots = topo.slots.concat([
      { key: "valve_outlet_temp_entity", label: "Valve outlet temperature",
        place: "wood_valve", entity: null, domains: TEMP }]);
    const stStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    stStates[DEFAULT_SPACE].attributes.setup_topology = stale;
    const st = build(stStates);
    st._onCardClick({});
    st.dialog.page = "setup";
    st._render();
    const stPage = collect(st.shadowRoot).join("\n");
    const woodGroup = stPage.split("<g>")
      .find((g) => g.includes("Wood furnace tank")) || "";
    check("a stale wood-valve payload re-homes its slot onto the wood tank",
      !/Wood mixing valve/.test(stPage) &&
      /data-fold="[^"]*valve_outlet_temp_entity/.test(woodGroup) &&
      edges(stPage).includes("wood_valve>buffer_tank"),
      "the removed box must not take the outlet sensor down with it");
  }
  {
    // An older coordinator publishes no `edges` at all. The card must fall
    // back to the drawing it has always made rather than showing a system
    // with no plumbing in it.
    const legacyTopo = JSON.parse(JSON.stringify(topo));
    delete legacyTopo.edges;
    const lgStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    lgStates[DEFAULT_SPACE].attributes.setup_topology = legacyTopo;
    const lg = build(lgStates);
    lg._onCardClick({});
    lg.dialog.page = "setup";
    lg._render();
    const lgDrawn = edges(collect(lg.shadowRoot).join("\n"));
    check("a coordinator that publishes no edges still gets the old drawing",
      ["hp-buffer", "buffer-valve", "valve-upper", "valve-lower",
        "wood-buffer", "hp-dhw"].every((e) =>
        lgDrawn.includes(e)) && !lgDrawn.some((e) => e.includes(">")),
      `edges drawn: ${lgDrawn.join(", ")}`);
  }
  // The caption is wrapped across rows (SVG text does not wrap itself), so
  // match its fragments rather than the whole sentence.
  check("the wood box admits the single-tank abstraction",
    /modelled as heat into the/.test(setupPage) &&
    /heat-pump tank/.test(setupPage));
  {
    // Issue #40, stage 5: with the two-tank model active the drawing is of
    // the real plumbing, not of the abstraction. One physical 4-way valve
    // that both stores feed and both floors are served from. So there is no wood
    // valve, no wood tank pouring into the heat-pump tank, and no caption
    // claiming the wood heat is folded in, because it no longer is.
    const twoTank = JSON.parse(JSON.stringify(topo));
    twoTank.two_tank_modelled = true;
    twoTank.layout = "two_tank_4way";
    twoTank.valve_mode = "manual";
    // What `describe_setup` composes for `two_tank_4way`: both stores into
    // the one 4-way valve, and no wood chain at all.
    twoTank.edges = [
      ["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"],
      ["wood_tank", "mixing_valve"],
      ["mixing_valve", "upper_zone"],
      ["mixing_valve", "lower_zone"],
      ["heat_pump", "dhw_tank"],
    ];
    twoTank.slots.push(
      { key: "mixing_valve_target_entity", label: "Valve target",
        place: "mixing_valve", entity: null, domains: TEMP },
      // describe_setup moves this slot onto the mixing valve in the
      // two-tank layout: one device, one place.
      { key: "valve_outlet_temp_entity", label: "Valve outlet temperature",
        place: "mixing_valve", entity: null, domains: TEMP });
    const ttStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    ttStates[DEFAULT_SPACE].attributes.setup_topology = twoTank;
    const tt = build(ttStates);
    tt._onCardClick({});
    tt.dialog.page = "setup";
    tt._render();
    const ttPage = collect(tt.shadowRoot).join("\n");
    const ttDrawn = edges(ttPage);
    check("the two-tank drawing runs both stores into one 4-way valve",
      ["heat_pump>buffer_tank", "wood_tank>mixing_valve",
        "buffer_tank>mixing_valve", "mixing_valve>upper_zone",
        "mixing_valve>lower_zone"].every((e) => ttDrawn.includes(e)) &&
      !ttDrawn.includes("wood_valve>buffer_tank") &&
      !ttDrawn.includes("wood_tank>wood_valve") &&
      !ttDrawn.includes("buffer_tank>lower_zone"),
      `edges drawn: ${ttDrawn.join(", ")}`);
    check("and names the tanks by what fills them",
      /4-way mixing valve \(manual\)/.test(ttPage) &&
      /Heat pump tank \(750 L\)/.test(ttPage) &&
      !/Buffer tank \(750 L\)/.test(ttPage) &&
      !/Wood mixing valve/.test(ttPage),
      "with two modelled stores 'buffer tank' no longer says which one");
    check("and drops the single-tank caption, which is no longer true",
      !/modelled as heat into the/.test(ttPage),
      "the box is the physics now, so the abstraction note would lie");
    // Each box is its own <g>, so ask which box the row landed in rather
    // than whether the page mentions it anywhere.
    const valveGroup = ttPage.split("<g>")
      .find((g) => g.includes("4-way mixing valve (manual)")) || "";
    check("the valve's two probes are drawn on the one valve that has them",
      /data-fold="[^"]*valve_outlet_temp_entity/.test(valveGroup) &&
      /data-fold="[^"]*mixing_valve_target_entity/.test(valveGroup) &&
      /data-place="mixing_valve"/.test(valveGroup),
      "the slot moved to the mixing valve place; drawing it anywhere else "
      + "would put a sensor on a device this system does not have");
    // The coil is off in this topo, so neither the pipe nor the caption may
    // appear. A drawing that shows plumbing the model does not run is the
    // failure this whole diagram exists to prevent.
    check("no coil in the drawing when the topology does not have one",
      !ttDrawn.includes("wood_tank>dhw_tank") &&
      !/refilled through/.test(ttPage),
      `edges drawn: ${ttDrawn.join(", ")}`);

    // v3.15.1: the same two-tank system, plus the DHW tank's cold-water inlet
    // running through a coil in the wood tank. That is a second, separate
    // path out of the wood tank: mains water on its way in, not heating
    // water on its way to the house. So it is its own pipe, and every pipe
    // the two-tank drawing already had survives.
    const coil = JSON.parse(JSON.stringify(twoTank));
    coil.dhw_wood_coil = true;
    coil.edges = twoTank.edges.concat([["wood_tank", "dhw_tank"]]);
    coil.slots.push(
      { key: "dhw_temp_entity", label: "Hot water temperature",
        place: "dhw_tank", entity: null, domains: TEMP });
    const coStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    coStates[DEFAULT_SPACE].attributes.setup_topology = coil;
    const co = build(coStates);
    co._onCardClick({});
    co.dialog.page = "setup";
    co._render();
    const coPage = collect(co.shadowRoot).join("\n");
    const coDrawn = edges(coPage);
    check("the coil is drawn as its own pipe, wood tank to hot water tank",
      coDrawn.includes("wood_tank>dhw_tank") &&
      ["heat_pump>buffer_tank", "wood_tank>mixing_valve",
        "buffer_tank>mixing_valve", "mixing_valve>upper_zone",
        "mixing_valve>lower_zone"].every((e) => coDrawn.includes(e)),
      `edges drawn: ${coDrawn.join(", ")}`);
    check("and the electric pipe survives beside the coil (#40 item 2)",
      coDrawn.includes("heat_pump>dhw_tank"),
      "with the coil, the only pipe shown used to be the wood one — "
      + "implying a tank with no electric heat source at all");
    // 33 characters, which fits the box on a single row (wrapExtra breaks
    // above 34 -- the original wording wrapped with "coil" alone on row two).
    const dhwGroup = coPage.split("<g>")
      .find((g) => g.includes("Hot water tank")) || "";
    check("and the hot water box says where its refill water comes from",
      /refilled through a wood tank coil/.test(dhwGroup),
      "the caption belongs on the tank being preheated, not loose on the page");
    // R10-UX-SETUP: the coil is carried by its own pipe and by the caption
    // on the tank it preheats. The helix that used to mark the wood tank's
    // wall went with the silhouette vocabulary, and with it the reason its
    // pipe left the wall anywhere but the wall's midpoint.
    {
      const wb = (co.layoutEditor.boxes || []).find((b) => b.place === "wood_tank");
      const coilPipe = new RegExp(
        `data-edge="wood_tank>dhw_tank"\\s+d="M ${wb.x + wb.w} ` +
        `${wb.y + wb.h / 2}`);
      check("the coil is drawn as its own pipe from the wood tank's wall",
        coilPipe.test(coPage) && !coilPipe.test(ttPage),
        "a coil drawn on a layout the model does not run is the failure this "
        + "whole diagram exists to prevent");
    }
    // R10-CARD-VOICE (the owner's prototype 1, probe/card-symbols-design):
    // a type disc on each card's outer corner, the wood tank's a spring
    // while a coil is configured, and the coil's pipe the one accent pipe.
    // The title used to be the only thing that told a tank from a valve.
    const groupsOf = (page) => page.split("<g>").slice(1)
      .filter((g) => /class="setup-box"/.test(g));
    const titleOf = (g) => (/<text class="setup-title"[^>]*>([^<]*)</.exec(g) || [])[1];
    const badgeOf = (g) => {
      const m = /<g class="type-badge( off)?" data-type="([a-z_]+)" aria-hidden="true"><circle class="badge-disc" cx="([\d.]+)" cy="([\d.]+)"/.exec(g);
      const box = /<rect class="setup-box"[^>]* x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"/.exec(g);
      return m && box ? {
        off: !!m[1], type: m[2], cx: Number(m[3]), cy: Number(m[4]),
        x: Number(box[1]), y: Number(box[2]), w: Number(box[3]),
      } : null;
    };
    const voicePage = (state) => {
      const t = JSON.parse(JSON.stringify(state === "active" ? coil : twoTank));
      if (state !== "none") t.dhw_wood_coil_configured = true;
      const s = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
      s[DEFAULT_SPACE].attributes.setup_topology = t;
      const c = build(s);
      c._onCardClick({});
      c.dialog.page = "setup";
      c._render();
      return collect(c.shadowRoot).join("\n");
    };
    const voice = { active: voicePage("active"), off: voicePage("off"),
      none: voicePage("none") };
    {
      const groups = groupsOf(voice.active);
      const types = new Map(groups.map((g) => [titleOf(g), (badgeOf(g) || {}).type]));
      const typeList = [...types].map(([t, k]) => `${t}=${k}`).join(", ");
      check("every card wears one type disc on its outer top corner",
        groups.length === 8 && groups.every((g) => {
          const b = badgeOf(g);
          return b && b.cx === b.x + b.w - 2 && b.cy === b.y + 2 &&
            (g.match(/class="type-badge/g) || []).length === 1;
        }),
        typeList);
      check("the disc tells a store from a valve from an emitter",
        types.get("Outside") === "outside" &&
        types.get("Heat pump") === "heat_source" &&
        types.get("4-way mixing valve (manual)") === "valve" &&
        types.get("Heat pump tank (750 L)") === "store" &&
        types.get("Hot water tank") === "hot_water" &&
        types.get("Upper floor") === "radiator" &&
        types.get("Lower floor (slab)") === "slab",
        typeList);
      const wood = (page) => badgeOf(groupsOf(page)
        .find((g) => /Wood furnace tank/.test(titleOf(g) || "")) || "") || {};
      const woodList = ["active", "off", "none"].map((k) =>
        `${k}: ${wood(voice[k]).type}${wood(voice[k]).off ? " (off)" : ""}`).join("; ");
      check("the wood tank's disc is a spring while a coil is configured",
        wood(voice.active).type === "coil" && !wood(voice.active).off &&
        wood(voice.off).type === "coil" && wood(voice.off).off &&
        wood(voice.none).type === "store" && !wood(voice.none).off,
        woodList);
      const accents = (page) => [...page.matchAll(
        /<path class="setup-pipe coil-pipe( off)?"( data-edge="([^"]+)")?/g)]
        .map((m) => `${m[3] || "-"}${m[1] ? " off" : ""}`);
      check("the coil's pipe is the one accent pipe, dashed when not modelled",
        accents(voice.active).join() === "wood_tank>dhw_tank" &&
        accents(voice.off).join() === "- off" &&
        accents(voice.none).length === 0 &&
        !edges(voice.off).includes("wood_tank>dhw_tank") &&
        /\.setup-pipe\.coil-pipe(?:\s*,\s*\.layout-pipe-paint\.coil-pipe)?\s*\{[^}]*stroke: var\(--hpo-accent/.test(cardSrc),
        ["active", "off", "none"].map((k) =>
          `${k}: [${accents(voice[k]).join(", ")}]`).join("; "));
      const coilWords = (page) => {
        const g = groupsOf(page).find((x) => titleOf(x) === "Hot water tank") || "";
        return [...g.matchAll(/<text class="setup-slot extra lead"[^>]*>([^<]*)</g)]
          .map((m) => m[1]);
      };
      check("the hot water box states the coil in words, one state at a time",
        coilWords(voice.active).join(" / ") ===
          "refilled through a wood tank coil / preheats the mains water" &&
        coilWords(voice.off).join(" / ") ===
          "coil configured, not modelled / needs the two-tank layout" &&
        coilWords(voice.none).join(" / ") ===
          "no hot-water coil / wood heat only",
        ["active", "off", "none"].map((k) =>
          `${k}: ${JSON.stringify(coilWords(voice[k]))}`).join("; "));
      // The Configure control names the page it means in its own ink, on
      // every card, fully configured or not: Home Assistant has no route into
      // an options step, so the name IS the destination the card can give.
      const cfg = groups.map((g) => ({
        title: titleOf(g),
        hits: (g.match(/class="setup-chip-hit"/g) || []).length,
        page: [...((/<text class="setup-chip-page"[^>]*>([\s\S]*?)<\/text>/.exec(g) || [])[1] || "")
          .matchAll(/<tspan[^>]*>([^<]*)<\/tspan>/g)].map((m) => m[1]).join(" "),
      }));
      check("every card carries a Configure button that names its page",
        cfg.length === 8 && cfg.every((c) => c.hits === 1 && c.page) &&
        (cfg.find((c) => c.title === "Upper floor") || {}).page ===
          "Sensors and entities" &&
        (cfg.find((c) => c.title === "Heat pump tank (750 L)") || {}).page ===
          "Heating system and heat storage",
        cfg.map((c) => `${c.title}: ${c.hits}x ${JSON.stringify(c.page)}`).join("; "));
      const dest = (/<p class="setup-dest">([\s\S]*?)<\/p>/.exec(voice.active) || [])[1] || "";
      check("and the page states once where that page is",
        (voice.active.match(/class="setup-dest"/g) || []).length === 1 &&
        /Find a setting/.test(dest),
        dest || "(no caption)");
      // The harmony study's reconciliation of the Badge (H2): the drawing's
      // own tiers, and the disc hidden because the box's accessible name
      // already says what it draws.
      const rule = cssRule;
      check("the disc's glyph strokes on the icon tier, its page name on the 11-unit tier",
        /stroke-width: 1\.5;/.test(rule(".type-badge ellipse")) &&
        /font-size: 11px;/.test(rule(".setup-chip-page")) &&
        /font-size: 11px;/.test(rule(".setup-slot.lead")) &&
        (voice.active.match(/class="type-badge[^"]*" data-type="[a-z_]+" aria-hidden="true"/g) || []).length === 8,
        `glyph {${rule(".type-badge ellipse").trim()}} page {${rule(".setup-chip-page").trim()}}`);
      const names = (page) => groupsOf(page).map((g) => (/^<title>([^<]*)<\/title>/.exec(g) || [])[1]);
      const woodName = (page) => names(page).find((n) => /^Wood furnace tank/.test(n || "")) || "";
      check("each box's accessible name carries its type, the wood tank's its coil state",
        names(voice.active).every(Boolean) &&
        names(voice.active).includes("4-way mixing valve (manual), mixing valve") &&
        names(voice.active).includes("Lower floor (slab), underfloor slab circuit") &&
        woodName(voice.active) === "Wood furnace tank (500 L), heat store with a hot-water coil" &&
        woodName(voice.off) ===
          "Wood furnace tank (500 L), heat store with a hot-water coil that is not modelled" &&
        woodName(voice.none) === "Wood furnace tank (500 L), heat store",
        names(voice.off).join(" | "));
      // A page name wider than the button's inside wraps inside a taller
      // button rather than running past its border.
      const pageW = (g) => Math.max(0, ...[...((/<text class="setup-chip-page"[^>]*>([\s\S]*?)<\/text>/.exec(g) || [])[1] || "")
        .matchAll(/<tspan[^>]*>([^<]*)<\/tspan>/g)]
        .map((m) => vm.runInContext(`setupTextW(${JSON.stringify(m[1])}, 11, false)`, ctx)));
      const inside = vm.runInContext("SETUP_COL_W - 2 * SETUP_PAD - 2 * SETUP_CHIP_PAD", ctx);
      check("a page name never runs past its button",
        groups.every((g) => pageW(g) <= inside) &&
        // "Heating system and heat storage" is the name wider than it.
        groups.some((g) => ((/<text class="setup-chip-page"[\s\S]*?<\/text>/
          .exec(g) || [""])[0].match(/<tspan/g) || []).length === 2),
        groups.map((g) => `${titleOf(g)}: ${pageW(g).toFixed(1)}/${inside}`).join("; "));
    }
  }
  {
    const noValve = JSON.parse(JSON.stringify(topo));
    noValve.valve_mode = "none";
    noValve.edges = [
      ["heat_pump", "buffer_tank"],
      ["buffer_tank", "upper_zone"],
      ["buffer_tank", "lower_zone"],
      ["wood_tank", "buffer_tank"],
      ["heat_pump", "dhw_tank"],
    ];
    const nvStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    nvStates[DEFAULT_SPACE].attributes.setup_topology = noValve;
    const nv = build(nvStates);
    nv._onCardClick({});
    nv.dialog.page = "setup";
    nv._render();
    const nvDrawn = edges(collect(nv.shadowRoot).join("\n"));
    check("without a valve the tank feeds both floors directly",
      nvDrawn.includes("buffer_tank>upper_zone") &&
      nvDrawn.includes("buffer_tank>lower_zone") &&
      !nvDrawn.some((e) => e.startsWith("mixing_valve>")),
      `edges drawn: ${nvDrawn.join(", ")}`);
  }
  // The hidden page must be genuinely unrendered, not display:none --
  // getBoundingClientRect on a hidden chart returns zeroes and
  // _timeAtClientX would compute garbage drag times rather than fail.
  // ARCH2-s5 C1 (the text-width owner): the chart's label-width rule lives in
  // `textWidth`, and nowhere spells it inline. The census is the finder's own
  // rule (card_shapes.mjs's `char_width_inline` at 9d8a979823), run here so the tree holds
  // it: a label's LENGTH times the average character width, outside the one
  // function that owns that estimate.
  {
    const at = cardSrc.indexOf("function textWidth");
    // The owner's own body is the one legitimate spelling; a comment that
    // names the rule is not ink. Everything else is a second copy of an
    // estimate that has to stay in step with the first.
    const owner = cardSrc.slice(at, cardSrc.indexOf("\n}", at) + 2);
    const inline = cardSrc.replace(owner, "").split("\n")
      .map((line, i) => [i + 1, line])
      .filter(([, line]) =>
        /(?:\.length|widest)\s*\*\s*CHAR_WIDTH_EM/.test(line) &&
        !/^\s*(\*|\/\/)/.test(line));
    // R10-DEEPLINK's carry: Home Assistant has no route into an options-flow
    // step, so the Configure chip names the page it opens instead of linking
    // into it. The names have to be the flow's own, or the chip points at a
    // step it misnames -- the I5 drift this group also fixes. The step id is
    // derived from the string key (`setup.page_<step>`), so this reads the
    // card's own map rather than a second copy of it. Every place the chip can
    // be drawn for resolves through STRINGS to the label
    // `translations/en.json` publishes for that step in the options menu tree.
    {
      const en = JSON.parse(fs.readFileSync(
        path.join(testsDir, "..", "custom_components", "heatpump_optimizer",
          "translations", "en.json"), "utf8"));
      // Menus reachable from init (submenus walked recursively, "back"
      // skipped): step -> label.
      const menu = {};
      const walkMenu = (id) => {
        for (const [k, v] of Object.entries(en.options.step[id].menu_options)) {
          if (k === "back" || k in menu) continue;
          menu[k] = v;
          if (en.options.step[k] && en.options.step[k].menu_options) walkMenu(k);
        }
      };
      walkMenu("init");
      const strings = vm.runInContext("STRINGS.en", ctx);
      const map = vm.runInContext("SETUP_CONFIGURE_PAGE", ctx);
      const places = Object.entries(map);
      const bad = places
        .filter(([, key]) => !String(key).startsWith("setup.page_") ||
          strings[key] !== menu[String(key).slice("setup.page_".length)])
        .map(([place, key]) => `${place}: ${JSON.stringify(strings[key])} vs ` +
          `${JSON.stringify(menu[String(key).slice("setup.page_".length)])}`);
      check("the Configure chip names the options page the flow itself names",
        places.length > 0 && bad.length === 0,
        `${places.length} place(s); ` +
        (bad.join("; ") || "each equal to translations/en.json's menu label"));
    }
    check("the chart's label-width rule is spelled in exactly one place",
      at > 0 && inline.length === 0,
      at < 0 ? "textWidth is gone" :
        `inline at ${inline.map(([n]) => n).join(", ")}`);
    // ARCH2-s5 C4's two shapes, by the same rule: the no-plan empty state and
    // the finite-number test each have one owner, and neither is re-spelled
    // inline anywhere else in the card.
    const plans = cardSrc.split("\n")
      .filter((l) => /L\("errors\.no_plan_data"\)/.test(l));
    check("the no-plan empty state is built in exactly one place",
      plans.length === 1, `${plans.length} place(s) build it`);
    // The finder's own pattern (card_shapes.mjs's `finite_inline` at 9d8a979823): the SAME
    // identifier on both sides of the `&&`, whatever that identifier is. A
    // census written as the owner's own parameter (`typeof n === ...`) would
    // miss the two sites that spelled the rule for `nowTemp` and a refit's
    // `scale` -- which is exactly what this check exists to catch. The
    // exclusion is anchored to the owner's assignment, not its name prefix: a
    // prefix match would also skip a second owner `finiteNum2`, leaving this
    // check green while the finder's census counts 2.
    const finite = cardSrc.split("\n")
      .filter((l) =>
        /typeof (\w+(?:\.\w+)?) === "number" && Number\.isFinite\(\1\)/.test(l)
        && !/^\s*(const finiteNum = |\*|\/\/)/.test(l));
    check("the finite-number test is spelled in exactly one place",
      /const finiteNum = /.test(cardSrc) && finite.length === 0,
      `${finite.length} inline spelling(s)${finite.length ? ": " + finite.map((l) => l.trim()).join(" | ") : ""}`);
  }

  check("the plan chart is genuinely unrendered on the setup page",
    !/chartwrap big/.test(setupPage) && !/class="whatif"/.test(setupPage));

  // A plan refresh must not yank the user off the page they are reading.
  su._sig = null;
  su._maybeRender(true);
  const afterRefresh = collect(su.shadowRoot).join("\n");
  check("the current page survives a plan refresh",
    su.dialog.page === "setup" && /setup-svg/.test(afterRefresh));

  su.dialog.page = "plan";
  su._render();
  const backToPlan = collect(su.shadowRoot).join("\n");
  check("switching back restores the chart and the what-if panel",
    /chartwrap big/.test(backToPlan) && !/class="setup-svg"/.test(backToPlan));

  // --- click-to-assign (item 32's second stage) ---------------------------
  su.dialog.page = "setup";
  su._render();
  const clickable = collect(su.shadowRoot).join("\n");
  {
    const foldKeys = [...clickable.matchAll(/data-fold="([^"]*)"/g)]
      .reduce((n, m) => n + m[1].split(",").filter(Boolean).length, 0);
    const rows = (clickable.match(/class="setup-hit" data-key=/g) || []).length;
    check("every slot is reachable from the diagram: a row, or inside a folded block",
      rows + foldKeys === topo.slots.length && foldKeys > 0,
      `${rows} row targets + ${foldKeys} folded keys for ${topo.slots.length} slots`);
  }

  su.setup.pickerKey = "lower_floor_temp_entity";
  su._render();
  const picking = collect(su.shadowRoot).join("\n");
  check("clicking a slot opens a picker for it",
    /class="setup-picker"/.test(picking) && /Lower floor temperature/.test(picking));
  // --- P9-f61b (found by F6.1): the S5 sweep's 204 pointer-only hits -------
  // named 6 setup-hit selectors among them. All 6 are the OTHER rows while
  // one picker is open. `#1522`'s tabindex="-1" is deliberate there (the
  // picker overlay covers the diagram, so a row left in the Tab order would
  // send focus down through what it now hides), not a missed keyboard
  // route -- guarded, not a defect.
  {
    const hits = (picking.match(/class="setup-hit[^"]*"/g) || []).length;
    const chips = (picking.match(/class="setup-chip-hit"/g) || []).length;
    check("every target on the diagram loses its tab stop while a picker covers it (#1522, P9-f61b)",
      hits > 0 && chips > 0 &&
      (picking.match(/class="setup-hit[^"]*"[^>]*tabindex="-1"/g) || []).length === hits &&
      (picking.match(/class="setup-chip-hit"[^>]*tabindex="-1"/g) || []).length === chips,
      `${(picking.match(/class="setup-hit[^"]*"[^>]*tabindex="-1"/g) || []).length} `
      + `of ${hits} targets and ${(picking.match(/class="setup-chip-hit"[^>]*tabindex="-1"/g) || []).length} `
      + `of ${chips} chips carry tabindex="-1"`);
  }
  check("and the picker that took their place is itself keyboard-reachable (P9-f61b)",
    /class="setup-picker"[^>]*tabindex="0"/.test(picking) ||
      /<select[^>]*class="[^"]*sp-select/.test(picking),
    "no focusable element found inside the picker markup");
  check("the picker offers entities of the domains the slot accepts",
    /sensor\.livingroom/.test(picking) && /sensor\.tank/.test(picking));
  check("and offers clearing the slot",
    /\(not configured\)/.test(picking));
  // The service validates domains too, but a picker that offers what the
  // service will refuse turns a wrong click into an error message instead of
  // an impossibility.
  su.setup.pickerKey = "heat_pump_switch_entity";
  su._render();
  const switchPick = collect(su.shadowRoot).join("\n");
  check("a switch slot does not offer temperature sensors",
    !/sensor\.livingroom/.test(switchPick),
    "the picker is filtered by the same domain list the service enforces");

  su.setup.pickerKey = "lower_floor_temp_entity";
  su._render();
  const calls = [];
  su._hass.callService = async (domain, service, data) => {
    calls.push([domain, service, data]);
  };
  const saveBtn = su.shadowRoot.querySelector(".sp-save");
  const select = su.shadowRoot.querySelector(".sp-select");
  if (select) select.value = "sensor.tank";
  if (saveBtn) await Promise.all(
    (saveBtn._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("assigning calls the validated service, not a config write",
    calls.length === 1 && calls[0][0] === "heatpump_optimizer"
    && calls[0][1] === "assign_entity",
    JSON.stringify(calls));
  check("and sends the slot key and the chosen entity",
    calls.length === 1 && calls[0][2].key === "lower_floor_temp_entity"
    && calls[0][2].entity_id === "sensor.tank"
    && calls[0][2].manual_setpoint === undefined,
    JSON.stringify(calls[0] && calls[0][2]));
  check("the picker closes once the assignment is away",
    su.setup.pickerKey === null);

  // Dumb mixing valve: no entity, a typed setpoint.
  topo.slots.push(
    { key: "mixing_valve_target_entity", label: "Valve target",
      place: "mixing_valve", entity: null, domains: TEMP });
  su.setup.pickerKey = "mixing_valve_target_entity";
  su._render();
  const spInput = su.shadowRoot.querySelector(".sp-setpoint");
  check("the valve-target picker offers a manual setpoint", !!spInput);
  if (spInput) spInput.value = "21";
  const callsMv = [];
  su._hass.callService = async (domain, service, data) => {
    callsMv.push([domain, service, data]);
    return true;
  };
  const saveMv = su.shadowRoot.querySelector(".sp-save");
  if (saveMv) await Promise.all(
    (saveMv._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("saving a dumb valve sends the manual setpoint and no entity",
    callsMv.length === 1
    && callsMv[0][1] === "assign_entity"
    && callsMv[0][2].key === "mixing_valve_target_entity"
    && callsMv[0][2].entity_id === ""
    && callsMv[0][2].manual_setpoint === 21,
    JSON.stringify(callsMv[0] && callsMv[0][2]));

  // A failed call must say so rather than looking like it worked.
  su.setup.pickerKey = "lower_floor_temp_entity";
  su._render();
  su._hass.callService = async () => {
    throw new Error("Entity does not exist");
  };
  const saveBtn2 = su.shadowRoot.querySelector(".sp-save");
  if (saveBtn2) await Promise.all(
    (saveBtn2._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("a rejected assignment is reported, not swallowed",
    /Could not assign/.test(su.setup.note || ""),
    `note was ${JSON.stringify(su.setup.note)}`);
  check("and the picker stays open so the choice can be corrected",
    su.setup.pickerKey === "lower_floor_temp_entity");
}

// --- Scenario: the sensor advisor page (#1269) ------------------------------
//
// The inverse of the sensor-gap advisor: the backend ranks which UNCONFIGURED
// optional temperature sensors would tighten the thermal model most, and the
// card renders that ranking on its own page in the dialog's tab system. The
// proxy is an estimate and must say so on the page. Acting on a
// suggestion must land in the assign picker for that exact slot: the same
// lane the setup page's own rows use, not a second editing path.
{
  const TEMP = ["sensor", "number", "input_number"];
  // The setup topology the assign picker needs: the two slots the advisor
  // rows below act on, at their places.
  const advTopo = {
    two_zone: true, dhw: true, valve_mode: "manual",
    buffer: { volume_l: 750, is_store: true, max_temp: 70 },
    wood: { present: false, volume_l: 500 },
    edges: [
      ["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"],
      ["mixing_valve", "upper_zone"],
      ["mixing_valve", "lower_zone"],
      ["heat_pump", "dhw_tank"],
    ],
    slots: [
      { key: "indoor_temp_entity", label: "Indoor temperature",
        place: "upper_zone", entity: "sensor.livingroom", domains: TEMP },
      { key: "lower_floor_temp_entity", label: "Lower floor temperature",
        place: "lower_zone", entity: null, domains: TEMP },
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
        place: "buffer_tank", entity: null, domains: TEMP },
      { key: "outdoor_temp_entity", label: "Outdoor temperature",
        place: "outdoor", entity: null, domains: TEMP },
    ],
  };
  // The backend's payload shape, as topology.rank_sensor_advisor publishes
  // it: priced rows first (sorted by spread), unpriced rows after, each
  // carrying its reason; the basis names what drove the replay.
  const advisor = {
    basis: "history",
    candidates: [
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
        spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
      { key: "lower_floor_temp_entity", label: "Lower floor temperature",
        spread_c: 2.87, parameters: ["lower_floor_loss_ratio"], priced: true },
      { key: "dhw_temp_entity", label: "Hot water temperature",
        priced: false, reason: "no_clamped_parameter" },
      { key: "outdoor_temp_entity", label: "Outdoor temperature",
        priced: false, reason: "weather_backed" },
      { key: "floor_return_temp_entity", label: "Floor loop return",
        priced: false, reason: "state_estimate" },
    ],
  };
  const advStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  advStates[DEFAULT_SPACE].attributes.setup_topology = advTopo;
  advStates[DEFAULT_SPACE].attributes.sensor_advisor = advisor;
  const adv = build(advStates);
  adv._onCardClick({});
  const advTabs = collect(adv.shadowRoot).join("\n");
  check("the dialog offers an advisor tab beside the other three",
    /dlg-tab[^>]*data-page="advisor"/.test(advTabs),
    "the advisor is a page in the card's page system, not a section of another");

  adv.dialog.page = "advisor";
  adv._render();
  // The whole shadow root: the rig's collect() reads the markup a render
  // produced from the root's own innerHTML, and parsed children carry none.
  const advPage = collect(adv.shadowRoot).join("\n");
  check("the advisor page ranks the priced rows with their spread",
    /Buffer tank temperature/.test(advPage)
    && /4\.13/.test(advPage)
    && /2\.87/.test(advPage)
    && advPage.indexOf("Buffer tank temperature") < advPage.indexOf("Lower floor temperature"),
    "priced rows render in the backend's order, top first");
  check("every quantified row carries the estimate label",
    (advPage.match(/estimated/g) || []).length >= 2,
    "a prior is a prior; the page must never read as a measurement");
  check("the page names what drove the replay",
    /measured power draw/.test(advPage),
    "the basis line distinguishes the history arm from the config arm");
  check("unpriced rows render after every priced one, with their reason",
    (() => {
      // Scoped to the advisor page's own markup, found by its class
      // attribute: "Outdoor temperature" is also a legend series label,
      // and ".advisor-page" also names a stylesheet rule, and both of
      // those render before the dialog does.
      const at = advPage.indexOf('setup-page advisor-page"');
      const page = at >= 0 ? advPage.slice(at) : "";
      return page.indexOf("Hot water temperature") > page.indexOf("Lower floor temperature")
        && page.indexOf("Outdoor temperature") > page.indexOf("Lower floor temperature");
    })(),
    "a row the proxy cannot price must not pose as a ranked one");

  // Acting on a suggestion: the row is a button that lands in the setup
  // page's assign picker for that exact slot -- the one editing lane the
  // card already owns. The rig's selector engine answers tag, class and
  // [attr] forms, so the row is found by its data-key and checked to BE
  // the button.
  const row = adv.shadowRoot.querySelector(
    '[data-key="buffer_tank_temp_entity"]');
  check("each suggestion is its own 24px-floor button",
    !!row && row.tagName === "BUTTON" && row.classList.contains("fact-row"),
    "a ranked list whose rows cannot be acted on is a report, not advice");
  if (row) await Promise.all(
    (row._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("acting on a suggestion opens the assign picker for that slot",
    adv.dialog.activePage() === "setup"
    && adv.setup.pickerKey === "buffer_tank_temp_entity",
    `page=${adv.dialog.activePage()} picker=${adv.setup.pickerKey}`);
  const pickerOpen = collect(adv.shadowRoot).join("\n");
  check("and the picker is the setup page's own, filters and all",
    /sp-filter|sp-select/.test(pickerOpen),
    "the advisor must reuse the one assign lane, not grow a second");
  {
    // #4043 review: the ranking row is a third route into the picker, whose
    // Save is `assign_entity`, an admin action. The gate is the picker's own
    // opener, so no route -- this one, the inbox's or the Health
    // checklist's -- opens it for a non-admin.
    const na = build(advStates);
    na._onCardClick({});
    na._hass = { ...na._hass, user: { is_admin: false } };
    na.dialog.page = "advisor";
    na._render();
    const naRow = na.shadowRoot.querySelector('[data-key="buffer_tank_temp_entity"]');
    if (naRow) await Promise.all((naRow._listeners.click || []).map((f) => f({ stopPropagation() {} })));
    const naHtml = collect(na.shadowRoot).join("\n");
    check("admin gate: non-admin advisor ranking row opens no picker and stays on the page",
      !na.setup.pickerKey && !na.shadowRoot.querySelector(".sp-save") && na.dialog.activePage() === "advisor",
      `page=${na.dialog.activePage()} picker=${na.setup.pickerKey}`);
    check("admin gate: non-admin advisor ranking keeps its rows but not as buttons",
      !!naRow && naRow.tagName !== "BUTTON" && /Buffer tank temperature/.test(naHtml)
      && !/Choose a sensor to assign it/.test(naHtml));
    na.setup.openPicker("buffer_tank_temp_entity", false);
    check("admin gate: SetupPage.openPicker itself refuses a non-admin",
      na.setup.pickerKey === null, String(na.setup.pickerKey));
  }

  // Null control: a coordinator that publishes no advisor attribute (every
  // optional temperature sensor configured) shows the page saying so, not
  // an empty table or a missing tab.
  const doneStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  doneStates[DEFAULT_SPACE].attributes.setup_topology = advTopo;
  const done = build(doneStates);
  done._onCardClick({});
  done.dialog.page = "advisor";
  done._render();
  const donePage = collect(done.shadowRoot).join("\n");
  // Only one dialog exists at a time, and the done card never saw the
  // advisor attribute, so the absence below is the page's own answer.
  // The markup form is what counts: the stylesheet text names .fact-row
  // in every render, rows or not.
  check("with no candidates the advisor page says so in as many words",
    /already configured/.test(donePage)
    && !/class="fact-row/.test(donePage),
    "an absent attribute must read as 'nothing to suggest', not as silence");

  // Swedish: the page is a first-class citizen of the card's i18n.
  const svCard = new Card();
  svCard.setConfig({ type: "custom:heatpump-optimizer-card" });
  svCard.hass = { states: advStates, language: "sv-SE" };
  svCard._onCardClick({});
  svCard.dialog.page = "advisor";
  svCard._render();
  const svPage = collect(svCard.shadowRoot).join("\n");
  check("the advisor page speaks Swedish",
    /uppskattat/.test(svPage) && /Rådgivare/.test(svPage),
    "sv strings must exist for every key the page renders");

  // WCAG 2.5.8: the rows are HTML targets, so they belong to the
  // unconditional 24px floor the #1220 repair moved out of the coarse
  // media query. A selector list that forgets the new control ships it
  // under the floor on day one. Anchored to the definition itself: the
  // name also appears in prose comments later in the file.
  check("the advisor rows sit in the html target floor's selector list",
    /\.fact-row/.test(
      cardSrc.slice(cardSrc.indexOf("const htmlTargetFloor"),
        cardSrc.indexOf("const htmlTargetFloor") + 450)),
    "a new HTML control joins the floor or ships below it");
}

// The advisor inbox's states, at module scope rather than inside the scenario
// below that first grew them, because two blocks render them now. They are the inbox's
// own checks, and the link census at the end of the file, which has to render
// every row the card can put a navigation behind (#2317). One fixture, so a
// row that stops being produced stops being produced for both.
const ADVISOR_PFX = "sensor.heat_pump_optimizer";
const inboxStates = () => {
  const s = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  s[DEFAULT_SPACE].attributes.setup_topology = {
    two_zone: true, dhw: true, valve_mode: "manual",
    buffer: { volume_l: 750, is_store: true, max_temp: 70 },
    wood: { present: false, volume_l: 500 }, edges: [],
    slots: [{ key: "lower_floor_temp_entity", label: "Lower floor temperature",
      place: "lower_zone", entity: null, domains: ["sensor"] }],
  };
  s[`${ADVISOR_PFX}_sensor_gap_advisor`] = { state: "40", last_updated: "t1", attributes: {
    top_slot: "lower_floor_temp_entity",
    gaps: [{ key: "lower_floor_temp_entity", label: "Lower floor temperature",
      empty: true, sek_per_month: 40 }] } };
  // The real sweep is 48..60 step 2 and the default setpoint, 55, is off it.
  s[`${ADVISOR_PFX}_dhw_setpoint_advisor`] = { state: "48", last_updated: "t1", attributes: {
    current_setpoint: 55, recommended_setpoint: 48, covers_heaviest_window: true,
    candidates: [[48, 9.0], [50, 9.4], [52, 9.9], [54, 10.5], [56, 11.2], [58, 12.0],
      [60, 12.9]].map(([setpoint, cost_per_day]) =>
      ({ setpoint, cost_per_day, meets_heaviest_window: true })) } };
  s[`${ADVISOR_PFX}_optimization_score`] = { state: "80", last_updated: "t1", attributes: {
    price_tiles: {
      target_minus_1: { overrides: { target_temp: 20 }, monthly_cost_delta: -90, horizon_days: 30 },
      target_plus_1: { overrides: { target_temp: 22 }, monthly_cost_delta: 95, horizon_days: 30 },
      power_cap_75: { overrides: { power_cap_kw: 3 }, monthly_cost_delta: 10, horizon_days: 30 } } } };
  s[`${ADVISOR_PFX}_valve_target_recommendation`] = { state: "21.5", last_updated: "t1", attributes: {
    reason: "cheap hours", configured_target: 21, mixing_valve_mode: "manual", price_ratio: 0.7 } };
  return s;
};
// R9-UX-9 (#1956): the classes an install with no power, energy or frequency
// signal could add, on the gap advisor it already publishes.
const fbStates = (gaps) => {
  const s = inboxStates();
  s[`${ADVISOR_PFX}_sensor_gap_advisor`].attributes.feedback_gaps = gaps;
  return s;
};
// R9-DIAG-2S (#1936): the drift alarm's two restart points.
const restartStates = (patch = {}) => {
  const s = inboxStates();
  s[`${ADVISOR_PFX}_model_restart_advisor`] = { state: "1.138", last_updated: "t1", attributes: {
    drift_alarm: true, current_scale: 0.673,
    refit: { scale: 1.138, band_percent: 10, pairs: 180, settled_days: 3.25,
      required_days: 3, settled_since: "2026-03-07T04:30:00+00:00" },
    restore: { taken_at: "2026-03-01T03:00:00+00:00", scale: 1.0 }, ...patch } };
  return s;
};

// --- Scenario: the advisor inbox (R9-UX-2, #1795) ---------------------------
//
// The Advisor tab leads with an inbox ranked by monthly value, read from the
// advisor sensors that are on by default, with actions through the services
// the card already calls. An advisor that is off by default is offered, never
// read: tests/entities.py refuses a card read of one.
{
  const PFX = ADVISOR_PFX;
  const mkInbox = (states, lang) => {
    const calls = [];
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states, ...(lang ? { language: lang } : {}),
      callService: async (...a) => { calls.push(a); } };
    c._onCardClick({});
    c.dialog.page = "advisor";
    c._render();
    return { c, calls, html: () => collect(c.shadowRoot).join("\n") };
  };
  const press = async (c, sel) => {
    const el = c.shadowRoot.querySelector(sel);
    if (el) await Promise.all(
      (el._listeners.click || []).map((f) => f({ stopPropagation() {}, detail: 1 })));
    return el;
  };

  const { c, calls, html } = mkInbox(inboxStates());
  const page = html().slice(html().indexOf('advisor-page"'));
  check("the inbox has a Worth doing section",
    /Worth doing/.test(page));
  const at = (s) => page.indexOf(s);
  // Build order is gap, hot water, valve, degree; the value order differs
  // from it, so only a sort puts the rows here.
  const order = ['data-act="try_degree"', 'data-act="apply_dhw"',
    'data-act="assign"', 'data-act="apply_valve"'].map(at);
  check("rows rank by monthly value: degree 90 > hot water 55 > gap 40 > valve (no money)",
    order.every((i) => i > 0) && order.every((i, k) => k === 0 || order[k - 1] < i),
    `positions ${order}; build order is gap, hot water, valve, degree`);
  check("the hot water at the off-grid default 55 is priced by interpolation",
    /≈ 55 SEK\/month/.test(page) && /Hot-water setpoint 55 → 48 °C/.test(page),
    "cost(55) = 10.85, cost(48) = 9.00, 1.85 * 30 = 55.5");
  check("price of a degree: the cooler tile is the saving, the warmer one is in the detail",
    /≈ 90 SEK\/month/.test(page) && /Keeping the house a degree cooler is cheaper/.test(page)
    && /Keeping it a degree warmer costs 95 SEK\/month more \(a 30-day average\)/.test(page));
  {
    const asUser = (user) => {
      const c = new Card();
      c.setConfig({ type: "custom:heatpump-optimizer-card" });
      c.hass = { states: inboxStates(), user, callService: async () => {} };
      c._onCardClick({});
      c.dialog.page = "advisor";
      c._render();
      return collect(c.shadowRoot).join("\n");
    };
    const adm = asUser({ is_admin: true }), non = asUser({ is_admin: false });
    check("admin gate: admin inbox rows carry assign, apply_dhw and try_degree buttons",
      ['assign', 'apply_dhw', 'try_degree'].every((a) => adm.includes(`data-act="${a}"`)));
    check("admin gate: non-admin inbox keeps its rows and try_degree but no admin action buttons",
      /class="fact-inbox-row/.test(non) && non.includes('data-act="try_degree"')
      && !['assign', 'apply_dhw', 'apply_valve'].some((a) => non.includes(`data-act="${a}"`)));
  }

  // #2257 item 8: the price of a degree is checked before it renders. The
  // owner's screenshot pair (2026-10-14) -- a degree cooler 140 cheaper and a
  // degree warmer 266 cheaper -- is not monotone, so neither figure renders and
  // no "costs ... more" sentence can carry a negative number.
  const tileStates = (down, up) => {
    const s = inboxStates();
    s[`${PFX}_optimization_score`].attributes.price_tiles = {
      target_minus_1: { overrides: { target_temp: 20 }, monthly_cost_delta: down, horizon_days: 30 },
      target_plus_1: { overrides: { target_temp: 22 }, monthly_cost_delta: up, horizon_days: 30 } };
    return s;
  };
  const degreeOf = (down, up) => {
    const h = mkInbox(tileStates(down, up)).html();
    const row = h.split('class="fact-inbox-row').find((r) => /data-act="try_degree"/.test(r)) || "";
    return { h, row };
  };
  const shot = degreeOf(-140, -266);
  check("the screenshot's pair (-140 cooler, -266 warmer) renders no money and no \"more\"",
    /Not shown yet: over the last 30 days/.test(shot.row) && /no estimate/.test(shot.row)
    && !/costs/.test(shot.row) && !/266|140/.test(shot.row), shot.row);
  // Monotone is the whole check (#2572 round 2): the held figure's cost is
  // linear in the target up to the thermostat's own discretisation. And
  // production samples the two tiles at different solves, so a pair a few
  // units apart either way is the estimator's, not a broken one.
  const apart = degreeOf(-77.64, 76.4);
  check("a pair production's rotation publishes, the warmer degree a unit under the saving, is shown",
    /≈ 78 SEK\/month/.test(apart.row) && /costs 76 SEK\/month more/.test(apart.row), apart.row);
  const rounded = degreeOf(-74.7, 74.4);
  check("a linear pair the two roundings open by one unit is shown",
    /≈ 75 SEK\/month/.test(rounded.row) && /costs 74 SEK\/month more/.test(rounded.row), rounded.row);
  const flatUp = degreeOf(-60, 0.3);
  check("a warmer degree that rounds to no cost is still in heating's order, so shown",
    /≈ 60 SEK\/month/.test(flatUp.row) && /costs 0 SEK\/month more/.test(flatUp.row), flatUp.row);
  const cheaper = degreeOf(-60, -3);
  check("a warmer degree that saves is out of heating's order, so not shown",
    /Not shown yet/.test(cheaper.row) && !/≈ 60/.test(cheaper.row), cheaper.row);
  const free = degreeOf(0, 0);
  check("a degree that saves nothing either way (no heating) is no row",
    !/data-act="try_degree"/.test(free.h));
  const cooler = degreeOf(12, 30);
  check("a degree cooler that costs more is not shown as a saving",
    /Not shown yet/.test(cooler.row) && !/≈ 12/.test(cooler.row), cooler.row);
  check("today's sensor ranking still follows on the page",
    /Sensors that would tighten the model/.test(page) || /already configured/.test(page));

  const tr = mkInbox(inboxStates());
  tr.c.hass.states = inboxStates();
  await press(tr.c, '[data-act="try_degree"]');
  check("Try in what-if seeds the what-if slider with the tile's target and simulates",
    tr.c.dialog.activePage() === "plan" && tr.c.whatIf.draft().comfort === 20
    && tr.calls.some((a) => a[1] === "simulate_plan"),
    `page=${tr.c.dialog.activePage()} comfort=${tr.c.whatIf.draft().comfort} calls=${JSON.stringify(tr.calls.map((a) => a[1]))}`);
  const noTiles = inboxStates();
  noTiles[`${PFX}_optimization_score`].attributes.price_tiles = {};
  const ntHtml = mkInbox(noTiles).html();
  check("without price tiles the degree row is offered as enable-to-see, not drawn",
    !/data-act="try_degree"/.test(ntHtml) && /Price of a degree/.test(ntHtml));

  // Survivors of round 1: the boundaries of each row.
  const gz = inboxStates();
  gz[`${PFX}_sensor_gap_advisor`].state = "0";
  check("a sensor gap worth nothing is no row",
    !/data-act="assign"/.test(mkInbox(gz).html()));
  const dz = inboxStates();
  dz[`${PFX}_dhw_setpoint_advisor`].state = "55";
  check("a hot-water setpoint already at the recommendation is no row",
    !/data-act="apply_dhw"/.test(mkInbox(dz).html()));
  const vz = inboxStates();
  vz[`${PFX}_valve_target_recommendation`].state = "21.4";
  vz[`${PFX}_valve_target_recommendation`].attributes.configured_target = 21;
  check("a valve 0.4 from its target is no row, 0.5 is",
    !/data-act="apply_valve"/.test(mkInbox(vz).html())
    && /data-act="apply_valve"/.test(mkInbox(inboxStates()).html()));
  const vr = inboxStates();
  vr[`${PFX}_valve_target_recommendation`].state = "21.74";
  const vrp = mkInbox(vr);
  await press(vrp.c, '[data-act="apply_valve"]');
  check("the valve target rounds to the nearest half degree",
    vrp.calls[0] && vrp.calls[0][2].manual_setpoint === 21.5, JSON.stringify(vrp.calls));
  const vh = inboxStates();
  vh[`${PFX}_valve_target_recommendation`].state = "35";
  const vhp = mkInbox(vh);
  await press(vhp.c, '[data-act="apply_valve"]');
  check("the valve target is clamped to 30 °C",
    vhp.calls[0] && vhp.calls[0][2].manual_setpoint === 30, JSON.stringify(vhp.calls));
  // R10-SCORES' carry to R10-UX-HEALTH: an attribute the backend published as
  // None is no reading, never a measured 0 (`Number(null)` is 0).
  const nr = inboxStates();
  nr[`${PFX}_dhw_setpoint_advisor`].attributes.recommended_setpoint = null;
  const nrp = mkInbox(nr);
  await press(nrp.c, '[data-act="apply_dhw"]');
  check("a null recommended setpoint writes the advisor's state, never 0",
    nrp.calls[0] && nrp.calls[0][2].dhw_setpoint === 48 && /55 → 48 °C/.test(nrp.html()), JSON.stringify(nrp.calls));
  const nc = inboxStates();
  nc[`${PFX}_dhw_setpoint_advisor`].attributes.current_setpoint = null;
  check("a null current hot-water setpoint is no row, not a move from 0",
    !/data-act="apply_dhw"/.test(mkInbox(nc).html()));
  const nv = inboxStates();
  nv[`${PFX}_valve_target_recommendation`].attributes.configured_target = null;
  check("a null configured valve target is no row, not a move from 0",
    !/data-act="apply_valve"/.test(mkInbox(nv).html()));
  const ns = restartStates({ current_scale: null });
  const nsRow = mkInbox(ns).html().split('class="fact-inbox-row').find((r) => /data-act="adopt_refit"/.test(r)) || "";
  check("a null current scale reads as a dash in the refit row, not 0.00",
    /—/.test(nsRow) && !/0\.00/.test(nsRow), nsRow.slice(0, 300));

  await press(c, '[data-act="assign"]');
  check("Assign sensor opens the setup picker for the gap's top slot",
    c.dialog.activePage() === "setup" && c.setup.pickerKey === "lower_floor_temp_entity",
    `page=${c.dialog.activePage()} picker=${c.setup.pickerKey}`);

  const v = mkInbox(inboxStates());
  await press(v.c, '[data-act="apply_valve"]');
  check("Apply on the valve target calls assign_entity with a manual setpoint",
    v.calls.length === 1 && v.calls[0][0] === "heatpump_optimizer"
    && v.calls[0][1] === "assign_entity"
    && JSON.stringify(v.calls[0][2]) === JSON.stringify({
      key: "mixing_valve_target_entity", entity_id: "", manual_setpoint: 21.5 }),
    JSON.stringify(v.calls));

  // Apply writes a manual setpoint, which only a valve with no target
  // entity holds: in any other mode the advice stays, the button does not.
  const am = inboxStates();
  am[`${PFX}_valve_target_recommendation`].attributes.mixing_valve_mode = "auto";
  const amHtml = mkInbox(am).html();
  check("a valve not in manual mode shows the advice without an Apply button",
    /Valve target 21\.5/.test(amHtml) && !/data-act="apply_valve"/.test(amHtml));

  const d = mkInbox(inboxStates());
  await press(d.c, '[data-act="apply_dhw"]');
  check("the hot-water row applies the recommended setpoint, not an interpolated one",
    d.c.dialog.activePage() === "advisor" && d.calls.length === 1
    && d.calls[0][1] === "apply_schedule"
    && d.calls[0][2].dhw_setpoint === 48
    && d.calls[0][2].dhw_setpoint !== 55, JSON.stringify(d.calls));

  check("off-by-default advisors are offered as enable-to-see rows",
    /data-act="open_options"/.test(page) && /wood/i.test(page) && /fuse/i.test(page)
    && /frequency/i.test(page));
  // #2257 item 7: no URL reaches an options-flow step, so each row names the
  // step its button's entry link leads to, and the button links this entry.
  check("each enable-to-see row names the options step that turns it on",
    /Wood-stove timing<span class="fact-sub">Configure → Heating system &amp; building → Heating system and heat storage/.test(page)
    && /Fuse size<span class="fact-sub">Configure → Savings, grid &amp; solar → Grid tariffs &amp; fuse protection → Grid peak tariff/.test(page)
    && /Compressor frequency<span class="fact-sub">Configure → Sensors &amp; heat pump → Power and solar sensors/.test(page));
  const ntStep = mkInbox(noTiles).html();
  check("the price-of-a-degree opt-in names Savings vs comfort",
    /Price of a degree<span class="fact-sub">Configure → Savings, grid &amp; solar → Savings vs comfort/.test(ntStep));
  {
    const o = mkInbox(inboxStates());
    o.c.hass.callWS = async (msg) => ({ entity_id: msg.entity_id, config_entry_id: "01JADVISORENTRY" });
    const pushed = [];
    ctx.history = { ...NAV.history, pushState: (_a, _b, path) => pushed.push(path) };
    try { await press(o.c, '[data-act="open_options"]'); } finally { ctx.history = NAV.history; }
    check("Open settings on an opt-in row links this entry's options, not the bare integration",
      pushed.length === 1 && pushed[0] === fn("haLink")("options", "01JADVISORENTRY"), JSON.stringify(pushed));
  }
  const readIds = Object.keys(inboxStates());
  check("the card never reads a disabled-by-default advisor",
    !readIds.some((id) => /wood_burn|compressor_frequency/.test(id))
    && !/_wood_burn_advisor|_compressor_frequency_advisor/.test(
      cardSrc.slice(cardSrc.indexOf("const ADVISOR_SUFFIXES"),
        cardSrc.indexOf("const ADVISOR_SUFFIXES") + 400)),
    "tests/entities.py refuses a card read of one");

  // States. Home Assistant hides extra attributes while an entity is
  // unavailable, so only "unknown" can say what it waits for.
  const w = inboxStates();
  w[`${PFX}_dhw_setpoint_advisor`] = { state: "unknown", attributes: { waiting_for: "first_dhw_cycle" } };
  const waitHtml = mkInbox(w).html();
  check("an advisor that is waiting shows its own reason",
    /first_dhw_cycle/.test(waitHtml.slice(waitHtml.indexOf('advisor-page"'))));
  const e = inboxStates();
  e[`${PFX}_valve_target_recommendation`] = { state: "unavailable", attributes: {} };
  const errHtml = mkInbox(e).html();
  check("an unavailable advisor says so without reading any attribute",
    /This advice is unavailable right now/.test(errHtml));
  const e2 = inboxStates();
  e2[`${PFX}_valve_target_recommendation`] = { state: "unknown", attributes: {} };
  check("an unknown advisor with nothing to wait for reads as unavailable",
    /This advice is unavailable right now/.test(mkInbox(e2).html()));
  const z = inboxStates();
  delete z[`${PFX}_sensor_gap_advisor`];
  delete z[`${PFX}_dhw_setpoint_advisor`];
  delete z[`${PFX}_valve_target_recommendation`];
  delete z[`${PFX}_optimization_score`];
  const emptyHtml = mkInbox(z).html();
  check("with nothing to do the inbox says the plan is already as cheap as settings allow",
    /Nothing to do: the plan is already as cheap as your settings allow/.test(emptyHtml)
    && !/data-act="assign"|data-act="apply_valve"|data-act="apply_dhw"/.test(emptyHtml));

  // The render signature follows the advisor sensors (their own list, not
  // HEADLINE_SUFFIXES): a gap that changes value must redraw the page.
  const sig1 = c._signature();
  const st2 = inboxStates();
  st2[`${PFX}_sensor_gap_advisor`] = { ...st2[`${PFX}_sensor_gap_advisor`], state: "90", last_updated: "t2" };
  c.hass = { states: st2, callService: async () => {} };
  check("the card's render signature includes the advisor sensors",
    c._signature() !== sig1 && /const ADVISOR_SUFFIXES/.test(cardSrc));

  const sv = mkInbox(inboxStates(), "sv-SE");
  check("the inbox speaks Swedish",
    /Värt att göra/.test(sv.html()));

  // R9-UX-9 (#1956): on an install with no power, energy or frequency
  // signal the backend lists the classes to add; the card names them and the
  // config key each would use, and the row can be dismissed.
  const fbGaps = [
    { class: "power", key: "heat_pump_power_entity" },
    { class: "energy", key: "heat_pump_energy_entity" },
    { class: "frequency", key: "compressor_freq_sensor" },
  ];
  const clearDismissals = () => {
    for (const k of Object.keys(store)) if (/dismiss/.test(k)) delete store[k];
  };
  clearDismissals();
  const fb = mkInbox(fbStates(fbGaps));
  const fbPage = fb.html().slice(fb.html().indexOf('advisor-page"'));
  check("an unmetered install gets a recommendation row naming all three sensor classes",
    /data-advice="feedback"/.test(fbPage)
    && /power/i.test(fbPage.slice(fbPage.indexOf('data-advice="feedback"')))
    && /energy/i.test(fbPage.slice(fbPage.indexOf('data-advice="feedback"')))
    && /frequency/i.test(fbPage.slice(fbPage.indexOf('data-advice="feedback"'))));
  const fbFlow = mkInbox(fbStates([...fbGaps, { class: "flow", key: "flow_meter_entity" }]));
  check("a flow class the backend adds renders with its label and key",
    /water mass flow \(flow_meter_entity\)/.test(fbFlow.html()));
  clearDismissals();
  check("the row cites the config key each class would use",
    /heat_pump_power_entity/.test(fbPage) && /heat_pump_energy_entity/.test(fbPage)
    && /compressor_freq_sensor/.test(fbPage));
  check("a metered install (empty list) shows no recommendation",
    !/data-advice="feedback"/.test(mkInbox(fbStates([])).html()));
  check("an older backend without the attribute shows no recommendation",
    !/data-advice="feedback"/.test(mkInbox(inboxStates()).html()));
  await press(fb.c, '[data-act="dismiss_feedback"]');
  check("dismissing removes the row and it stays gone on a fresh card",
    !/data-advice="feedback"/.test(fb.html())
    && !/data-advice="feedback"/.test(mkInbox(fbStates(fbGaps)).html()));
  clearDismissals();
  check("null control: with the dismissal cleared the row is back",
    /data-advice="feedback"/.test(mkInbox(fbStates(fbGaps)).html()));
  check("the recommendation speaks Swedish",
    /Lägg till en givare för värmepumpens effekt/.test(mkInbox(fbStates(fbGaps), "sv-SE").html()));
  clearDismissals();

  // R9-DIAG-2S (#1936): the drift alarm's two restart points, each advice
  // until its button is pressed.
  const rs = mkInbox(restartStates());
  const rsPage = rs.html().slice(rs.html().indexOf('advisor-page"'));
  check("a drift alarm offers the refit with its band, and the restore point",
    /Restart the heat-loss model at 1\.14 \(now 0\.67\)/.test(rsPage)
    && /3\.3 settled days \(180 intervals\)/.test(rsPage) && /±10 %/.test(rsPage)
    && /Nothing changes until you accept/.test(rsPage)
    && /Restore the model from 2026-03-01/.test(rsPage)
    && /data-act="adopt_refit"/.test(rsPage) && /data-act="restore_snapshot"/.test(rsPage));
  check("the restart rows carry no money, so they follow every priced row",
    ['data-act="try_degree"', 'data-act="apply_dhw"', 'data-act="assign"']
      .every((a) => rsPage.indexOf(a) > 0 && rsPage.indexOf(a) < rsPage.indexOf('data-act="adopt_refit"')),
    ['try_degree', 'apply_dhw', 'assign', 'adopt_refit']
      .map((a) => `${a}@${rsPage.indexOf(`data-act="${a}"`)}`).join(" "));
  check("rendering the recommendation calls no service", rs.calls.length === 0);
  await press(rs.c, '[data-act="adopt_refit"]');
  check("Adopt refit restores through restore_learned_snapshot with source refit",
    rs.calls.length === 1 && rs.calls[0][0] === "heatpump_optimizer"
    && rs.calls[0][1] === "restore_learned_snapshot"
    && JSON.stringify(rs.calls[0][2]) === JSON.stringify({ source: "refit" }),
    JSON.stringify(rs.calls));
  const rr = mkInbox(restartStates());
  await press(rr.c, '[data-act="restore_snapshot"]');
  check("Restore calls restore_learned_snapshot with no source (the snapshot)",
    rr.calls.length === 1 && rr.calls[0][1] === "restore_learned_snapshot"
    && JSON.stringify(rr.calls[0][2]) === "{}", JSON.stringify(rr.calls));
  const rw = mkInbox(restartStates({ refit: { scale: null, band_percent: 10, pairs: 40,
    settled_days: 1.25, required_days: 3, settled_since: null } })).html();
  check("a refit short of its settled days shows its progress and no button",
    /Heat-loss refit pending/.test(rw) && /needs 3 settled days of evidence; 1\.3 so far/.test(rw)
    && !/data-act="adopt_refit"/.test(rw) && /data-act="restore_snapshot"/.test(rw));
  const rq = mkInbox(restartStates({ drift_alarm: false, refit: null, restore: null })).html();
  check("with no drift alarm the restart advisor draws no row",
    !/heat-loss|Restore the model|data-act="adopt_refit"|data-act="restore_snapshot"/i.test(rq));
  const ru = restartStates();
  ru[`${PFX}_model_restart_advisor`] = { state: "unavailable", attributes: {} };
  const ruHtml = mkInbox(ru).html();
  check("an unavailable restart advisor says so and offers no restart",
    /This advice is unavailable right now/.test(ruHtml)
    && !/data-act="adopt_refit"|data-act="restore_snapshot"/.test(ruHtml));
  const rf = mkInbox(restartStates());
  rf.c.hass.callService = async () => { throw new Error("no refit"); };
  await press(rf.c, '[data-act="adopt_refit"]');
  const rfOut = rf.c.shadowRoot.querySelector(".setup-result");
  check("a refused adopt says why",
    rfOut && /Could not apply: no refit/.test(rfOut.textContent), rfOut && rfOut.textContent);
  const rsv = mkInbox(restartStates(), "sv-SE").html();
  check("the restart rows speak Swedish",
    /Starta om värmeförlustmodellen på 1\.14 \(nu 0\.67\)/.test(rsv)
    && /Godta omanpassning/.test(rsv) && /±10 %/.test(rsv) && /Återställ modellen från/.test(rsv));
}

// --- Scenario: the layout editor (v3.16.0, issue #40) ----------------------
//
// The editor's whole promise is that a drawing cannot claim physics the model
// does not run. Every edit is matched against the catalog the coordinator
// published for THIS configuration, and only a key -- never a free-form graph
// -- is ever saved. These checks are about that promise, not about pixels.
{
  const TEMP = ["sensor", "number", "input_number"];
  // A two-zone house with a throttling valve and no wood tank: exactly the
  // configuration where `valve_upper_direct_slab` and `single_tank_valve` are
  // both storable, so an edit can legitimately move between them.
  const EDGES = {
    no_valve: [["heat_pump", "buffer_tank"], ["buffer_tank", "upper_zone"],
      ["buffer_tank", "lower_zone"]],
    single_tank_valve: [["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"], ["mixing_valve", "upper_zone"],
      ["mixing_valve", "lower_zone"]],
    two_tank_4way: [["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"], ["wood_tank", "mixing_valve"],
      ["mixing_valve", "upper_zone"], ["mixing_valve", "lower_zone"]],
    valve_upper_direct_slab: [["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"], ["mixing_valve", "upper_zone"],
      ["buffer_tank", "lower_zone"]],
    slab_shunt: [["heat_pump", "buffer_tank"],
      ["buffer_tank", "mixing_valve"], ["mixing_valve", "upper_zone"],
      ["buffer_tank", "slab_shunt"], ["slab_shunt", "lower_zone"]],
  };
  // `valid` is what `topology_layout_valid` answers for a throttling valve,
  // two zones and no wood-tank probe.
  const CATALOG = [
    { key: "no_valve", label: "No mixing valve", description: "",
      requirement: "no throttling mixing valve configured",
      selectable: true, valid: false, edges: EDGES.no_valve },
    { key: "single_tank_valve", label: "One tank behind a valve",
      description: "", requirement: "a throttling mixing valve",
      selectable: true, valid: true, edges: EDGES.single_tank_valve },
    { key: "two_tank_4way", label: "Two tanks, one 4-way valve",
      description: "",
      requirement: "a throttling valve, two zones and a wood-tank top probe",
      selectable: true, valid: false, edges: EDGES.two_tank_4way },
    { key: "valve_upper_direct_slab",
      label: "Valve on the radiators, slab fed direct", description: "",
      requirement: "a throttling valve, two zones, and no wood-tank probe",
      selectable: true, valid: true, edges: EDGES.valve_upper_direct_slab },
    { key: "slab_shunt", label: "Separate slab shunt", description: "",
      requirement: "not selectable: no model variant exists yet",
      selectable: false, valid: false, edges: EDGES.slab_shunt },
  ];
  const mkTopo = (over) => ({
    two_zone: true, dhw: false, valve_mode: "manual",
    layout: "valve_upper_direct_slab", two_tank_modelled: false,
    buffer: { volume_l: 500, is_store: true, max_temp: 65 },
    wood: { present: false, volume_l: 0 },
    edges: EDGES.valve_upper_direct_slab.map((e) => [e[0], e[1]]),
    catalog: CATALOG, positions: {},
    slots: [
      { key: "indoor_temp_entity", label: "Indoor temperature",
        place: "upper_zone", entity: "sensor.livingroom", domains: TEMP },
      { key: "lower_floor_temp_entity", label: "Lower floor temperature",
        place: "lower_zone", entity: null, domains: TEMP },
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
        place: "buffer_tank", entity: "sensor.tank", domains: TEMP },
      { key: "mixing_valve_target_entity", label: "Valve target",
        place: "mixing_valve", entity: null, domains: TEMP },
      { key: "outdoor_temp_entity", label: "Outdoor temperature",
        place: "outdoor", entity: "sensor.outside", domains: TEMP },
      { key: "heat_pump_switch_entity", label: "Heat pump switch",
        place: "heat_pump", entity: null,
        domains: ["switch", "input_boolean", "climate"] },
    ],
    ...(over || {}),
  });
  const mkEditor = (over) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_SPACE].attributes.setup_topology = mkTopo(over);
    states["sensor.livingroom"] = {
      state: "21.3", attributes: { unit_of_measurement: "°C" } };
    states["sensor.tank"] = {
      state: "47.5", attributes: { unit_of_measurement: "°C" } };
    states["sensor.outside"] = { state: "3.0", attributes: {} };
    const c = build(states);
    c._onCardClick({});
    c.dialog.page = "setup";
    c._render();
    return c;
  };
  // The diagram as it stands now. An edit refreshes the canvas in place, so
  // the shadow root's own innerHTML is a snapshot from before it -- reading
  // the whole dump would happily assert against the drawing being replaced.
  const pageHtml = (card) => {
    const canvas = card.shadowRoot.querySelector(".setup-canvas");
    return (canvas && canvas.innerHTML) || collect(card.shadowRoot).join("\n");
  };
  const edgesOf = (card) =>
    (pageHtml(card).match(/data-edge="([^"]+)"/g) || [])
      .map((m) => m.slice(11, -1));
  const clickOn = (el) => (el._listeners.click || [])
    .map((f) => f({ stopPropagation() {}, preventDefault() {} }));
  // The DOM stub measures every element 900 px wide and the diagram's viewBox
  // is 720 units, so a viewBox unit is 1.25 px. Aiming at real box geometry
  // (from `_layoutBoxes`) rather than at guessed coordinates is what makes
  // these drags mean anything.
  const pxOf = (u) => (u * 900) / 720;
  const boxAt = (card, place) =>
    (card.layoutEditor.boxes || []).find((b) => b.place === place);
  const centre = (card, place) => {
    const b = boxAt(card, place);
    return { x: b.x + b.w / 2, y: b.y + b.h / 2 };
  };
  const ev = (pt, target) => ({
    clientX: pxOf(pt.x), clientY: pxOf(pt.y), target: target || {},
    stopPropagation() {}, preventDefault() {},
  });
  // Drag from one box's port and drop on another, the way a pointer does it.
  const connect = (card, from, to) => {
    const src = centre(card, from);
    const dst = centre(card, to);
    card.layoutEditor.onDown(ev(src, { dataset: { place: from, port: "right" } }));
    card.layoutEditor.onMove(ev({ x: (src.x + dst.x) / 2, y: (src.y + dst.y) / 2 }));
    card.layoutEditor.onUp(ev(dst));
  };

  {
    const c = mkEditor();
    const dump0 = collect(c.shadowRoot).join("\n");
    check("the setup page offers an Edit layout toggle",
      /class="layout-edit-toggle[^"]*"/.test(dump0) &&
      !/class="layout-port"/.test(dump0),
      "and draws no drag handles until it is pressed");
    check("admin gate: admin setup page has the tank bar and the layout toggle",
      /data-tank="dhw"/.test(dump0) && /class="layout-edit-toggle[" ]/.test(dump0));
    {
      const u = mkEditor();
      u.hass = { ...u.hass, user: { is_admin: false } };
      u._render();
      const d = collect(u.shadowRoot).join("\n");
      check("admin gate: non-admin setup page still draws the diagram but no tank bar or layout toggle",
        /setup-svg/.test(d) && !/data-tank=/.test(d) && !/class="layout-edit-toggle/.test(d));
      const hit0 = u.shadowRoot.querySelector(".setup-hit");
      if (hit0) (hit0._listeners.click || []).forEach((f) =>
        f({ stopPropagation() {}, currentTarget: hit0 }));
      u._render();
      check("admin gate: non-admin click on a sensor slot opens no picker",
        !!hit0 && !u.shadowRoot.querySelector(".setup-picker") && !u.shadowRoot.querySelector(".sp-save")
        && !u.setup.pickerKey);
    }
    const toggle = c.shadowRoot.querySelector(".layout-edit-toggle");
    clickOn(toggle);
    const dump = pageHtml(c);
    check("the editor draws a port on every box edge",
      (dump.match(/class="layout-port"/g) || []).length ===
        (c.layoutEditor.boxes || []).length * 4,
      `${(dump.match(/class="layout-port"/g) || []).length} ports for `
      + `${(c.layoutEditor.boxes || []).length} boxes`);
    // v4.3.0: the pipe ornament (endpoint dots, flow chevrons) is styled
    // away while editing -- it would sit right on the widened pipes that
    // are the editor's click targets. The stub computes no styles, so what
    // can be pinned is that the rule exists and is scoped as designed.
    check("pipe ornament is suppressed while the layout is being edited",
      /\.setup-svg\.editing \.setup-pipe-dot/.test(cardSrc) &&
      /\.setup-svg\.editing \.setup-flow \{ display: none; \}/.test(cardSrc),
      "dots and chevrons under the pointer would cover the editor's "
      + "click targets");
    const save = c.shadowRoot.querySelector(".layout-save");
    check("Save is offered but disabled until something is drawn",
      !!save && !!save.disabled,
      "an untouched editor would otherwise offer to write what is already "
      + "configured");
    check("and the editor says which layout is on screen",
      /Valve on the radiators, slab fed direct/
        .test(collect(c.shadowRoot).join("\n")),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
    // Editing takes the diagram over; a picker opening on top of a drag is
    // the interaction that made the whole page feel broken.
    const hit = c.shadowRoot.querySelector(".setup-hit");
    if (hit) (hit._listeners.click || []).forEach((f) =>
      f({ stopPropagation() {}, currentTarget: hit }));
    check("click-to-assign is off while the layout is being edited",
      !c.setup.pickerKey);
  }

  {
    // The edit this feature exists for: the slab is not fed straight from the
    // tank after all, it hangs off the valve like the radiators. That is
    // exactly `single_tank_valve`, and the editor has to recognise it.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    c.layoutEditor.onClick({ target: { dataset: { edge: "buffer_tank>lower_zone" } },
      stopPropagation() {} });
    check("clicking a pipe while editing removes it",
      !edgesOf(c).includes("buffer_tank>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    check("and a drawing that is no layout is rejected, with a reason",
      !c.layoutEditor.edit.match &&
      /No supported layout matches/.test(c.layoutEditor.edit.verdict) &&
      /Lower floor/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
    connect(c, "mixing_valve", "lower_zone");
    check("dragging a port onto another box proposes that connection",
      edgesOf(c).includes("mixing_valve>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    check("the finished drawing snaps to the layout it equals",
      !!c.layoutEditor.edit.match &&
      c.layoutEditor.edit.match.key === "single_tank_valve",
      `matched ${JSON.stringify(c.layoutEditor.edit.match)}`);
    const dump = pageHtml(c);
    check("a matched layout is highlighted and Save is enabled",
      /setup-pipe layout-match/.test(dump) &&
      !c.shadowRoot.querySelector(".layout-save").disabled &&
      /One tank behind a valve/.test(c.layoutEditor.edit.verdict));

    // (4) Only the key travels. A free-form graph is never stored, which is
    // what keeps the model from being asked to run physics nobody wrote.
    const calls = [];
    c._hass.callService = async (domain, service, data) => {
      calls.push([domain, service, data]);
    };
    await Promise.all(clickOn(c.shadowRoot.querySelector(".layout-save")));
    check("saving calls apply_topology with the matched key and positions",
      calls.length === 1 && calls[0][0] === "heatpump_optimizer" &&
      calls[0][1] === "apply_topology" &&
      calls[0][2].layout === "single_tank_valve" &&
      calls[0][2].positions && typeof calls[0][2].positions === "object" &&
      !("edges" in calls[0][2]),
      JSON.stringify(calls));
    check("and the editor closes once the write is away",
      c.layoutEditor.edit === null && /Saved/.test(c.setup.note || ""),
      `note was ${JSON.stringify(c.setup.note)}`);
  }

  {
    // A rejected write keeps the drawing: it is the user's work, and losing
    // it is not a way to say no.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    c.layoutEditor.onClick({ target: { dataset: { edge: "buffer_tank>lower_zone" } },
      stopPropagation() {} });
    connect(c, "mixing_valve", "lower_zone");
    c._hass.callService = async () => {
      throw new Error("that layout needs a wood-tank top probe");
    };
    await Promise.all(clickOn(c.shadowRoot.querySelector(".layout-save")));
    check("a rejected layout write is reported, not swallowed",
      /Could not save the layout/.test(c.setup.note || "") &&
      /wood-tank top probe/.test(c.setup.note || ""),
      `note was ${JSON.stringify(c.setup.note)}`);
    check("and the editor stays open with the drawing intact",
      c.layoutEditor.editing() &&
      c.layoutEditor.edit.edges.some((e) => e[1] === "lower_zone" &&
        e[0] === "mixing_valve"));
  }

  {
    // (3) An edit that is no layout at all: drawn, but drawn as rejected.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    connect(c, "heat_pump", "upper_zone");
    const dump = pageHtml(c);
    check("an unsupported drawing names the nearest layout and what differs",
      !c.layoutEditor.edit.match &&
      /No supported layout matches/.test(c.layoutEditor.edit.verdict) &&
      /Closest: Valve on the radiators, slab fed direct/
        .test(c.layoutEditor.edit.verdict) &&
      /Heat pump → Upper floor/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
    check("the offending pipe is drawn as rejected, and Save stays disabled",
      /setup-pipe invalid" data-edge="heat_pump>upper_zone"/.test(dump) &&
      !!c.shadowRoot.querySelector(".layout-save").disabled,
      `edges drawn: ${edgesOf(c).join(", ")}`);
    const verdictEl = c.shadowRoot.querySelector(".layout-verdict");
    check("and the page says so, not just the console",
      !!verdictEl && /No supported layout matches/.test(verdictEl.textContent));

    // A drawing that IS a known layout this configuration cannot run gets the
    // requirement instead: nothing is mis-drawn, the house is just not that.
    c.layoutEditor.edit.edges = EDGES.two_tank_4way.map((e) => [e[0], e[1]]);
    c.layoutEditor.evaluate();
    check("a layout the configuration cannot run explains what it needs",
      !c.layoutEditor.edit.match &&
      /Two tanks, one 4-way valve/.test(c.layoutEditor.edit.verdict) &&
      /wood-tank top probe/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
    c.layoutEditor.edit.edges = EDGES.slab_shunt.map((e) => [e[0], e[1]]);
    c.layoutEditor.evaluate();
    check("and a known-but-unmodelled layout says it is not selectable",
      !c.layoutEditor.edit.match &&
      /Separate slab shunt/.test(c.layoutEditor.edit.verdict) &&
      /no model variant exists yet/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
  }

  {
    // #40 feedback, item 5: a catalog from before the `requirement` field
    // existed must not render "needs undefined" — the message shown at the
    // exact moment the user needs to know what to configure.
    const bare = CATALOG.map((e) => {
      const copy = { ...e };
      delete copy.requirement;
      return copy;
    });
    const c = mkEditor({ catalog: bare });
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    c.layoutEditor.edit.edges = EDGES.two_tank_4way.map((e) => [e[0], e[1]]);
    c.layoutEditor.evaluate();
    check("a catalog without requirement text degrades, never 'undefined'",
      !c.layoutEditor.edit.match &&
      /Two tanks, one 4-way valve/.test(c.layoutEditor.edit.verdict) &&
      !/undefined/.test(c.layoutEditor.edit.verdict) &&
      /cannot store/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
    c.layoutEditor.edit.edges = EDGES.slab_shunt.map((e) => [e[0], e[1]]);
    c.layoutEditor.evaluate();
    check("and the unmodelled layout degrades the same way",
      !/undefined/.test(c.layoutEditor.edit.verdict) &&
      /not modelled yet/.test(c.layoutEditor.edit.verdict),
      `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
  }

  {
    // (4b) D4-s1-01: removing a pipe is a click on it. So while editing,
    // each pipe owes the pointer floor (24 px, 44 under touch) at the width
    // the diagram lands in: a phone's 375 px here, where its 3.5-unit stroke
    // is under 2 px. The band is an invisible twin on the same path,
    // naming its pipe by `data-hit-edge`; the visible path keeps `data-edge`
    // (the drawn topology) and the keyboard stop. A click on the twin
    // removes its pipe, through the same handler a click on the pipe takes.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    const topo = c.plan.attrRaw("setup_topology", null);
    const svgEl = c.shadowRoot.querySelector(".setup-svg");
    const W = fn("SETUP_W");
    const bandsAt = (widthPx, coarse) => {
      svgEl.getBoundingClientRect = () => ({ width: widthPx, height: 0, left: 0, top: 0 });
      coarseTouch.on = coarse;
      try {
        const { html } = c.setup.svg(topo, { editing: true, edit: c.layoutEditor.edit });
        const pipes = [...html.matchAll(/<path class="setup-pipe[^"]*" data-edge="([^"]+)"/g)].map((m) => m[1]);
        const hits = [...html.matchAll(/<path class="layout-pipe-hit" data-hit-edge="([^"]+)"[^>]*stroke-width="([\d.]+)"/g)]
          .map((m) => ({ edge: m[1], px: (Number(m[2]) * widthPx) / W }));
        return { pipes, hits };
      } finally { coarseTouch.on = false; }
    };
    for (const [coarse, floor] of [[false, 24], [true, 44]]) {
      const { pipes, hits } = bandsAt(375, coarse);
      const short = hits.filter((h) => h.px < floor - 0.01);
      check(`a pipe in the layout editor takes the pointer across ${floor} px at 375 px (${coarse ? "touch" : "mouse"}, D4-s1-01)`,
        pipes.length > 0 && hits.length === pipes.length &&
          [...hits].map((h) => h.edge).sort().join() === [...pipes].sort().join() && short.length === 0,
        `${pipes.length} pipes, ${hits.length} hit twins; under: ${short.map((h) => `${h.edge} ${h.px.toFixed(1)}`).join(", ")}`);
    }
    svgEl.getBoundingClientRect = () => ({ width: 0, height: 0, left: 0, top: 0 });
    const unlaid = c.setup.svg(topo, { editing: true, edit: c.layoutEditor.edit }).html;
    const unlaidW = [...unlaid.matchAll(/class="layout-pipe-hit" data-hit-edge="[^"]+"[^>]*stroke-width="([\d.]+)"/g)].map((m) => m[1]);
    check("before the diagram is laid out the twin is drawn at the pipe's own 3.5-unit stroke",
      unlaidW.length > 0 && unlaidW.every((w) => w === "3.5"), unlaidW.join(", "));
    const idle = c.setup.svg(topo, { editing: false, edit: null }).html;
    check("outside editing no pipe draws a hit twin",
      !/layout-pipe-hit/.test(idle) && /data-edge=/.test(idle));
    const drawn = bandsAt(375, false);
    const edge = (drawn.hits[0] || { edge: drawn.pipes[0] }).edge;
    c.layoutEditor.onClick({ target: { dataset: { hitEdge: edge } }, stopPropagation() {} });
    check("a click on a pipe's hit twin removes that pipe",
      !edgesOf(c).includes(edge), `edges drawn: ${edgesOf(c).join(", ")}`);
  }

  {
    // (5) The recorded trap: `_maybeRender` rebuilds the shadow root on the
    // coordinator's schedule, and an editor living in local state would be
    // wiped out mid-drawing every few minutes.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    c.layoutEditor.onClick({ target: { dataset: { edge: "buffer_tank>lower_zone" } },
      stopPropagation() {} });
    connect(c, "mixing_valve", "lower_zone");
    c._sig = null;
    c._maybeRender(true);
    const dump = pageHtml(c);
    check("the layout editor survives a plan refresh",
      c.layoutEditor.editing() && /class="layout-port"/.test(dump) &&
      edgesOf(c).includes("mixing_valve>lower_zone") &&
      !edgesOf(c).includes("buffer_tank>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    check("and so does the match it had made",
      !!c.layoutEditor.edit.match &&
      c.layoutEditor.edit.match.key === "single_tank_valve" &&
      !c.shadowRoot.querySelector(".layout-save").disabled);
    // Cancel discards: nothing was written, so the working set must not
    // outlive the editor.
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    check("closing the editor discards the drawing",
      c.layoutEditor.edit === null &&
      edgesOf(c).includes("buffer_tank>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
  }

  {
    // (6) Cosmetic positions come from the coordinator and move a box; the
    // drawing grows to fit rather than clipping it.
    const plain = mkEditor();
    const plainBox = boxAt(plain, "heat_pump");
    const moved = mkEditor({ positions: { heat_pump: [430, 360] } });
    const movedBox = boxAt(moved, "heat_pump");
    check("a published position moves the box it names",
      movedBox.x === 430 && movedBox.y === 360 &&
      (plainBox.x !== 430 || plainBox.y !== 360),
      `default ${plainBox.x},${plainBox.y} -> ${movedBox.x},${movedBox.y}`);
    const dump = pageHtml(moved);
    check("and the drawing is written at that position",
      /<rect class="setup-box" x="430" y="360"/.test(dump));
    const height = (html) => {
      const m = /viewBox="0 0 720 (\d+)"/.exec(html);
      return m ? Number(m[1]) : 0;
    };
    check("the diagram grows so the moved box is not clipped",
      height(dump) >= 360 + movedBox.h,
      `viewBox height ${height(dump)} for a box ending at `
      + `${360 + movedBox.h}`);
    // Out of the viewBox is out of reach: a position that would park a box
    // off the page is clamped back onto it.
    const wild = mkEditor({ positions: { heat_pump: [9999, -50] } });
    const wildBox = boxAt(wild, "heat_pump");
    check("an impossible position is clamped onto the drawing",
      wildBox.x === 720 - wildBox.w && wildBox.y === 0,
      `clamped to ${wildBox.x},${wildBox.y}`);

    // Dragging a box records a position and nothing else: a box that moved
    // must not change which layout the drawing is.
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    const before = c.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join();
    const from = centre(c, "buffer_tank");
    c.layoutEditor.onDown(ev(from, { dataset: {} }));
    c.layoutEditor.onMove(ev({ x: from.x + 30, y: from.y + 40 }));
    c.layoutEditor.onUp(ev({ x: from.x + 30, y: from.y + 40 }));
    const at = c.layoutEditor.edit.positions.buffer_tank;
    check("dragging a box records its position and leaves the pipes alone",
      Array.isArray(at) && at.length === 2 &&
      c.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join() === before,
      `position ${JSON.stringify(at)}`);
    check("and a moved box is still the layout it was, now saveable",
      !!c.layoutEditor.edit.match &&
      c.layoutEditor.edit.match.key === "valve_upper_direct_slab" &&
      !c.shadowRoot.querySelector(".layout-save").disabled);
    // The click a drag owes is swallowed by whatever it ended over (a slot
    // row stops it before the diagram sees it). So the next gesture must
    // clear the debt rather than spend it on the user's next real click.
    c.layoutEditor.onDown(ev({ x: 4, y: 4 }, { dataset: {} }));
    c.layoutEditor.onClick({
      target: { dataset: { edge: "buffer_tank>lower_zone" } },
      stopPropagation() {} });
    check("a click after a drag is not silently eaten",
      !edgesOf(c).includes("buffer_tank>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
  }

  // D4-s1-04: the layout editor has no keyboard route -- removing a pipe,
  // drawing a pipe and moving a box are all pointer-only. Every check here
  // drives the route through `canvas.dispatchEvent`, the same
  // `canvas.addEventListener("keydown", this.onKeyDown)` wiring a real
  // keydown on a focused box or pipe would use. Calling `onKeyDown`
  // directly (as this block did before the fix review) pins none of that
  // wiring. With the listener never attached, these checks would still pass.
  {
    const c = mkEditor();
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    const canvas = c.shadowRoot.querySelector(".setup-canvas");

    const keyOn = (target, key) => {
      let prevented = false;
      canvas.dispatchEvent({
        type: "keydown", key, target,
        preventDefault() { prevented = true; },
        stopPropagation() {},
      });
      return prevented;
    };
    const boxEl = (place) => ({
      dataset: { place }, classList: { contains: (c) => c === "setup-box" },
    });
    const pipeEl = (edge) => ({ dataset: { edge } });

    // Removing a pipe: Enter and Delete on a focused pipe both do what a
    // click on it already does.
    check("Enter on a focused pipe removes it, like a click would",
      keyOn(pipeEl("buffer_tank>lower_zone"), "Enter") &&
      !edgesOf(c).includes("buffer_tank>lower_zone"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    check("Delete on a focused pipe removes it too",
      keyOn(pipeEl("buffer_tank>mixing_valve"), "Delete") &&
      !edgesOf(c).includes("buffer_tank>mixing_valve"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    check("a key that is not Enter/Space/Delete/Backspace leaves a pipe alone",
      !keyOn(pipeEl("heat_pump>buffer_tank"), "a") &&
      edgesOf(c).includes("heat_pump>buffer_tank"));

    // Moving a box: the arrow keys nudge it, cosmetic only -- the edges (and
    // therefore the matched layout) are untouched, same contract as a drag.
    const before = c.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join();
    const box = boxAt(c, "heat_pump");
    const startX = box.x;
    const startY = box.y;
    keyOn(boxEl("heat_pump"), "ArrowRight");
    keyOn(boxEl("heat_pump"), "ArrowDown");
    const moved = c.layoutEditor.edit.positions.heat_pump;
    check("arrow keys move a focused box, cosmetic only",
      Array.isArray(moved) && moved[0] > startX && moved[1] > startY &&
      c.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join() === before,
      `position ${JSON.stringify(moved)}`);
    check("ArrowLeft/Up move it back the other way",
      (keyOn(boxEl("heat_pump"), "ArrowLeft"),
        keyOn(boxEl("heat_pump"), "ArrowUp"),
        c.layoutEditor.edit.positions.heat_pump[0] < moved[0] &&
        c.layoutEditor.edit.positions.heat_pump[1] < moved[1]));

    // Drawing a pipe: Enter arms the box as the connection's source, Enter
    // on a different box completes it -- the keyboard twin of dragging a
    // port onto another box. Arming also swaps the armed box's aria-label
    // to name the pending connection, the review's fourth pin: nothing
    // before this checked the label actually changes.
    const before2 = edgesOf(c);
    keyOn(boxEl("outdoor"), "Enter");
    check("Enter on a box arms it as a pending keyboard connection",
      c.layoutEditor.edit.kbConnectFrom === "outdoor" &&
      edgesOf(c).join() === before2.join(),
      "arming must not draw anything by itself");
    // `LayoutEditor.boxes` is the drag-positions array (place/x/y/w/h/col),
    // not the render-time box list with titles, so the exact interpolated
    // label isn't available here. Checking the template's own static
    // suffix (everything after "{label}") is enough to pin the switch
    // without hard-coding which box carries which title.
    const moveSuffix = fn("L")("setup.box_move_aria")
      .slice(fn("L")("setup.box_move_aria").indexOf("{label}") + 7);
    const connectSuffix = fn("L")("setup.box_connect_from_aria")
      .slice(fn("L")("setup.box_connect_from_aria").indexOf("{label}") + 7);
    const outdoorAria = (pageHtml(c).match(
      /data-place="outdoor"[^>]*aria-label="([^"]*)"/) || [])[1] || "";
    check("the armed box's aria-label switches to the connecting state",
      outdoorAria.endsWith(connectSuffix) && !outdoorAria.endsWith(moveSuffix),
      `aria-label="${outdoorAria}"`);
    keyOn(boxEl("lower_zone"), "Enter");
    check("Enter on a second box completes the connection",
      edgesOf(c).includes("outdoor>lower_zone") &&
      c.layoutEditor.edit.kbConnectFrom === null,
      `edges drawn: ${edgesOf(c).join(", ")}`);

    // Arming the same box twice cancels, the keyboard's answer to releasing
    // a drag over empty space -- and must not fall through to `addEdge`,
    // which does not itself refuse a self-loop (`[p, p]`).
    const before2b = edgesOf(c);
    keyOn(boxEl("mixing_valve"), "Enter");
    keyOn(boxEl("mixing_valve"), "Enter");
    check("pressing Enter on the armed box again cancels the connection",
      c.layoutEditor.edit.kbConnectFrom === null &&
      edgesOf(c).join() === before2b.join() &&
      !edgesOf(c).includes("mixing_valve>mixing_valve"),
      `edges drawn: ${edgesOf(c).join(", ")}`);

    // Escape cancels an armed connection without touching the drawing.
    const before3 = edgesOf(c);
    keyOn(boxEl("buffer_tank"), "Enter");
    keyOn(boxEl("buffer_tank"), "Escape");
    check("Escape cancels a pending keyboard connection",
      c.layoutEditor.edit.kbConnectFrom === null &&
      edgesOf(c).join() === before3.join());

    const root = c.shadowRoot;
    const focusable = root.querySelector('[data-place="heat_pump"]');
    check("the layout editor draws its boxes as focusable while editing",
      !!focusable && focusable.getAttribute("tabindex") === "0" &&
      focusable.getAttribute("role") === "button",
      "D4-s1-04's keyboard route needs a stop to land on");
    // A pipe's `data-edge` value itself contains a literal ">" (the stub's
    // tag matcher has no notion of quotes, so it cannot be asked for by
    // querySelector; the same reason `edgesOf` above reads pipes out of
    // the raw markup instead). So this reads the raw markup too.
    check("and its pipes the same way",
      new RegExp(
        'class="setup-pipe[^"]*" data-edge="mixing_valve>upper_zone"' +
        '\\s+tabindex="0" role="button" aria-label="[^"]*"'
      ).test(pageHtml(c)));

    // Focus is preserved across the redraw a move or a connect causes -- the
    // drag's own listeners survive the same `refresh()`, and the keyboard
    // route must not drop the ring it just earned. Driven for real (`.focus()`
    // on the actual queried element, re-querying after the redraw), the
    // review's third pin: asserting only that the box still moved, as this
    // block did before, never exercises `refresh()`'s refocus at all.
    const before4 = root.querySelector('[data-place="lower_zone"]');
    before4.focus();
    check("the box to be moved holds focus before the redraw",
      root.activeElement === before4);
    keyOn(before4, "ArrowRight");
    const after4 = root.querySelector('[data-place="lower_zone"]');
    check("and the redrawn box (a new element after refresh()'s innerHTML swap) holds it after",
      after4 !== before4 && root.activeElement === after4,
      `activeElement is ${root.activeElement === after4 ? "the redrawn box" :
        root.activeElement === before4 ? "the stale, destroyed box" : "something else"}`);
  }

  {
    // v4.3.0: what the drawing claims about the coil follows the editor
    // live. The wood>DHW pipe IS the claim, so removing it must take the pipe
    // off the tank at once, and re-drawing it must bring it back -- otherwise
    // the editor shows a heat exchanger the drawing just deleted.
    const c = mkEditor({
      dhw: true, dhw_wood_coil: true,
      wood: { present: true, volume_l: 300 },
      edges: EDGES.valve_upper_direct_slab
        .concat([["wood_tank", "dhw_tank"]]).map((e) => [e[0], e[1]]),
    });
    const coilPipe = () => /data-edge="wood_tank>dhw_tank"/.test(pageHtml(c));
    check("the coil is drawn as the wood tank's own pipe",
      coilPipe(), "the drawn wood>DHW edge is the coil's existence condition");
    clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
    c.layoutEditor.removeEdge("wood_tank>dhw_tank");
    check("removing the wood>DHW pipe removes it from the drawing at once",
      !coilPipe() && !edgesOf(c).includes("wood_tank>dhw_tank"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
    connect(c, "wood_tank", "dhw_tank");
    check("and drawing the pipe again brings it back",
      coilPipe() && edgesOf(c).includes("wood_tank>dhw_tank"),
      `edges drawn: ${edgesOf(c).join(", ")}`);
  }

  // --- Undo: back to the layout in force, without leaving the editor ------
  //
  // The owner's ask: a rearrangement that turned out wrong should be
  // undoable in place. Cancel already throws the drawing away, but it closes
  // the editor too, so starting over meant reopening it. Undo restores the
  // layout the editor opened on -- pipes AND box positions -- and stays.
  {
    const undoBtn = (card) => card.shadowRoot.querySelector(".layout-undo");
    // A native <button> is activated by Enter and Space by the browser
    // itself, which synthesises a click on it; a <div role="button"> is not.
    // So the keyboard question is answered by what the control IS, plus the
    // click path actually running -- which is what those keys deliver.
    const pressKey = (el, key) => {
      if (!el || el.tagName !== "BUTTON" || el.disabled) return [];
      if (key !== "Enter" && key !== " ") return [];
      return clickOn(el);
    };
    const posOf = (card) => JSON.stringify(card.layoutEditor.edit.positions);
    const edgeNames = (card) =>
      card.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join();
    const PUBLISHED = EDGES.valve_upper_direct_slab
      .map((e) => `${e[0]}>${e[1]}`).join();

    {
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      check("Undo is offered but disabled on a freshly opened editor",
        !!undoBtn(c) && !!undoBtn(c).disabled,
        "an untouched drawing already IS the layout in use, so there is "
        + "nothing to take back");
      check("and it says what it does, for a screen reader and on hover",
        /class="layout-undo"[\s\S]*?aria-label="[^"]*layout in use/
          .test(collect(c.shadowRoot).join("\n")) &&
        /class="layout-undo"[\s\S]*?title="[^"]*layout in use/
          .test(collect(c.shadowRoot).join("\n")));
      check("the Undo label goes through the translation layer, both ways",
        /"setup\.undo_layout": "Undo"/.test(cardSrc) &&
        /"setup\.undo_layout": "Ångra"/.test(cardSrc) &&
        (cardSrc.match(/"setup\.undo_layout_aria":/g) || []).length === Object.keys(fn("STRINGS")).length,
        "a hard-coded English string is a string the Swedish card keeps");

      // One drag and one new pipe: both halves of the working set moved.
      const from = centre(c, "buffer_tank");
      c.layoutEditor.onDown(ev(from, { dataset: {} }));
      c.layoutEditor.onMove(ev({ x: from.x + 30, y: from.y + 40 }));
      c.layoutEditor.onUp(ev({ x: from.x + 30, y: from.y + 40 }));
      connect(c, "heat_pump", "upper_zone");
      check("Undo lights up as soon as something is changed",
        !undoBtn(c).disabled && c.layoutEditor.edit.dirty &&
        posOf(c) !== "{}" && edgeNames(c) !== PUBLISHED,
        `edges ${edgeNames(c)}, positions ${posOf(c)}`);

      clickOn(undoBtn(c));
      check("Undo restores the pipes and the box positions it opened with",
        edgeNames(c) === PUBLISHED && posOf(c) === "{}",
        `edges ${edgeNames(c)}, positions ${posOf(c)}`);
      check("and re-derives the verdict for the restored drawing",
        !!c.layoutEditor.edit.match &&
        c.layoutEditor.edit.match.key === "valve_upper_direct_slab" &&
        /Valve on the radiators, slab fed direct/
          .test(c.layoutEditor.edit.verdict) &&
        /Valve on the radiators, slab fed direct/.test(
          (c.shadowRoot.querySelector(".layout-verdict") || {}).textContent
          || ""),
        `verdict was ${JSON.stringify(c.layoutEditor.edit.verdict)}`);
      check("the editor stays open, unlike Cancel",
        c.layoutEditor.editing() && /class="layout-port"/.test(pageHtml(c)),
        "Undo is the way to start over without reopening the editor");
      check("and Undo goes dark again, with nothing left to take back",
        !c.layoutEditor.edit.dirty && !!undoBtn(c).disabled &&
        !!c.shadowRoot.querySelector(".layout-save").disabled,
        "an editor back at its starting point has nothing to save either");
      check("no drag survives the restore",
        c.layoutEditor.edit.drag === null && !c.layoutEditor.edit.suppressClick,
        "a pointerup still owed would land an edge against a drawing that "
        + "no longer exists");

      // The baseline is a deep copy, so touching the working set cannot
      // reach into the layout Undo owes on the NEXT press.
      c.layoutEditor.edit.positions.buffer_tank = [1, 2];
      c.layoutEditor.edit.edges.push(["heat_pump", "upper_zone"]);
      check("the baseline is a copy the working set cannot corrupt",
        JSON.stringify(c.layoutEditor.edit.baseline.positions) === "{}" &&
        c.layoutEditor.edit.baseline.edges.map((e) => `${e[0]}>${e[1]}`).join()
          === PUBLISHED,
        JSON.stringify(c.layoutEditor.edit.baseline));
    }

    {
      // Only a drag: the positions half must come back on its own, and it
      // has to come back to the PUBLISHED position, not to the origin.
      const c = mkEditor({ positions: { heat_pump: [430, 360] } });
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      const from = centre(c, "heat_pump");
      c.layoutEditor.onDown(ev(from, { dataset: {} }));
      c.layoutEditor.onMove(ev({ x: from.x + 40, y: from.y + 20 }));
      c.layoutEditor.onUp(ev({ x: from.x + 40, y: from.y + 20 }));
      const moved = JSON.stringify(c.layoutEditor.edit.positions.heat_pump);
      clickOn(undoBtn(c));
      check("Undo after a drag alone puts the box back where it was",
        JSON.stringify(c.layoutEditor.edit.positions.heat_pump) === "[430,360]" &&
        moved !== "[430,360]" && boxAt(c, "heat_pump").x === 430 &&
        boxAt(c, "heat_pump").y === 360,
        `moved to ${moved}, restored to `
        + JSON.stringify(c.layoutEditor.edit.positions.heat_pump));
      check("and the pipes it never touched are still the published ones",
        edgeNames(c) === PUBLISHED, `edges ${edgeNames(c)}`);
    }

    {
      // Only an edge change: the pipes half must come back on its own.
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      c.layoutEditor.onClick({
        target: { dataset: { edge: "buffer_tank>lower_zone" } },
        stopPropagation() {} });
      connect(c, "mixing_valve", "lower_zone");
      check("a rearranged drawing is a different layout before Undo",
        c.layoutEditor.edit.match.key === "single_tank_valve");
      clickOn(undoBtn(c));
      check("Undo after pipe edits alone restores the published pipe set",
        edgeNames(c) === PUBLISHED &&
        edgesOf(c).includes("buffer_tank>lower_zone") &&
        !edgesOf(c).includes("mixing_valve>lower_zone"),
        `edges drawn: ${edgesOf(c).join(", ")}`);

      // Nothing stale left behind: the editor still works exactly as it did
      // before the Undo, all the way through a real write.
      c.layoutEditor.onClick({
        target: { dataset: { edge: "buffer_tank>lower_zone" } },
        stopPropagation() {} });
      connect(c, "mixing_valve", "lower_zone");
      const calls = [];
      c._hass.callService = async (domain, service, data) => {
        calls.push([domain, service, data]);
      };
      await Promise.all(clickOn(c.shadowRoot.querySelector(".layout-save")));
      check("Save still works normally after an Undo",
        calls.length === 1 && calls[0][1] === "apply_topology" &&
        calls[0][2].layout === "single_tank_valve" && c.layoutEditor.edit === null,
        JSON.stringify(calls));
    }

    {
      // Keyboard parity with the buttons beside it.
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      check("a disabled Undo does nothing on Enter",
        pressKey(undoBtn(c), "Enter").length === 0 &&
        undoBtn(c).tagName === "BUTTON" &&
        undoBtn(c).getAttribute("type") === "button" &&
        !/class="layout-undo"[^>]*tabindex/.test(collect(c.shadowRoot).join("")),
        "a real button is in the tab order and activated by the browser; "
        + "nothing here may take it back out");
      connect(c, "heat_pump", "upper_zone");
      pressKey(undoBtn(c), "Enter");
      check("Enter on Undo restores the layout, from the keyboard alone",
        edgeNames(c) === PUBLISHED && c.layoutEditor.editing());
      connect(c, "heat_pump", "upper_zone");
      pressKey(undoBtn(c), " ");
      check("and so does Space",
        edgeNames(c) === PUBLISHED && c.layoutEditor.editing());
      check("the bar's buttons ring themselves with :focus-visible, no more",
        /\.layout-bar button:focus-visible \{\s*outline: 2px solid/
          .test(cardSrc),
        "the shared rule covers Undo; an SVG-style outline is what clipped "
        + "the setup rows' ring");
    }

    {
      // The path Undo must NOT have changed: Cancel still closes, and still
      // leaves the published layout on screen.
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      connect(c, "heat_pump", "upper_zone");
      clickOn(undoBtn(c));
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      check("Cancel still closes the editor, Undo or no Undo",
        c.layoutEditor.edit === null && !c.layoutEditor.editing() &&
        !/class="layout-port"/.test(pageHtml(c)) &&
        edgesOf(c).includes("buffer_tank>lower_zone"),
        `edges drawn: ${edgesOf(c).join(", ")}`);
    }
  }

  // --- Tidy up: exhaustive in-column reorder (#403) -----------------------
  {
    const layoutCost = fn("layoutCost");
    const layoutArrange = fn("layoutArrange");
    const W_PIPE = fn("LAYOUT_W_PIPE");
    const W_TANK = fn("LAYOUT_W_TANK");
    const tidyBtn = (card) => card.shadowRoot.querySelector(".layout-tidy");
    const pileBox = (card, place, dx, dy) => {
      const from = centre(card, place);
      card.layoutEditor.onDown(ev(from, { dataset: {} }));
      card.layoutEditor.onMove(ev({ x: from.x + dx, y: from.y + dy }));
      card.layoutEditor.onUp(ev({ x: from.x + dx, y: from.y + dy }));
    };
    const costNow = (card) =>
      layoutCost(card.layoutEditor.boxes, card.layoutEditor.edit.edges);
    const overlap = (card) => {
      const bs = card.layoutEditor.boxes || [];
      for (let i = 0; i < bs.length; i++) {
        for (let j = i + 1; j < bs.length; j++) {
          const a = bs[i];
          const b = bs[j];
          if (
            a.x < b.x + b.w && a.x + a.w > b.x &&
            a.y < b.y + b.h && a.y + a.h > b.y
          ) {
            return true;
          }
        }
      }
      return false;
    };

    check("a pipe over a tank outranks two pipes crossing",
      W_TANK > 2 * W_PIPE,
      `w_tank=${W_TANK} w_pipe=${W_PIPE}`);

    {
      const outdoor = { place: "outdoor", x: 16, y: 16, w: 200, h: 83, col: 0 };
      const hp = { place: "heat_pump", x: 16, y: 113, w: 200, h: 32, col: 0 };
      const valve = { place: "mixing_valve", x: 260, y: 16, w: 200, h: 32, col: 1 };
      const buffer = { place: "buffer_tank", x: 260, y: 62, w: 200, h: 66, col: 1 };
      const upper = { place: "upper_zone", x: 504, y: 16, w: 200, h: 66, col: 2 };
      const lower = { place: "lower_zone", x: 504, y: 96, w: 200, h: 49, col: 2 };
      const edges = [
        ["heat_pump", "buffer_tank"], ["buffer_tank", "mixing_valve"],
        ["mixing_valve", "upper_zone"], ["mixing_valve", "lower_zone"],
        ["buffer_tank", "lower_zone"],
      ];
      const neat = [outdoor, hp, valve, buffer, upper, lower];
      const piled = [
        outdoor, hp,
        { ...buffer, x: 260, y: 16 },
        { ...valve, x: 260, y: 62 },
        upper, lower,
      ];
      const neatCost = layoutCost(neat, edges);
      const piledCost = layoutCost(piled, edges);
      check("layoutCost scores a tangled column stack above the neat default",
        piledCost > neatCost + W_PIPE,
        `neat=${neatCost} piled=${piledCost}`);
    }

    {
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      check("Tidy up is offered while the layout editor is open",
        !!tidyBtn(c) && /Tidy up/.test(tidyBtn(c).textContent));
      const beforeCost = costNow(c);
      pileBox(c, "buffer_tank", 50, 40);
      pileBox(c, "mixing_valve", 45, 35);
      check("two dragged boxes can land on each other",
        overlap(c), `boxes ${JSON.stringify(c.layoutEditor.boxes)}`);
      const piledCost = costNow(c);
      check("a piled layout costs strictly more than the default",
        piledCost > beforeCost,
        `${beforeCost} -> ${piledCost}`);
      clickOn(tidyBtn(c));
      check("Tidy up lowers the crossing cost and clears the pile",
        costNow(c) < piledCost && !overlap(c),
        `after tidy cost=${costNow(c)}`);
      check("Tidy up leaves the pipe set and the matched layout alone",
        c.layoutEditor.edit.edges.map((e) => `${e[0]}>${e[1]}`).join() ===
          EDGES.valve_upper_direct_slab.map((e) => `${e[0]}>${e[1]}`).join() &&
        c.layoutEditor.edit.match.key === "valve_upper_direct_slab");
      check("Tidy up marks the drawing dirty and saveable",
        c.layoutEditor.edit.dirty &&
        !c.shadowRoot.querySelector(".layout-save").disabled);
    }

    {
      const c = mkEditor();
      clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
      const optimal = costNow(c);
      clickOn(tidyBtn(c));
      check("Tidy up on an already neat layout does not raise the cost",
        costNow(c) <= optimal + 1e-9,
        `${optimal} -> ${costNow(c)}`);
      const once = JSON.stringify(c.layoutEditor.edit.positions);
      clickOn(tidyBtn(c));
      check("Tidy up is idempotent once the layout is already tidy",
        JSON.stringify(c.layoutEditor.edit.positions) === once);
    }

    {
      const mkPiled = () => {
        const c = mkEditor();
        clickOn(c.shadowRoot.querySelector(".layout-edit-toggle"));
        pileBox(c, "heat_pump", 60, 50);
        pileBox(c, "buffer_tank", 55, 45);
        return c;
      };
      const a = mkPiled();
      clickOn(tidyBtn(a));
      const posA = JSON.stringify(a.layoutEditor.edit.positions);
      const b = mkPiled();
      clickOn(tidyBtn(b));
      const posB = JSON.stringify(b.layoutEditor.edit.positions);
      check("Tidy up is deterministic from two different starting piles",
        posA === posB, `${posA} vs ${posB}`);
    }

    check("the Tidy up label goes through the translation layer, both ways",
      /"setup\.tidy_layout": "Tidy up"/.test(cardSrc) &&
      /"setup\.tidy_layout": "Städa upp"/.test(cardSrc) &&
      (cardSrc.match(/"setup\.tidy_layout_aria":/g) || []).length === Object.keys(fn("STRINGS")).length);
  }
}

// --- Scenario: phone-width usability (#40 feedback, item 1) -----------------
//
// Style rules, asserted on the source: the DOM stub computes no layout, so
// what CAN be pinned is that the rules exist and are scoped as designed.
{
  check("only the chart claims raw touch input",
    /\.chartwrap svg \{ touch-action: none; \}/.test(cardSrc) &&
    !/^\s*svg \{[^}]*touch-action/m.test(cardSrc),
    "a blanket svg { touch-action: none } swallowed touch on the setup "
    + "diagram, which on a phone fills the dialog — the page could not be "
    + "scrolled at all");
  check("the editor still claims the diagram while a drag must move a box",
    /\.setup-svg\.editing \{ touch-action: none; \}/.test(cardSrc));
  const phone = (cardSrc.match(/@media \(max-width: 600px\) \{[\s\S]*?\n {8}\}/g) || [])
    .join("\n");
  check("the dialog header may wrap at phone width, keeping the tabs reachable",
    /\.dlg-head \{ flex-wrap: wrap/.test(phone),
    "without wrapping, the title pushes the Plan/Setup tabs out of the "
    + "header on narrow screens");
  check("the setup diagram scrolls sideways at phone width instead of shrinking",
    /\.setup-canvas \{ overflow-x: auto/.test(phone) &&
    /\.setup-canvas svg \{ min-width/.test(phone),
    "slot rows scaled to a 380px dialog are too small to read or tap");

  // R7-D4-01 (#1454) and R7-D4-02 (#1455): the dialog draws content whose
  // intrinsic width can exceed its own box and then hides the overflow, which
  // is ink no gesture can reach. There are two measured instances. The savings table's `%`
  // column (its `width:100%` table has a min-content width larger than
  // `.dlg-body`, and right-aligned cells put the digits in the hidden strip)
  // is one. The other is the Swedish tab label `Rådgivare` (`.dlg-tabs` could not shrink, and
  // `dialog.expanded` cut the spill off). The geometry is measured in
  // tests/card_browser.mjs, which lays the card out in real Chromium; here,
  // where the stub computes no layout, what is pinned is that the dialog's
  // own declarations do not hide what a phone cannot otherwise reach.
  check("the dialog body reaches sideways content instead of hiding it",
    /\.dlg-body \{[^}]*overflow-x: auto/.test(cardSrc),
    "with overflow-x: hidden, a table whose min-content width exceeds the "
    + "body is painted outside a box no gesture can widen");
  check("and the tab row wraps rather than spilling out of the dialog",
    /\.dlg-tabs \{[^}]*flex-wrap: wrap/.test(cardSrc) &&
    /\.dlg-tabs \{[^}]*flex: 0 1 auto/.test(cardSrc),
    "`.dlg-tabs { flex: 0 0 auto }` cannot shrink below its content, and "
    + "`dialog.expanded { overflow: hidden }` then cuts the last tab off");
}

// --- Scenario: shared-step honesty (T3b, user report on v3.16.0) -----------
// The optimizer plans space + hot water in the same quarter hour as a
// time-share (their sum stays under nameplate). Two full-height bars with
// nothing said implied double-booking; the chart must mark shared spans
// and say what they are.
{
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const spFc = clone(plan.space_plan.forecast);
  const dwFc = clone(plan.dhw_plan.forecast);
  // Doctor three consecutive steps into a guaranteed overlap — placed
  // deep enough into the horizon to sit inside the default view window,
  // which clips the first hours.
  for (const i of [40, 41, 42]) {
    if (spFc[i]) spFc[i].space_power = 2.0;
    if (dwFc[i]) dwFc[i].dhw_power = 3.0;
  }
  states[DEFAULT_SPACE].attributes.forecast = spFc;
  states[DEFAULT_DHW].attributes.forecast = dwFc;
  const sh = build(states);
  const shDump = collect(sh.shadowRoot).join("\n");
  check("shared quarter hours are marked with a hatched band",
    /shared-band/.test(shDump) && /hpoShared/.test(shDump));
  check("the band explains itself: time-sharing, not double-booking",
    /alternates circuits/.test(shDump) && /not double-booking/.test(shDump));
{
  const esc = panelEscapes(sh);
  check("every series, band, wash and grid rule stays inside its own panel (shared steps, R9-UI-4)",
    esc.panels === 3 && esc.measured > 0 && esc.out.length === 0,
    `${esc.measured} mark(s) measured in ${esc.panels} panel(s); ${esc.out.slice(0, 4).join("; ")}`);
}

  // Control: with hot water flat off there is nothing to mark.
  const off = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const dwOff = clone(plan.dhw_plan.forecast);
  for (const p of dwOff) p.dhw_power = 0.0;
  off[DEFAULT_DHW].attributes.forecast = dwOff;
  const shOff = build(off);
  check("no overlap, no band",
    !/shared-band/.test(collect(shOff.shadowRoot).join("\n")));

  // Hiding one channel hides its half of the story: no orphan bands.
  const hid = build(states);
  hid.legend.hidden = { dhw_slots: true };
  hid._render();
  check("a hidden channel takes its shared bands with it",
    !/shared-band/.test(collect(hid.shadowRoot).join("\n")));

  // The hover tooltip's shared line, driven directly: each series snaps to
  // its own nearest point, so the guard must demand the SAME timestamp.
  // Otherwise a stale sensor whose horizon ends early pairs points hours
  // apart and the tooltip claims a sharing the band refuses to draw.
  const T0 = 1700000000000;
  const row = (field, value, t) => ({ field, value, t });
  const shared = sharedTooltipHtml([
    row("space_power", 1.2, T0), row("dhw_power", 4.8, T0),
  ]);
  check("the tooltip explains a genuinely shared step, with the sum",
    /Shared step/.test(shared) && /alternates/.test(shared) && /6/.test(shared));
  check("nearest points from different timestamps are never called shared",
    sharedTooltipHtml([
      row("space_power", 1.2, T0), row("dhw_power", 4.8, T0 + 3600000),
    ]) === "");
  check("one idle channel means no shared line",
    sharedTooltipHtml([
      row("space_power", 1.2, T0), row("dhw_power", 0.0, T0),
    ]) === "" && sharedTooltipHtml([row("space_power", 1.2, T0)]) === "");
}

// --- Scenario: a buffer that is not a store is drawn as system water (R11 D12 G6)
// `describe_setup` always publishes the buffer's volume and the pump-to-buffer
// edge, and a plant with no buffer tank is modelled as 35 L of loop water
// (`buffer.is_store` false). The box used to carry the tank title on every
// install; it now names the modelled role wherever `is_store` is false, keeps
// the caption the valve axis picks, and leaves a store install's text alone.
// The matrix: store or not x mixing valve present or absent x wood, hot water
// and lower zone each present or absent, plus the two-tank layout's title. A
// store without a valve is unreachable (`buffer_is_store` needs a throttling
// valve), so that arm is not drawn.
{
  const setupPage = (topo) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_SPACE].attributes.setup_topology = topo;
    const su = build(states);
    su._onCardClick({});
    su.dialog.page = "setup";
    su._render();
    return collect(su.shadowRoot).join("\n");
  };
  const rows = [];
  for (const store of [true, false]) {
    for (const valve of ["manual", "none"]) {
      if (store && valve === "none") continue;
      for (const wood of [true, false]) {
        for (const dhw of [true, false]) {
          for (const twoZone of [true, false]) {
            rows.push({ store, valve, wood, dhw, twoZone, twoTank: false });
          }
        }
      }
    }
  }
  rows.push({ store: true, valve: "manual", wood: true, dhw: true,
    twoZone: true, twoTank: true });
  rows.push({ store: false, valve: "manual", wood: true, dhw: true,
    twoZone: true, twoTank: true });
  const failed = [];
  for (const r of rows) {
    const vol = r.store ? 750 : 35;
    const edges = [["heat_pump", "buffer_tank"]];
    if (r.valve !== "none") edges.push(["buffer_tank", "mixing_valve"]);
    if (r.wood) edges.push(["wood_tank", "buffer_tank"]);
    if (r.dhw) edges.push(["heat_pump", "dhw_tank"]);
    const page = setupPage({
      two_zone: r.twoZone, dhw: r.dhw, valve_mode: r.valve,
      two_tank_modelled: r.twoTank,
      buffer: { volume_l: vol, is_store: r.store, max_temp: 70 },
      wood: r.wood ? { present: true, volume_l: 500 } : { present: false },
      edges, slots: [],
    });
    const tankTitle = r.twoTank ? "Heat pump tank" : "Buffer tank";
    const caption = r.valve === "none"
      ? "no mixing valve: delivery is not throttled"
      : r.store ? "stores up to 70 °C" : "too small to store";
    const want = {
      title: r.store
        ? page.includes(`${tankTitle} (${vol} L)`)
          && !page.includes("System water")
        : page.includes(`System water (${vol} L)`)
          && !/Buffer tank \(|Heat pump tank \(/.test(page),
      // A caption wraps to the box's width: read it with the tags gone.
      caption: page.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ")
        .includes(caption),
      wood: page.includes("Wood furnace tank (500 L)") === r.wood,
      dhw: page.includes("Hot water tank") === r.dhw,
      lower: page.includes("Lower floor (slab)") === r.twoZone,
    };
    const bad = Object.keys(want).filter((k) => !want[k]);
    if (bad.length) failed.push(`${JSON.stringify(r)}: ${bad.join(",")}`);
  }
  check(`every row of the buffer matrix draws its role (${rows.length} rows)`,
    rows.length === 26 && failed.length === 0, failed.join("; "));
}

// --- Scenario: each zone box is typed from its configured emitter (R11 D12 P2-G4)
// The zone boxes were typed by position, the upper (or the single-zone house)
// a radiator circuit and the lower a slab, whatever the questionnaire said,
// while the model derives its slab store from the answer. `describe_setup`
// now publishes `zone_emitters`, each drawn zone's answer (the single-zone
// house is modelled from the lower answer), and the card types the box and
// names the lower floor from it. The matrix: one or two zones x each zone's
// answer floor, radiators or not given. Null control: an answer not given
// draws exactly what it drew before, the positional type and title.
{
  const setupPage = (topo) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_SPACE].attributes.setup_topology = topo;
    const su = build(states);
    su._onCardClick({});
    su.dialog.page = "setup";
    su._render();
    return collect(su.shadowRoot).join("\n");
  };
  // Each zone box is read by its accessible name, the box title and the
  // type its disc draws ("House, underfloor slab circuit"), as a screen
  // reader gets it.
  const TYPE = { floor: "underfloor slab circuit", radiators: "radiator circuit" };
  const named = (page, name) => page.includes(`<g><title>${name}</title>`);
  const answers = ["floor", "radiators", "none"];
  const rows = [];
  for (const twoZone of [false, true]) {
    for (const upper of twoZone ? answers : ["none"]) {
      for (const lower of answers) rows.push({ twoZone, upper, lower });
    }
  }
  const failed = [];
  for (const r of rows) {
    const em = (a) => (a === "none" ? null : a);
    // The single-zone house is the upper place, drawn from the lower answer.
    const zone_emitters = r.twoZone
      ? { upper_zone: em(r.upper), lower_zone: em(r.lower) }
      : { upper_zone: em(r.lower), lower_zone: null };
    const page = setupPage({
      two_zone: r.twoZone, dhw: false, valve_mode: "manual",
      buffer: { volume_l: 750, is_store: true, max_temp: 70 },
      wood: { present: false },
      edges: [["heat_pump", "buffer_tank"]], slots: [],
      zone_emitters,
    });
    const houseAnswer = r.twoZone ? r.upper : r.lower;
    const upperName = `${r.twoZone ? "Upper floor" : "House"}, ` +
      (TYPE[houseAnswer] || TYPE.radiators);
    const lowerName = (r.lower === "radiators"
      ? "Lower floor (radiators)" : "Lower floor (slab)") + ", " +
      (TYPE[r.lower] || TYPE.floor);
    const want = {
      upper: named(page, upperName),
      lower: r.twoZone ? named(page, lowerName) : !page.includes("Lower floor"),
    };
    const bad = Object.keys(want).filter((k) => !want[k]);
    if (bad.length) failed.push(`${JSON.stringify(r)}: ${bad.join(",")} (want ${upperName}; ${lowerName})`);
  }
  check(`every row of the zone emitter matrix types its box (${rows.length} rows)`,
    rows.length === 12 && failed.length === 0, failed.join("; "));

  // Null control: a description with no `zone_emitters` at all (an older
  // backend) draws the positional picture, byte-identical to one whose
  // answers are not given.
  const base = {
    two_zone: true, dhw: false, valve_mode: "manual",
    buffer: { volume_l: 750, is_store: true, max_temp: 70 },
    wood: { present: false }, edges: [["heat_pump", "buffer_tank"]], slots: [],
  };
  check("a description without zone emitters draws the positional picture",
    setupPage(base) ===
      setupPage({ ...base, zone_emitters: { upper_zone: null, lower_zone: null } }));
}

// --- Scenario: the health page and the layout editor name a probe and a
// place by what the setup description publishes (R11-SEAM-product-text). The
// floor-loop return probe is named by the lower answer (`zone_emitters`), as
// the diagram's slot is; a buffer the model does not run as a store is the
// system's water, as its box is titled. Null control: no answer, or a store,
// reads the options flow's label and the place's own name.
{
  const healthInputLabel = fn("healthInputLabel");
  const placeLabel = fn("placeLabel");
  const edgeLabel = fn("edgeLabel");
  const STR = fn("STRINGS");
  const key = "floor_return_temp_entity";
  const rows = [];
  for (const lower of ["floor", "radiators", null, "steam"]) {
    for (const topo of [{ zone_emitters: { upper_zone: null, lower_zone: lower } }, null]) {
      const want = topo && lower === "radiators" ? "Radiator loop return temperature sensor"
        : topo && lower === "floor" ? "Floor heating return temperature sensor"
          : STR.en[`health.input_${key}`];
      const got = healthInputLabel(key, topo);
      if (got !== want) rows.push(`${lower}/${!!topo}: ${got}`);
    }
  }
  check("the floor-loop return probe's health label is named by the lower answer (8 rows)",
    rows.length === 0, rows.join("; "));
  check("an input the role table does not name keeps its own label",
    healthInputLabel("buffer_tank_temp_entity", { zone_emitters: { lower_zone: "radiators" } })
      === STR.en["health.input_buffer_tank_temp_entity"]);
  const sysTopo = { buffer: { volume_l: 35, is_store: false, max_temp: 70 } };
  check("a buffer that is not a store names its probe the system water on the health page; a store keeps the options flow's label",
    healthInputLabel("buffer_tank_temp_entity", sysTopo) === "System water temperature sensor"
      && healthInputLabel("buffer_tank_temp_entity", { buffer: { ...sysTopo.buffer, is_store: true } })
        === STR.en["health.input_buffer_tank_temp_entity"]
      && healthInputLabel("buffer_tank_temp_entity", null) === STR.en["health.input_buffer_tank_temp_entity"],
    healthInputLabel("buffer_tank_temp_entity", sysTopo));
  const variants = ["health.input_floor_return_temp_entity_floor",
    "health.input_floor_return_temp_entity_radiators",
    "health.input_buffer_tank_temp_entity_system_water"];
  check("each role label exists in every language the card carries",
    Object.keys(STR).every((lang) => variants.every((k) => typeof STR[lang][k] === "string")),
    Object.keys(STR).join(","));
  const sys = { buffer: { volume_l: 35, is_store: false, max_temp: 70 } };
  const store = { buffer: { volume_l: 750, is_store: true, max_temp: 70 } };
  check("a buffer that is not a store is named the system water in the layout editor",
    placeLabel("buffer_tank", sys) === STR.en["setup.box_system_water"]
      && edgeLabel("heat_pump>buffer_tank", sys) === `Heat pump → ${STR.en["setup.box_system_water"]}`,
    edgeLabel("heat_pump>buffer_tank", sys));
  check("a store, or a description without a buffer, keeps the place's own name (null control)",
    [store, null, {}].every((t) => placeLabel("buffer_tank", t) === STR.en["places.buffer_tank"])
      && placeLabel("heat_pump", sys) === STR.en["places.heat_pump"]);
}

// --- Scenario: the Outside box and the plan's real irradiance (T3b) --------
// With no radiation sensor configured the plan still runs on Open-Meteo or
// weather-derived irradiance every cycle; the setup diagram used to call
// that "not configured".
{
  const TEMP = ["sensor", "number", "input_number"];
  const mkTopo = () => ({
    two_zone: false, dhw: false, valve_mode: "none",
    buffer: { volume_l: 200, is_store: false, max_temp: 60 },
    wood: { present: false },
    edges: [["heat_pump", "buffer_tank"], ["buffer_tank", "upper_zone"]],
    slots: [
      { key: "solar_radiation_entity", label: "Solar radiation",
        place: "outdoor", entity: null, domains: TEMP },
      { key: "outdoor_temp_entity", label: "Outdoor temperature",
        place: "outdoor", entity: null, domains: TEMP },
    ],
  });
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = mkTopo();
  const su = build(states);
  su._onCardClick({});
  su.dialog.page = "setup";
  su._render();
  const page = collect(su.shadowRoot).join("\n");
  check("an unconfigured solar slot shows the irradiance the plan uses",
    /120 W\/m² · Open-Meteo/.test(page));
  check("the truly absent slot folds, and the fallback row is still a reading",
    (page.match(/not configured/g) || []).length === 0 &&
    /data-key="solar_radiation_entity"/.test(page) &&
    /data-fold="outdoor_temp_entity"/.test(page),
    "the solar row has a fallback and is drawn; the outdoor row has none");

  // Without any irradiance source the old answer is the right one.
  const bare = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  delete bare[SOLAR_ID];
  bare[DEFAULT_SPACE].attributes.setup_topology = mkTopo();
  const suBare = build(bare);
  suBare._onCardClick({});
  suBare.dialog.page = "setup";
  suBare._render();
  check("with no source at all the solar slot folds too",
    !/W\/m² ·/.test(collect(suBare.shadowRoot).join("\n")) &&
    /data-fold="solar_radiation_entity,outdoor_temp_entity"/
      .test(collect(suBare.shadowRoot).join("\n")),
    "an absent row folds; it is never drawn as a bold not-configured value");
}

// --- Scenario: slot values follow the user's unit system (T3b) -------------
// A natively-°F probe read raw showed °F on a metric install while every
// other HA surface converts. The card must prefer the frontend's own
// formatter and keep the raw concatenation only as a fallback.
{
  const TEMP = ["sensor", "number", "input_number"];
  const topo = {
    two_zone: false, dhw: false, valve_mode: "none",
    buffer: { volume_l: 200, is_store: false, max_temp: 60 },
    wood: { present: true, volume_l: 500 },
    edges: [["heat_pump", "buffer_tank"], ["buffer_tank", "upper_zone"],
      ["wood_tank", "buffer_tank"]],
    slots: [
      { key: "wood_tank_top_entity", label: "Wood tank top",
        place: "wood_tank", entity: "sensor.wood_top", domains: TEMP },
    ],
  };
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = topo;
  states["sensor.wood_top"] = {
    state: "140.0", attributes: { unit_of_measurement: "°F" } };

  const fmt = build(states);
  fmt.hass = { states, formatEntityState: (st) =>
    st === states["sensor.wood_top"] ? "60.0 °C" : `${st.state}` };
  fmt._onCardClick({});
  fmt.dialog.page = "setup";
  fmt._render();
  const fmtPage = collect(fmt.shadowRoot).join("\n");
  check("the frontend's formatter wins: the probe reads in the user's units",
    /60\.0 °C/.test(fmtPage) && !/140\.0 °F/.test(fmtPage));

  const raw = build(states);
  raw._onCardClick({});
  raw.dialog.page = "setup";
  raw._render();
  check("an older frontend without the formatter still gets the raw value",
    /140\.0 °F/.test(collect(raw.shadowRoot).join("\n")));
}

// --- Scenario: the card speaks Swedish (v4.2.0 i18n + currency) -------------
//
// The language rides on `hass.language` and is applied in the hass setter, so
// no card-level configuration exists (or is needed). English remains the
// default and the fallback: every earlier scenario in this file asserts the
// English literals, which is itself the regression test for the "en" table.
{
  const svStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const sv = new Card();
  sv.setConfig({ type: "custom:heatpump-optimizer-card" });
  sv.hass = { states: svStates, language: "sv-SE" };
  const svDump = collect(sv.shadowRoot).join("\n");
  const svLegend = expandedDump(sv);
  check("hass.language sv-SE renders the legend in Swedish",
    ["Elpris", "Varmvattenberedning", "Uppvärmning", "Utetemperatur",
     "Innetemperatur", "Solinstrålning"].every((l) => svLegend.includes(l)),
    svLegend.match(/class="legend"[\s\S]{0,400}/)?.[0]);
  check("the default title localizes too (it is not baked in at setConfig)",
    /Värmepumpsplan/.test(svDump) && !/Heat pump plan/.test(svDump));
  check("reason codes explain themselves in Swedish",
    /Billigaste timmarna/.test(reasonHtml([{ reason: "cheap_price" }])) &&
    /Laddar tanken inom ett varmvattenfönster/.test(reasonHtml([{ reason: "dhw_window" }])));
  check("wire contracts stay untranslated under sv",
    /data-key="price"/.test(svDump) && /data-key="dhw_slots"/.test(svDump));

  sv._onCardClick({});
  const svExpanded = collect(sv.shadowRoot).join("\n");
  check("the expanded dialog is Swedish: tabs, slot actions, schedule editor",
    /Anläggning/.test(svExpanded) &&
    /Tillämpa denna plan/.test(svExpanded) &&
    /Spara som mitt schema/.test(svExpanded) &&
    /Varmvattenfönster/.test(svExpanded));
  check("the slot menu strings are whole Swedish sentences",
    /värmepass/.test(
      (() => { // exercise the L() path the menu uses
        sv.dialog.close();
        return ctxL(sv, "menu.add_slot_space");
      })()
    ));

  // A language without a dictionary falls back to English wholesale. (This
  // used German as the unknown language until R10-I18N-DE gave it one.)
  const unk = new Card();
  unk.setConfig({ type: "custom:heatpump-optimizer-card" });
  unk.hass = { states: mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    language: "xx-YY" };
  const unkDump = expandedDump(unk);
  check("an unknown language falls back to English",
    !fn("STRINGS").xx &&
    unkDump.includes("Electricity price") &&
    unkDump.includes("Heat pump plan") &&
    !/Elpris|Strompreis/.test(unkDump));

  // Currency: published by the plan sensor as `currency`, shown on the price
  // axis and in the legend chip; absent, the SEK fallback holds.
  const eurStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  eurStates[DEFAULT_SPACE].attributes.currency = "EUR";
  const eur = build(eurStates);
  const eurDump = collect(eur.shadowRoot).join("\n");
  check("a currency published on the plan sensor reaches the price axis",
    /EUR\/kWh/.test(eurDump) && !/SEK\/kWh/.test(eurDump));
  // #1657 (P8): nothing here converts, so the currency the integration
  // publishes -- the price feed's -- outranks a card-config `currency:`,
  // which fills in only where the integration publishes none.
  const eurCfg = collect(build(eurStates, { currency: "NOK" }).shadowRoot)
    .join("\n");
  check("a card currency does not relabel the currency the plan publishes (#1657)",
    /EUR\/kWh/.test(eurCfg) && !/NOK\/kWh/.test(eurCfg));
  const sekDump =
    collect(build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)).shadowRoot)
      .join("\n");
  check("no published currency still falls back to SEK",
    /SEK\/kWh/.test(sekDump));
  // hass's global currency fills in when the sensor publishes none.
  const nok = new Card();
  nok.setConfig({ type: "custom:heatpump-optimizer-card" });
  nok.hass = { states: mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    config: { currency: "NOK" } };
  check("hass.config.currency fills in when the sensor publishes none",
    /NOK\/kWh/.test(collect(nok.shadowRoot).join("\n")));

  // Leave the module back in English for anything that runs after this block.
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
}

// The slot-menu helper above: reach the same lookup the menu uses without
// standing up a pointer gesture. `_openSlotMenu` needs real chart geometry;
// what the i18n scenario cares about is only that the per-channel sentence
// exists in the active language.
function ctxL(card, key) {
  card.lanes.closeMenu();
  // The card file keeps L private; the menu markup is the observable. Build
  // it via a minimal fake wrapper.
  const host = new (Object.getPrototypeOf(card.shadowRoot).constructor)("div");
  host.classList.add("chartwrap");
  card.shadowRoot.appendChild(host);
  card._geom = null;
  try {
    card.lanes.openMenu("space", Date.now(), 0, 0, host);
    const menu = card.lanes.menu;
    return menu ? menu.innerHTML : "";
  } finally {
    card.lanes.closeMenu();
  }
}

// --- Scenario: the visual config editor (v4.2.0) ----------------------------
//
// The editor is a plain element wrapping ha-form: the schema, the effective
// values and the config-changed contract are the card's own code and are
// exercised here. Ha-form itself is Home Assistant's and is only stood up as
// a stub node the editor sets properties on.
{
  const Editor = ctx.customElements.get("heatpump-optimizer-card-editor");
  check("an editor element is registered", !!Editor);

  const el = Card.getConfigElement();
  check("getConfigElement returns the editor element",
    !!el && el.tagName === "HEATPUMP-OPTIMIZER-CARD-EDITOR");

  const stub = Card.getStubConfig();
  let stubErr = null;
  try { new Card().setConfig(stub); } catch (e) { stubErr = e; }
  check("getStubConfig passes setConfig", stubErr === null,
    stubErr && stubErr.message);

  check("the card advertises itself with a preview",
    ctx.window.customCards.some((c) =>
      c.type === "heatpump-optimizer-card" && c.preview === true));

  const ed = new Editor();
  ed.hass = { states: {}, language: "en" };
  ed.setConfig(stub);
  const form = ed.querySelector("ha-form");
  check("the editor builds an ha-form with a schema",
    !!form && Array.isArray(form.schema));
  const names = form ? form.schema.map((s) => s.name) : [];
  check("the schema covers the card's config keys",
    ["title", "space_entity", "dhw_entity", "solar_entity", "hours",
     "what_if", "show_stats", "currency", "series"]
      .every((k) => names.includes(k)),
    `schema names: ${names.join(", ")}`);
  const spaceRow = form && form.schema.find((s) => s.name === "space_entity");
  check("entity pickers are filtered to this integration's sensors",
    !!spaceRow && spaceRow.selector.entity.integration === "heatpump_optimizer"
    && spaceRow.selector.entity.domain === "sensor");
  check("the form shows effective values, defaults filled in",
    form && form.data.hours === 24 && form.data.what_if === true &&
    form.data.show_stats === true && form.data.series.price === true);
  check("labels come from the dictionary, not raw key names",
    form && form.computeLabel({ name: "hours" }) === "Hours to show" &&
    form.computeLabel({ name: "price" }) === "Electricity price");

  // A user edit flows out as config-changed, and the emitted config both
  // passes setConfig and stays free of keys that restate defaults.
  let fired = null;
  ed.addEventListener("config-changed", (ev) => { fired = ev.detail.config; });
  form.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
    ...form.data, hours: 48, show_stats: false, title: "",
    series: { ...form.data.series, solar: false },
  } } }));
  check("editing fires config-changed with the new values",
    !!fired && fired.hours === 48 && fired.show_stats === false &&
    fired.type === "custom:heatpump-optimizer-card");
  check("an emptied field falls back to the default rather than storing ''",
    fired && !("title" in fired));
  // The form pre-fills every default, so its emitted value carries them all;
  // the stored config must not. Only the two keys the user changed (hours,
  // show_stats) and the non-default series choice may appear.
  check("untouched defaults do not appear in the emitted config",
    fired && !("space_entity" in fired) && !("dhw_entity" in fired) &&
    !("solar_entity" in fired) && !("what_if" in fired),
    fired && JSON.stringify(fired));
  check("only non-default series choices are stored",
    fired && fired.series && fired.series.solar === false &&
    !("price" in fired.series));
  // A value edited back to its default drops out of the config again.
  let firedBack = null;
  ed.addEventListener("config-changed", (ev) => { firedBack = ev.detail.config; });
  form.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
    ...form.data, hours: 24, show_stats: false,
  } } }));
  check("a field edited back to its default is dropped, not stored",
    !!firedBack && !("hours" in firedBack) && firedBack.show_stats === false,
    firedBack && JSON.stringify(firedBack));

  // An explicit `title: ""` is a real choice (it renders no header text):
  // it must survive an unrelated edit, while a title that was never
  // configured must not materialize as "".
  const edTitled = new Editor();
  edTitled.hass = { states: {}, language: "en" };
  edTitled.setConfig({ type: "custom:heatpump-optimizer-card", title: "" });
  const formTitled = edTitled.querySelector("ha-form");
  let firedTitled = null;
  edTitled.addEventListener("config-changed",
    (ev) => { firedTitled = ev.detail.config; });
  formTitled.dispatchEvent(new ctx.CustomEvent("value-changed",
    { detail: { value: { ...formTitled.data, hours: 48 } } }));
  check("an existing title: \"\" survives an unrelated edit",
    !!firedTitled && firedTitled.title === "" && firedTitled.hours === 48,
    firedTitled && JSON.stringify(firedTitled));
  let firedErr = null;
  try { new Card().setConfig(fired); } catch (e) { firedErr = e; }
  check("the emitted config passes setConfig", firedErr === null,
    firedErr && firedErr.message);
}

// --- D5-02 (#1458): the hours bound is one number, stated once --------------
//
// `setConfig` rejected on `hours <= 0 || hours > 168` -- the accepted range
// was (0, 168] -- while its own message said "between 1 and 168" and the
// editor schema pinned `min: 1`. A hand-written `hours: 0.5` therefore passed
// validation while the message called it invalid, and the editor could
// neither produce nor correct it (0.5 is not on its step-1 grid from 1).
//
// The checks read the bound where all three parties state it: the message the
// card throws, the guard that threw it, and the schema the editor offers. The
// message's own two numbers are the test's inputs, so a reworded message
// cannot make this pass by moving the goalposts -- what must hold is that the
// bounds it names are accepted and anything outside them is not.
{
  let msg = null;
  try { new Card().setConfig({ type: "custom:heatpump-optimizer-card", hours: 0.5 }); }
  catch (e) { msg = e.message; }
  check("a fractional hour count is rejected, as the message says it is",
    msg !== null, msg === null ? "hours: 0.5 was accepted" : "");
  const stated = (msg || "").match(/between\s+(\d+(?:\.\d+)?)\s+and\s+(\d+(?:\.\d+)?)/);
  const lo = stated ? Number(stated[1]) : null;
  const hi = stated ? Number(stated[2]) : null;
  const accepts = (h) => {
    try { new Card().setConfig({ type: "custom:heatpump-optimizer-card", hours: h }); return true; }
    catch { return false; }
  };
  check("the bounds the hours message names are exactly the ones the check enforces",
    stated !== null && accepts(lo) && accepts(hi) && accepts(24) &&
      !accepts(lo - 0.5) && !accepts(hi + 1),
    `message names ${lo} and ${hi}; accepts ${lo}, 24, ${hi}; ` +
    `rejects ${lo - 0.5} and ${hi + 1}`);
  // The editor's floor is the same number: it can produce the smallest value
  // the check accepts, and nothing below it.
  const Editor = ctx.customElements.get("heatpump-optimizer-card-editor");
  const ed = new Editor();
  ed.hass = { states: {}, language: "en" };
  ed.setConfig({ type: "custom:heatpump-optimizer-card" });
  const hoursRow = ed.querySelector("ha-form").schema.find((s) => s.name === "hours");
  const editorMin = hoursRow.selector.number.min;
  check("and the editor's floor is the bound its own check enforces",
    editorMin === lo && accepts(editorMin) && !accepts(editorMin - 0.5),
    `editor min ${editorMin}, message min ${lo}`);
}

// --- Scenario: the headline stats row (v4.2.0) ------------------------------
{
  const statStates = () => ({
    "sensor.heat_pump_optimizer_predicted_savings": {
      state: "12.34", attributes: { unit_of_measurement: "SEK" } },
    "sensor.heat_pump_optimizer_savings_percentage": {
      state: "8.2", attributes: {} },
    "sensor.heat_pump_optimizer_optimization_score": {
      state: "82", attributes: { envelope: 90, machine: 75 } },
    "sensor.heat_pump_optimizer_plan_narrative": {
      state: "cheap_price", attributes: {
        lines: ["Most heating is placed in the cheapest hours.",
          "leaving the house warm past the horizon: 6.0 kWh (4.68 SEK)",
          "idle for 19.5 h"],
        language: "en" } },
  });
  const full = { ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...statStates() };
  const hl = build(full);
  const hlDump = unfolded(hl);
  check("headline shows the projected savings in the sensor's unit",
    /class="headline"/.test(hlDump) && /Projected savings/.test(hlDump) &&
    /12\.34 SEK \(8%\)/.test(hlDump),
    hlDump.match(/class="headline"[\s\S]{0,300}/)?.[0]);

  // The savings sensor declares the unit its value is denominated in; a
  // card-level `currency:` must not relabel it (nothing converts here).
  const relabeled = build(full, { currency: "EUR" });
  check("a config currency does not relabel the sensor's own unit",
    /12\.34 SEK/.test(collect(relabeled.shadowRoot).join("\n")));
  const noUnit = { ...full,
    "sensor.heat_pump_optimizer_predicted_savings": {
      state: "12.34", attributes: {} } };
  check("a savings sensor without a unit falls back to the resolved currency",
    /12\.34 EUR/.test(
      collect(build(noUnit, { currency: "EUR" }).shadowRoot).join("\n")));

  // Percent spacing is orthographic, so it rides the language: sv keeps the
  // space before %, en drops it.
  const svHl = new Card();
  svHl.setConfig({ type: "custom:heatpump-optimizer-card" });
  svHl.hass = { states: full, language: "sv-SE" };
  check("Swedish spaces the percent; English does not",
    /\(8 %\)/.test(collect(svHl.shadowRoot).join("\n")));
  build(full); // leave the module back in English

  // Discovery is scoped to the plan sensors' device (shared entity-id
  // prefix): a foreign integration's sensor that shares the suffix — and
  // sorts first — must not capture the headline.
  const foreign = { ...full,
    "sensor.aaa_other_vendor_predicted_savings": {
      state: "99.99", attributes: { unit_of_measurement: "EUR" } } };
  const scopedDump = collect(build(foreign).shadowRoot).join("\n");
  check("headline binds to the plan sensors' device, not a foreign twin",
    /12\.34 SEK/.test(scopedDump) && !/99\.99/.test(scopedDump));

  // A backend that starts publishing the stat sensors later must still be
  // found: the miss is cached, but keyed to the number of sensor ids.
  const lateCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  check("(setup) no headline before the backend publishes",
    !/class="headline"/.test(collect(lateCard.shadowRoot).join("\n")));
  lateCard.hass = { states:
    { ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...statStates() } };
  check("a late-arriving backend still surfaces the headline",
    /class="headline"/.test(collect(lateCard.shadowRoot).join("\n")));
  check("headline shows the optimization score",
    /Optimization score/.test(hlDump) && /82\/100/.test(hlDump));
  // R9-UX-1: every line the narrative sensor publishes, not only the first.
  check("headline shows every narrative line",
    hlDump.includes("Most heating is placed in the cheapest hours.") &&
      hlDump.includes("leaving the house warm past the horizon") &&
      hlDump.includes("idle for 19.5 h"));
  // In the sensor's own order: by spend, then the idle hours.
  {
    const at = ["Most heating is placed", "leaving the house warm",
      "idle for 19.5 h"].map((l) => hlDump.indexOf(l));
    check("headline keeps the narrative's order",
      at[0] >= 0 && at[0] < at[1] && at[1] < at[2], at.join(" "));
  }

  // R9-UX-8: the narrative is a panel of rows built from the sensor's
  // structured items, not italic prose. The number column is its own
  // element so a narrow card can never orphan "SEK)" onto a line of its own.
  {
    const items = [
      { reason: "preheat_weather", kwh: 4.0, sek: 1.22, hours: 4 },
      { reason: "dhw_preheat", kwh: 1.3, sek: 0.44, hours: 1 },
      { reason: "idle", kwh: 0, sek: 0, hours: 23 },
    ];
    const lines = ["pre-heating 4.0 kWh before colder weather (1.22 SEK)",
      "charging the tank while electricity is cheap: 1.3 kWh (0.44 SEK)",
      "idle for 23.0 h"];
    const withNarr = (attrs, lang = "en") => ({ ...full,
      "sensor.heat_pump_optimizer_plan_narrative": {
        state: "preheat_weather", attributes: { language: lang, ...attrs } } });
    const rows = (d) => d.match(/<li class="nl[^"]*">.*?<\/li>/g) || [];
    const dump = (st, cfg) => (unfolded(build(st, cfg))
      .match(/<ul class="hl-narrative">.*?<\/ul>/s) || [""])[0];

    const d = dump(withNarr({ items, lines }));
    const r = rows(d);
    check("narrative: one row per item", r.length === 3, r.join("\n"));
    check("narrative: the label is the card's reason string, not the sentence",
      /Pre-heating before colder weather/.test(r[0] || "") &&
      /Charging the tank outside the hot water windows/.test(r[1] || "") &&
      !d.includes("pre-heating 4.0 kWh before colder weather"), r[0]);
    check("narrative: kWh and cost sit in a number column of their own",
      /<span class="nl-num"><span class="nl-kwh">4\.0 kWh<\/span>\s*<span class="nl-cost">1\.22 SEK<\/span><\/span>/
        .test(r[0] || ""), r[0]);
    check("narrative: an idle item is a muted status row with hours and no cost",
      /class="nl nl-status"/.test(r[2] || "") && /23\.0 h/.test(r[2] || "") &&
      !/nl-cost/.test(r[2] || ""), r[2]);

    // A reason the card has no label for shows the sensor's own sentence in
    // that row (R9-UX-1's every-line rule), still inside the panel.
    const unk = [{ reason: "future_reason", kwh: 2, sek: 1, hours: 1 }, items[0]];
    const du = dump(withNarr({ items: unk,
      lines: ["a sentence from a newer integration", lines[0]] }));
    const ru = rows(du);
    check("narrative: an unlabelled reason falls back to its published line",
      ru.length === 2 && /a sentence from a newer integration/.test(ru[0]) &&
      !/nl-num/.test(ru[0]) && /nl-num/.test(ru[1]), ru.join("\n"));
    // Lines and items that do not pair up one to one cannot be matched row
    // by row, so every line is shown as published. The items here are labelled
    // and numeric, so a card that paired them anyway would print one reason's
    // kWh and cost on another reason's sentence (the guard's whole job).
    const dm = dump(withNarr({ items, lines: [lines[1], lines[2]] }));
    check("narrative: misaligned items and lines fall back to the lines",
      rows(dm).length === 2 && dm.includes(lines[1]) && !/nl-num/.test(dm),
      dm);
    const dl = dump(withNarr({ lines }));
    check("narrative: no items means the lines verbatim",
      rows(dl).length === 3 && dl.includes("idle for 23.0 h") && !/nl-num/.test(dl));

    const dsv = collect(build(withNarr({ items, lines }, "sv"), {}).shadowRoot).join("\n");
    svHl.hass = { states: withNarr({ items, lines }, "sv"), language: "sv-SE" };
    check("narrative: labels follow the card language",
      /Förvärmer inför kallare väder/.test(unfolded(svHl)));
    build(full);

    // The stylesheet: the number column never wraps and aligns, the panel is
    // a surface and the italic prose style is gone.
    const css = (cardSrc.match(/\.nl-num\s*\{[^}]*\}/) || [""])[0];
    check("narrative css: the number column is nowrap and tabular",
      /white-space:\s*nowrap/.test(css) && /tabular-nums/.test(css), css);
    const panel = (cardSrc.match(/^\s*\.hl-narrative\s*\{[^}]*\}/m) || [""])[0];
    check("narrative css: not italic, columns auto-fit from a minimum width",
      !/italic/.test(panel) && /auto-fit/.test(panel), panel);
    // Textual pin only; the layout itself (2 columns at 1280, not 3) is
    // measured by the browser lane, which is the real check of the cap.
    check("narrative css: the column count is capped at two",
      /calc\(50% - 13px\)/.test(panel), panel);
    check("narrative css: the panel shares the tile surface",
      /\.tile,\s*\.hl-stat,\s*\.hl-narrative\s*\{/.test(cardSrc));
  }

  // The row must track its own sensors: a new savings value re-renders even
  // though no plan data changed (the headline is part of _signature).
  const next = { ...full,
    "sensor.heat_pump_optimizer_predicted_savings": {
      state: "20.00", attributes: { unit_of_measurement: "SEK" } } };
  hl.hass = { states: next };
  check("a savings update re-renders the headline",
    /20\.00 SEK/.test(collect(hl.shadowRoot).join("\n")));

  // No stat sensors: no row, no empty chrome.
  const bare = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  check("no headline chrome when the sensors are absent",
    !/class="headline"/.test(collect(bare.shadowRoot).join("\n")));

  // Sensors present but unavailable and with no lines: still nothing.
  const unavail = { ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    "sensor.heat_pump_optimizer_predicted_savings": {
      state: "unavailable", attributes: {} },
    "sensor.heat_pump_optimizer_optimization_score": {
      state: "unknown", attributes: {} },
    "sensor.heat_pump_optimizer_plan_narrative": {
      state: "idle", attributes: { lines: [] } } };
  check("unavailable sensors render no row either",
    !/class="headline"/.test(collect(build(unavail)).join("\n") ||
      collect(build(unavail).shadowRoot).join("\n")));

  // The config toggle removes the row even with data to show.
  const off = build(full, { show_stats: false });
  check("show_stats: false removes the row",
    !/class="headline"/.test(collect(off.shadowRoot).join("\n")));
  let err = null;
  try { new Card().setConfig({ show_stats: "yes" }); } catch (e) { err = e; }
  check("a non-boolean show_stats is rejected",
    !!err && /show_stats/.test(err.message));

  // The score's hover says what the score is MADE OF (owner request #2):
  // the sub-scores ride the same sensor's attributes, and an owner staring
  // at a low number wants to know where the rest went before deciding
  // anything. The hover title carries all three, evidence or not.
  const scoreTitle =
    (hlDump.match(/data-stat="score" title="([^"]*)"/) || ["", ""])[1];
  check("the score's hover lists the sub-scores it is made of",
    /House: 90\/100/.test(scoreTitle) && /Heat pump: 75\/100/.test(scoreTitle),
    scoreTitle);
  check("and says the unmeasured part has no evidence, not zero",
    /Driving: — No evidence yet/.test(scoreTitle), scoreTitle);
  check("and invites the click that opens the panel",
    /Click for/.test(scoreTitle), scoreTitle);

  // The click opens a panel: one row per sub-score, each with its value
  // (or the no-evidence wording) and one line of what it measures and what
  // a low value points at. Closed by default, closed again by a second
  // click, and the click must NOT open the expanded dialog.
  check("the breakdown panel is closed by default",
    !/class="score-breakdown"/.test(collect(hl.shadowRoot).join("\n")));
  const scoreEl = hl.shadowRoot.querySelector('[data-stat="score"]');
  let clickOpenedDialog = false;
  hl._onCardClick = () => { clickOpenedDialog = true; };
  scoreEl.dispatchEvent({ type: "click", stopPropagation() {} });
  const openDump = collect(hl.shadowRoot).join("\n");
  check("clicking the score opens the breakdown panel",
    /class="score-breakdown"/.test(openDump) && /sb-row/.test(openDump), openDump);
  check("and the click does not open the expanded dialog",
    !clickOpenedDialog);
  check("each row carries its plain-language explanation",
    /corrected for thermal mass/.test(openDump) &&
    /against the pump's own history/.test(openDump) &&
    /at or above flat scores 0/.test(openDump),
    (openDump.match(/score-breakdown[\s\S]{0,900}/) || [""])[0]);
  check("an unmeasured part shows no-evidence, never 0/100",
    /sb-na">— No evidence yet/.test(openDump) && !/sb-na">0\/100/.test(openDump));
  check("a measured part gets its bar and value",
    /sb-fill[^>]*width:90%/.test(openDump) && /sb-val">90\/100/.test(openDump));
  hl.shadowRoot.querySelector('[data-stat="score"]')
    .dispatchEvent({ type: "click", stopPropagation() {} });
  check("a second click closes the panel",
    !/class="score-breakdown"/.test(collect(hl.shadowRoot).join("\n")));
  // The keyboard path opens it too, for the same reason every other
  // control here has one.
  const kbCard = build(full);
  kbCard.shadowRoot.querySelector('[data-stat="score"]')
    .dispatchEvent({ type: "keydown", key: "Enter",
      preventDefault() {}, stopPropagation() {} });
  check("Enter opens the panel as well",
    /class="score-breakdown"/.test(collect(kbCard.shadowRoot).join("\n")));
  // The expanded Plan page carries its own copy of the score tile, and it is
  // a control too: same role, and a click on it toggles the same panel.
  const dlgCard = build(full);
  dlgCard._onCardClick({}); dlgCard.dialog.page = "plan"; dlgCard._render();
  const dlgScore = [...dlgCard.shadowRoot.querySelectorAll('[data-stat="score"]')][1];
  const dlgRole = dlgScore && dlgScore.getAttribute("role");
  if (dlgScore) dlgScore.dispatchEvent({ type: "click", stopPropagation() {} });
  const dlgPanel = (collect(dlgCard.shadowRoot).join("\n").match(/<dialog[\s\S]*$/) || [""])[0];
  check("the Plan page's score tile is a button that opens the breakdown panel",
    dlgRole === "button" && dlgCard._scoreOpen === true && /class="score-breakdown"/.test(dlgPanel),
    `role ${dlgRole}, open ${dlgCard._scoreOpen}`);
  // And the whole thing speaks Swedish with the install.
  const svScore = new Card();
  svScore.setConfig({ type: "custom:heatpump-optimizer-card" });
  svScore.hass = { states: full, language: "sv-SE" };
  svScore.shadowRoot.querySelector('[data-stat="score"]')
    .dispatchEvent({ type: "click", stopPropagation() {} });
  const svOpen = collect(svScore.shadowRoot).join("\n");
  check("the panel is in Swedish too",
    /Huset/.test(svOpen) && /Värmepumpen/.test(svOpen) &&
    /Körningen/.test(svOpen) && /Inget underlag ännu/.test(svOpen),
    (svOpen.match(/score-breakdown[\s\S]{0,500}/) || [""])[0]);
  build(full); // back to English
}

// --- Scenario: a score with no evidence is a dash and a reason (#2258) --------
// The coordinator publishes a sub-score it has no evidence for as None, which
// reaches the card as JSON null, with one code per None in `reasons`.
// `Number(null)` is 0, so a null read without `readNumber` printed 0/100 for a
// heat pump with too little COP data -- the owner's report.
{
  const SCORE = "sensor.heat_pump_optimizer_optimization_score";
  const withScore = (state, attributes) => ({
    ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    [SCORE]: { state, last_updated: "t1", attributes: { stat_kind: "optimization_score", ...attributes } },
  });
  const surfaces = (states) => {
    const card = build(states);
    const closed = collect(card.shadowRoot).join("\n");
    const title = (closed.match(/data-stat="score" title="([^"]*)"/) || [null, null])[1];
    const tile = card.shadowRoot.querySelector('[data-stat="score"]');
    if (tile) tile.dispatchEvent({ type: "click", stopPropagation() {} });
    const open = collect(card.shadowRoot).join("\n");
    const row = (key) => (open.match(new RegExp(`data-part="${key}"[\\s\\S]*?sb-text`)) || [""])[0];
    return { closed, open, title, row, headline: (closed.match(/hl-score[\s\S]*?hl-value">([^<]*)</) || [null, null])[1] };
  };
  const nullParts = surfaces(withScore("60", {
    envelope: null, machine: null, operation: 60, overall: 60,
    reasons: { envelope: "heat_loss_learning", machine: "cop_watch_learning" } }));
  check("a heat pump with no COP evidence is never 0/100 in the hover",
    !!nullParts.title && !/Heat pump: 0\/100/.test(nullParts.title) && !/House: 0\/100/.test(nullParts.title)
    && /Heat pump: — Not enough COP data yet/.test(nullParts.title)
    && /House: — Still learning the house's heat loss/.test(nullParts.title), nullParts.title);
  check("nor in the breakdown: a dash and the reason the coordinator named",
    /sb-na">— Not enough COP data yet/.test(nullParts.row("machine"))
    && /sb-na">— Still learning/.test(nullParts.row("envelope"))
    && !/0\/100/.test(nullParts.row("machine")) && !/sb-fill/.test(nullParts.row("machine")),
    nullParts.row("machine"));

  // #2816: a house grade says on hover what moves it off 50 and what the
  // metric is; one no driver moves a point is "typical", never reasonless.
  const drivenHouse = surfaces(withScore("60", {
    envelope: 35.2, machine: null, operation: 60, overall: 60,
    reasons: { machine: "cop_watch_learning" },
    envelope_drivers: [{ code: "loss_vs_typical", points: 0.0 },
      { code: "learned_heat_loss", points: -14.8 }, { code: "thermal_mass", points: 0.0 },
      { code: "not_a_code", points: 3.0 }] }));
  check("#2816: the house hover names each driver with its signed points, and the metric",
    /House: 35\/100 \(learned heat loss vs configured −15\)/.test(drivenHouse.title || "")
    && drivenHouse.title.includes(fn("STRINGS.en")["score.part_envelope"])
    && !/not_a_code|thermal-mass correction/.test(drivenHouse.title)
    && /sb-drivers">learned heat loss vs configured −15</.test(drivenHouse.open),
    drivenHouse.title);
  const typicalHouse = surfaces(withScore("60", {
    envelope: 50, machine: null, operation: 60, overall: 60,
    reasons: { machine: "cop_watch_learning" },
    envelope_drivers: [{ code: "loss_vs_typical", points: 0.2 }] }));
  check("#2816: a house no driver moves a point reads typical, with a reason all the same",
    /House: 50\/100 \(typical for its type and era\)/.test(typicalHouse.title || ""),
    typicalHouse.title);

  // R10-GRADE-DRIVERS: the heat-pump and Driving grades carry the house
  // grade's driver interface, and every score hover -- the headline's and each
  // breakdown row's -- carries both the metric and its current reasons.
  const EN = fn("STRINGS.en");
  const esc0 = fn("esc");
  const opDrivers = (dear) => [{ code: "cheap_hours", points: 70.4 },
    { code: "dear_hours", points: dear }, { code: "earlier_days", points: 0.0 }];
  const rowTitle = (s, key) => ((s.open.match(new RegExp(`data-part="${key}" title="([^"]*)"`)) || [null, ""])[1]);
  const driving = surfaces(withScore("62", {
    envelope: null, machine: 75, operation: 61.8, overall: 68,
    reasons: { envelope: "heat_loss_learning" },
    machine_drivers: [{ code: "cop_shortfall", points: -25.0 }],
    operation_drivers: opDrivers(-8.6) }));
  check("R10-GRADE-DRIVERS: the Driving hover lists each driver with its sign and weight, and the metric",
    /Driving: 62\/100 \(energy bought below the day's mean price \+70; energy bought above the day's mean price −9\)/.test(driving.title || "")
    && driving.title.includes(EN["score.part_operation"])
    && /energy bought above the day's mean price −9/.test(rowTitle(driving, "operation")),
    driving.title);
  check("R10-GRADE-DRIVERS: the heat-pump hover names its shortfall against its own history",
    /Heat pump: 75\/100 \(COP below its own history −25\)/.test(driving.title || "")
    && driving.title.includes(EN["score.part_machine"]), driving.title);
  const flipped = surfaces(withScore("62", {
    envelope: null, machine: 75, operation: 61.8, overall: 68,
    reasons: { envelope: "heat_loss_learning" },
    machine_drivers: [{ code: "cop_shortfall", points: -25.0 }],
    operation_drivers: opDrivers(8.6) }));
  check("R10-GRADE-DRIVERS perturbation: a driver's flipped sign flips its direction mark",
    /energy bought above the day's mean price \+9\)/.test(flipped.title || "")
    && !/energy bought above the day's mean price −9/.test(flipped.title || ""), flipped.title);
  const flat = surfaces(withScore("40", {
    envelope: 35.2, machine: null, operation: 0, overall: 0,
    reasons: { machine: "cop_watch_learning" },
    envelope_drivers: [{ code: "learned_heat_loss", points: -14.8 }],
    operation_drivers: [{ code: "cheap_hours", points: 0.0 }, { code: "dear_hours", points: 0.0 },
      { code: "earlier_days", points: 0.0 }] }));
  const flatNoOp = surfaces(withScore("40", {
    envelope: 35.2, machine: null, operation: 0, overall: 0,
    reasons: { machine: "cop_watch_learning" },
    envelope_drivers: [{ code: "learned_heat_loss", points: -14.8 }] }));
  check("R10-GRADE-DRIVERS null control: all-zero Driving drivers show the metric and no reason rows, House unchanged",
    /Driving: 0\/100 \(bought at the day's flat mean price\)/.test(flat.title || "")
    && !/energy bought/.test(flat.title || "")
    && flat.title.includes(EN["score.part_operation"])
    && rowTitle(flat, "envelope") === rowTitle(flatNoOp, "envelope")
    && /House: 35\/100 \(learned heat loss vs configured −15\)/.test(flat.title || ""), flat.title);
  const noDrive = surfaces(withScore("60", {
    envelope: null, machine: 60, operation: null, overall: 60,
    reasons: { envelope: "heat_loss_learning", operation: "no_scored_day" },
    machine_drivers: [{ code: "cop_shortfall", points: -40.0 }] }));
  check("R10-GRADE-DRIVERS: an ungraded Driving row says why and what no grade means",
    /Driving: — Waiting for the first scored day\./.test(noDrive.title || "")
    && /No grade means no priced day scored yet/.test(rowTitle(noDrive, "operation")), noDrive.title);
  const waiting = surfaces(withScore("60", {
    envelope: null, machine: null, operation: 60, overall: 60,
    reasons: { envelope: "heat_loss_learning", machine: "cop_watch_learning" },
    machine_drivers: [], operation_drivers: opDrivers(-10.4),
    machine_evidence: { required: 20, refused_frozen: 2, bands: [
      { outdoor_c: -3, hot_water: false, samples: 12 }, { outdoor_c: 0, hot_water: true, samples: 5 }] } }));
  check("R10-GRADE-DRIVERS: an ungraded heat pump shows samples per outdoor band against the requirement, and freeze refusals",
    /Heat pump: — Not enough COP data yet to watch the heat pump\. \(samples per outdoor band, 20 needed: −3 to 0 °C: 12 samples, 0 to 3 °C hot water: 5 samples; 2 refused while learning was frozen\)/.test(waiting.title || "")
    && /data-part="machine"[^>]*>[\s\S]*?sb-drivers">samples per outdoor band, 20 needed/.test(waiting.open)
    && /A band is watched once it holds 20 samples/.test(rowTitle(waiting, "machine")), waiting.title);
  check("R10-GRADE-DRIVERS: a negative evidence band uses the card's minus sign and its count carries a unit, in sv as well",
    !/(^|[ ,])-\d/.test((waiting.title || "").split("(").slice(-1)[0])
    && /−3 to 0 °C: 12 samples/.test(waiting.title || "")
    && (() => {
      vm.runInContext('setLanguage("sv")', ctx);
      try {
        return /−3 till 0 °C: 12 prov, 0 till 3 °C varmvatten: 5 prov/.test(
          fn("machineEvidence")({ required: 20, bands: [{ outdoor_c: -3, hot_water: false, samples: 12 }, { outdoor_c: 0, hot_water: true, samples: 5 }] }));
      } finally { vm.runInContext('setLanguage("en")', ctx); }
    })(), waiting.title);
  check("R10-GRADE-DRIVERS: every breakdown row's hover carries its metric and its current reasons",
    [driving, waiting, noDrive].every((s) => ["envelope", "machine", "operation"].every((k) => {
      const t = rowTitle(s, k);
      return t.includes(esc0(EN[`score.part_${k}`])) && /\((?:[^)]+)\)|— /.test(t.split("\n")[0]);
    })), JSON.stringify([driving, waiting, noDrive].map((s) => ["envelope", "machine", "operation"].map((k) => rowTitle(s, k)))));

  // One message everywhere. For every score input (a grade, or null with
  // each code the coordinator can publish for it), the headline, the hover
  // and the breakdown say one number or one reason. Never both, and never a
  // grade the input does not carry.
  const CODES = {
    envelope: ["no_house_model", "heat_loss_learning", "heat_loss_refit_disagrees"],
    machine: ["cop_unmeasurable", "cop_watch_learning"],
    operation: ["no_scored_day", "free_price_reset"],
  };
  const LABEL = { envelope: "House", machine: "Heat pump", operation: "Driving" };
  const walked = [];
  for (const key of Object.keys(CODES)) {
    for (const input of [42, ...CODES[key]]) {
      const attrs = { envelope: 70, machine: 80, operation: 90, reasons: {} };
      attrs[key] = typeof input === "number" ? input : null;
      if (typeof input !== "number") attrs.reasons[key] = input;
      // Overall is the mean of machine and operation, as the coordinator takes it.
      const driven = [attrs.machine, attrs.operation].filter((v) => v !== null);
      attrs.overall = driven.reduce((a, b) => a + b, 0) / driven.length;
      const got = surfaces(withScore(String(attrs.overall), attrs));
      const text = typeof input === "number" ? null : fn("STRINGS.en")[`score.reason_${input}`];
      const hover = (got.title || "").split(/\n| · /).find((l) => l.startsWith(`${LABEL[key]}:`)) || "";
      const row = got.row(key);
      const ok = got.headline === `${Math.round(attrs.overall)}/100` && (text === null
        ? hover.includes(`${LABEL[key]}: 42/100`) && /sb-val">42\/100/.test(row) && !/sb-na"/.test(row)
        : !!text && hover.includes(`— ${text}`) && row.includes(`sb-na">— ${text}`)
          && !/\d+\/100/.test(hover) && !/sb-val|sb-fill/.test(row));
      walked.push(`${key}=${input}`);
      check(`score input ${key}=${input}: headline, hover and breakdown say one thing`, ok,
        `${got.headline} | ${hover} | ${row}`);
    }
  }
  // The walk's own precondition: it drives every code the card has words
  // for, so a code added to the string table and not here is red.
  const worded = Object.keys(fn("STRINGS.en")).filter((k) => k.startsWith("score.reason_"))
    .map((k) => k.slice("score.reason_".length)).sort();
  const driven = [...Object.values(CODES).flat(), "first_scored_day"].sort();
  check("the walk drove every code the card has words for",
    walked.length === Object.values(CODES).reduce((n, c) => n + 1 + c.length, 0)
    && JSON.stringify(worded) === JSON.stringify(driven), `${walked.join(" ")} | ${worded}`);
  // No overall grade: the sensor stays `unknown` with its attributes, and no
  // surface invents a headline number for it.
  const unscored = surfaces(withScore("unknown", {
    envelope: 70, machine: null, operation: null, overall: null, waiting_for: "first_scored_day",
    reasons: { machine: "cop_watch_learning", operation: "no_scored_day", overall: "first_scored_day" } }));
  check("with no overall grade the headline shows no score at all",
    unscored.headline === null && unscored.title === null
    && !/class="score-breakdown"/.test(unscored.closed), `${unscored.headline} ${unscored.title}`);
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
}

// --- Scenario: reduced motion is honored (v4.2.0) ---------------------------
{
  reducedMotion.on = false;
  const animated = collect(build(
    mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)).shadowRoot).join("\n");
  check("the zoom controls fade by default",
    /transition: opacity 120ms/.test(animated));
  reducedMotion.on = true;
  const calm = collect(build(
    mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)).shadowRoot).join("\n");
  check("prefers-reduced-motion drops the fade",
    !/transition: opacity 120ms/.test(calm));
  reducedMotion.on = false;
}

// --- Scenario: localStorage keys carry the card's identity (v4.2.0) ---------
//
// Two cards can plot the same entities — different titles, different horizons
// — and a series hidden on one must not vanish from the other.
{
  const a = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    { title: "Upstairs" });
  const b = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    { title: "Downstairs", hours: 48 });
  check("cards with different config identities get different keys",
    a.legend.storageKey(a._config) !== b.legend.storageKey(b._config) &&
    a.legend.storageKey(a._config).includes("Upstairs") &&
    a.legend.storageKey(a._config).includes(DEFAULT_SPACE));
  a.legend.onChipClick({ stopPropagation(){}, currentTarget: {
    getAttribute: (k) => (k === "data-key" ? "outdoor" : null) } });
  const bReloaded = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    { title: "Downstairs", hours: 48 });
  check("a toggle on one card does not leak into the other",
    a.legend.hidden.outdoor === true && !bReloaded.legend.hidden.outdoor);

  // A pre-v4.2.0 key (no identity suffix) still loads, so an upgrade keeps
  // the user's saved toggles; writes then move to the new key.
  const legacySpace = "sensor.legacy_space_heating_plan";
  const legacyDhw = "sensor.legacy_dhw_heating_plan";
  store[`heatpump-optimizer-card:${legacySpace}:${legacyDhw}`] =
    JSON.stringify({ price: true });
  const legacy = build(mkStates(legacySpace, legacyDhw, true),
    { space_entity: legacySpace, dhw_entity: legacyDhw });
  check("a legacy storage key is still honoured after the upgrade",
    legacy.legend.hidden.price === true);
}

// --- Scenario: keyboard access to the plan slots (v4.2.0) -------------------
// D4-02 (#257): the editor is the DIALOG's. On the compact tile the lanes
// are a picture of the schedule (a tap there opens the dialog). So the
// keyboard surface below is driven on the expanded chart, and the checks
// that the tile offers no targets at all are just after it.
{
  const kb = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  const tileDump = collect(kb.shadowRoot).join("\n");
  check("the compact tile draws the schedule but offers no slot targets",
    /class="slot"/.test(tileDump) &&
    !/<rect class="slot[^"]*"[^>]*tabindex/.test(tileDump) &&
    !/class="slot-hit"/.test(tileDump),
    tileDump.match(/<rect class="slot[^>]*>/) || "no slot drawn");
  check("nor a focusable lane on the tile",
    /class="lane"/.test(tileDump) &&
    !/<rect class="lane"[^>]*tabindex/.test(tileDump),
    (tileDump.match(/<rect class="lane"[^>]*>/) || [""])[0]);
  kb.dialog.open();
  const editSvg = () => {
    const all = chartSvgs(kb.shadowRoot);
    return all[all.length - 1];
  };
  const kbDump = collect(kb.shadowRoot).join("\n");
  check("editable slots are focusable buttons with a spoken label",
    /<rect class="slot-hit" [^>]*tabindex="0"/.test(kbDump) &&
    /<rect class="slot-hit" [^>]*role="button"/.test(kbDump) &&
    /Press Enter for actions/.test(kbDump));
  check("the lanes are focusable add targets",
    /<rect class="lane" [^>]*tabindex="0"/.test(kbDump) &&
    /Press Enter to add a slot/.test(kbDump));
  check("an svg with focusable children is not role=img",
    /<svg viewBox="0 0 900[^>]*role="group"/.test(kbDump));

  const svg = editSvg();
  const slot = svg.querySelector(".slot-hit");
  check("there is a slot to drive", !!slot && slot.dataset.index !== undefined);
  const keydown = (target, key) => svg._listeners.keydown.forEach((f) =>
    f({ key, target, preventDefault(){}, stopPropagation(){} }));

  const kdBase = (docListeners.keydown || []).length;
  keydown(slot, "Enter");
  check("Enter on a slot opens the slot menu",
    !!kb.lanes.menu && /slot/.test(kb.lanes.menu.innerHTML));
  check("an open menu parks an Escape listener on the document",
    (docListeners.keydown || []).length === kdBase + 1);
  check("a keyboard-opened menu takes focus onto its button",
    document.activeElement &&
    document.activeElement.tagName === "BUTTON");
  kb.lanes.menu._listeners.keydown.forEach((f) =>
    f({ key: "Escape", stopPropagation(){} }));
  check("Escape dismisses the menu", kb.lanes.menu === null);
  check("and hands focus back to the slot it came from",
    document.activeElement === editSvg().querySelector(".slot-hit") ||
    (document.activeElement &&
      document.activeElement.classList.contains &&
      document.activeElement.classList.contains("slot-hit")));
  check("closing the menu releases its document Escape listener",
    (docListeners.keydown || []).length === kdBase);

  const channel = slot.dataset.channel;
  const before = (kb.manual.draft()[channel] || []).length;
  keydown(slot, "Delete");
  const after = (kb.manual.draft()[channel] || []).length;
  check("Delete removes the focused slot", before > 0 && after === before - 1);
  // The render that removed the slot destroyed the element holding focus;
  // the card must not let it fall to document.body. The slot is gone, so
  // its lane (or, failing that, the chart svg) is the logical successor.
  const active = document.activeElement;
  check("after Delete, focus lands on the lane or the chart, not the body",
    !!active && active !== document.body &&
    ((active.classList.contains("lane") &&
      active.dataset.channel === channel) ||
     active.tagName === "SVG"),
    active && `${active.tagName} class=${active.className}`);

  // A MOUSE-opened menu leaves focus on the chart, so the menu element
  // itself never sees the keydown: Escape is caught at the document while
  // the menu is open.
  const freshSvg = editSvg();
  const freshSlot = freshSvg.querySelector(".slot-hit");
  const freshRuns = kb.manual.draft()[freshSlot.dataset.channel] || [];
  const freshRun = freshRuns[Number(freshSlot.dataset.index)];
  kb.lanes.openMenu(freshSlot.dataset.channel,
    (freshRun.start + freshRun.end) / 2, 120, 300, freshSvg);
  check("a mouse-opened menu does not steal focus",
    !!kb.lanes.menu && document.activeElement !== kb.lanes.menu &&
    (document.activeElement === null ||
      document.activeElement.tagName !== "BUTTON"));
  fireDocument("keydown",
    { key: "Escape", stopPropagation(){}, preventDefault(){} });
  check("Escape closes a mouse-opened menu via the document listener",
    kb.lanes.menu === null);
  check("the document Escape listener is removed with the menu",
    (docListeners.keydown || []).length === kdBase);

  const lane = editSvg().querySelector(".lane");
  const laneChannel = lane.dataset.channel;
  const laneBefore = (kb.manual.draft()[laneChannel] || []).length;
  editSvg()._listeners.keydown.forEach((f) =>
    f({ key: "Enter", target: lane, preventDefault(){}, stopPropagation(){} }));
  check("Enter on a lane offers the menu there too", !!kb.lanes.menu);
  // Acting on the menu re-renders; focus must follow to the fresh lane.
  kb.lanes.menu._listeners.click.forEach((f) => f({
    target: kb.lanes.menu.querySelector("button"), stopPropagation(){} }));
  const laneActive = document.activeElement;
  check("a menu action returns focus to the lane in the fresh DOM",
    !!laneActive && laneActive !== document.body &&
    ((laneActive.classList.contains("lane") &&
      laneActive.dataset.channel === laneChannel) ||
     laneActive.tagName === "SVG"),
    laneActive && `${laneActive.tagName} class=${laneActive.className}`);
}

// --- Scenario: keyboard access to the setup page (v4.2.0) -------------------
{
  const TEMP = ["sensor", "number", "input_number"];
  const topo = {
    two_zone: false, dhw: false, valve_mode: "none",
    buffer: { volume_l: 500, is_store: true, max_temp: 70 },
    wood: { present: false },
    edges: [["heat_pump", "buffer_tank"], ["buffer_tank", "upper_zone"]],
    slots: [
      { key: "indoor_temp_entity", label: "Indoor temperature",
        place: "upper_zone", entity: "sensor.livingroom", domains: TEMP },
    ],
  };
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = topo;
  states["sensor.livingroom"] = {
    state: "21.0", attributes: { unit_of_measurement: "°C" } };
  const su = build(states);
  su._onCardClick({});
  su.dialog.page = "setup";
  su._render();
  const page = collect(su.shadowRoot).join("\n");
  check("setup rows are focusable buttons",
    /setup-hit[^>]*[\s\S]{0,120}?tabindex="0"/.test(page) &&
    /setup-hit[\s\S]{0,200}?role="button"/.test(page));
  check("the setup diagram is a group, not a flattened image",
    /setup-svg[\s\S]{0,200}?role="group"/.test(page));

  const hit = su.shadowRoot.querySelector(".setup-hit");
  hit._listeners.keydown.forEach((f) => f({ key: "Enter",
    currentTarget: hit, preventDefault(){}, stopPropagation(){} }));
  const picker = su.shadowRoot.querySelector(".setup-picker");
  check("Enter on a setup row opens the entity picker", !!picker);
  picker._listeners.keydown.forEach((f) =>
    f({ key: "Escape", stopPropagation(){} }));
  check("Escape closes the picker without assigning",
    !su.shadowRoot.querySelector(".setup-picker") && su.setup.pickerKey === null);
  // The close re-rendered the page, destroying the focused select; focus
  // must come back to the row the picker was opened from, re-located by
  // its data-key in the fresh DOM.
  check("Escape returns focus to the setup row it came from",
    !!document.activeElement &&
    document.activeElement.classList.contains("setup-hit") &&
    document.activeElement.dataset.key === "indoor_temp_entity",
    document.activeElement &&
      `${document.activeElement.tagName} class=${document.activeElement.className}`);
}

// --- Shared rig for the v5.1.4 setup-page scenarios (items A-F) -------------
// One topology with every box kind the reports touch: an open outdoor node,
// the heat-pump cabinet, a wood tank, a valve, two zones. Built here rather
// than reusing the layout editor's rig above, which is scoped to its own
// block and carries a catalog these scenarios have no use for.
const SETUP_TEMP = ["sensor", "number", "input_number"];
const setupTopo = (over) => ({
  two_zone: true, dhw: false, valve_mode: "manual",
  layout: "valve_upper_direct_slab", two_tank_modelled: false,
  buffer: { volume_l: 500, is_store: true, max_temp: 65 },
  wood: { present: true, volume_l: 750 },
  edges: [
    ["heat_pump", "buffer_tank"],
    ["buffer_tank", "mixing_valve"],
    ["mixing_valve", "upper_zone"],
    ["mixing_valve", "lower_zone"],
    ["wood_tank", "buffer_tank"],
  ],
  positions: {},
  slots: [
    { key: "indoor_temp_entity", label: "Indoor temperature",
      place: "upper_zone", entity: "sensor.livingroom", domains: SETUP_TEMP },
    { key: "lower_floor_temp_entity", label: "Lower floor temperature",
      place: "lower_zone", entity: null, domains: SETUP_TEMP },
    { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
      place: "buffer_tank", entity: "sensor.tank", domains: SETUP_TEMP },
    { key: "wood_tank_top_entity", label: "Wood tank top",
      place: "wood_tank", entity: null, domains: SETUP_TEMP },
    { key: "mixing_valve_target_entity", label: "Valve target",
      place: "mixing_valve", entity: null, domains: SETUP_TEMP },
    { key: "outdoor_temp_entity", label: "Outdoor temperature",
      place: "outdoor", entity: "sensor.outside", domains: SETUP_TEMP },
    { key: "heat_pump_switch_entity", label: "Heat pump switch",
      place: "heat_pump", entity: null,
      domains: ["switch", "input_boolean", "climate"] },
  ],
  ...(over || {}),
});
function mkSetup(over, extraStates) {
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = setupTopo(over);
  states["sensor.livingroom"] = {
    state: "21.3", attributes: { unit_of_measurement: "°C",
      friendly_name: "Living room" } };
  states["sensor.tank"] = {
    state: "47.5", attributes: { unit_of_measurement: "°C",
      friendly_name: "Buffer tank" } };
  states["sensor.outside"] = {
    state: "3.0", attributes: { unit_of_measurement: "°C",
      friendly_name: "Outside" } };
  Object.assign(states, extraStates || {});
  const c = build(states);
  c._onCardClick({});
  c.dialog.page = "setup";
  c._render();
  return c;
}
const setupPage = (over, extraStates) =>
  collect(mkSetup(over, extraStates).shadowRoot).join("\n");
const setupBox = (card, place) =>
  (card.layoutEditor.boxes || []).find((b) => b.place === place);
/** The row target for one slot: its own. A slot with no reading is
 * inside its box's folded block (R10-UX-SETUP); for it, the block's own
 * line is pressed first, so that the row exists to be found. Pressing through
 * the listener the element records is the same route a reader's click takes. */
const slotHit = (card, key) => {
  const find = () => card.shadowRoot.querySelectorAll(".setup-hit")
    .find((h) => h.dataset.key === key);
  const direct = find();
  if (direct) return direct;
  const fold = card.shadowRoot.querySelectorAll(".setup-fold-hit")
    .find((f) => (f.dataset.fold || "").split(",").includes(key));
  if (!fold) return null;
  (fold._listeners.click || []).forEach((f) =>
    f({ currentTarget: fold, preventDefault() {}, stopPropagation() {} }));
  return find();
};

// --- Scenario: a card carries no ink but its own outline -------------------
// v4.3.0's per-place silhouettes -- the heat pump's fan shroud, blades and
// hub, the louvres that scenario pinned, the house ridge, the wood tank's
// coil helix, the valve's bowtie -- are gone (R10-UX-SETUP). What the louvre
// scenario established was that no stroke landed in the cabinet's floor band;
// the statement the drawing now makes is the stronger one that no stroke
// lands anywhere on a card but its outline and its header rule.
{
  const page = setupPage();
  const stray = [];
  for (const g of page.split("<g>").slice(1)) {
    if (!/class="setup-box"/.test(g)) continue;
    // The type disc (R10-CARD-VOICE) is the one other ink a card wears, and
    // only inside its own group on the corner: cut it out, then any path
    // left -- classed or not -- is a stroke on the card itself.
    const body = g.replace(/<g class="type-badge[^"]*"[^>]*>[\s\S]*?<\/g><\/g>/, "");
    const paths = [...body.matchAll(/<path(?: class="([^"]*)")?/g)]
      .map((m) => m[1] || "(unclassed)")
      .filter((c) => c !== "setup-accent divider");
    if (paths.length) stray.push(paths.join(","));
  }
  check("a card carries its outline, its header rule and its corner disc, and no other ink",
    stray.length === 0, stray.join("; "));
  const cardR = vm.runInContext("SETUP_CARD_R", ctx);
  check("and its outline is one rounded card, at the product's radius",
    (page.match(/class="setup-box"/g) || []).length > 0 &&
    (page.match(/class="setup-box"/g) || []).length ===
      (page.match(new RegExp(`<rect class="setup-box"[^>]*rx="${cardR}"`, "g")) || []).length,
    `${(page.match(/class="setup-box"/g) || []).length} cards`);
}

// --- Scenario: the flow chevrons lie along their pipes (item B, v5.1.4) -----
// `pipeDeco` used to draw an axis-aligned glyph in both branches: a
// horizontal chevron for every cross-column pipe whatever its slope. Those
// pipes are cubics whose ends usually differ in height, so on most of them
// the arrow sat across the pipe at very nearly a right angle -- which is
// what the reporter saw. The glyph is now built from the curve's own unit
// tangent at its midpoint.
//
// Nothing below repeats the card's formula. The tangent is measured off the
// ACTUAL drawn path by central difference, so a chevron that agreed with a
// wrong derivation would still fail here.
{
  // Every pipe in the card's drawing, paired with the chevron on it.
  //
  // One asymmetry to respect: a cross-column pipe's cubic is written from
  // source to target, so the path runs with the water. A same-column pipe
  // is always written top to bottom whichever way the water goes, so its
  // flow direction has to come from the edge's own place names.
  const pipesOf = (card, html) => {
    const page = html || collect(card.shadowRoot).join("\n");
    const boxes = card.layoutEditor.boxes || [];
    const boxOf = (place) => boxes.find((b) => b.place === place);
    const re = new RegExp(
      // D4-s1-04: a pipe drawn while the editor is open also carries
      // tabindex/role/aria-label, the keyboard route onto the same
      // removeEdge a click already reaches -- optional here since this
      // helper also parses the non-editing drawing, which carries none.
      '<path class="setup-pipe([^"]*)" data-edge="([^"]+)"' +
      '(?:\\s+tabindex="[^"]*"\\s+role="[^"]*"\\s+aria-label="[^"]*")?\\s+' +
      'd="M\\s+(-?[\\d.]+)\\s+(-?[\\d.]+)\\s+(C|L)([^"]*)"\\s*/>' +
      '\\s*(?:<circle[^>]*/>\\s*<circle[^>]*/>)?' +
      '\\s*(?:<path class="setup-flow" d="M (-?[\\d.]+) (-?[\\d.]+) ' +
      'L (-?[\\d.]+) (-?[\\d.]+) L (-?[\\d.]+) (-?[\\d.]+)"\\s*/>)?',
      "g");
    const out = [];
    let m;
    while ((m = re.exec(page)) !== null) {
      const n = (v) => Number(v);
      const rest = (m[6].match(/-?[\d.]+/g) || []).map(Number);
      const cubic = m[5] === "C";
      const p0 = [n(m[3]), n(m[4])];
      const p1 = cubic ? [rest[0], rest[1]] : null;
      const p2 = cubic ? [rest[2], rest[3]] : null;
      const p3 = cubic ? [rest[4], rest[5]] : [rest[0], rest[1]];
      const [srcPlace, dstPlace] = m[2].split(">");
      const src = boxOf(srcPlace);
      const dst = boxOf(dstPlace);
      // True when the path was written against the water: only ever the
      // same-column case, and only when the source box is the lower one.
      const flipped = !cubic && !!src && !!dst && src.y > dst.y;
      out.push({
        edge: m[2], cls: m[1], cubic, p0, p1, p2, p3, flipped,
        chevron: m[8] === undefined ? null : {
          tail1: [n(m[7]), n(m[8])],
          apex: [n(m[9]), n(m[10])],
          tail2: [n(m[11]), n(m[12])],
        },
      });
    }
    return out;
  };
  // The drawn path at t (t running along the PATH), and its tangent there
  // from the drawn control points -- the curve's real direction, not a
  // restatement of the card's algebra. Differentiated exactly: a central
  // difference at h = 1e-6 carries ~eps*|y|/h = 3e-8 of rounding on a level
  // pipe at y = 140. That is past the 1e-9 the level case is held to and
  // cancelled only at the coordinates the old fixtures happened to have
  // (found by R10-CARD-VOICE, whose taller cards moved them).
  const at = (p, t) => {
    if (!p.cubic) {
      return [p.p0[0] + (p.p3[0] - p.p0[0]) * t,
        p.p0[1] + (p.p3[1] - p.p0[1]) * t];
    }
    const u = 1 - t;
    return [0, 1].map((i) =>
      u * u * u * p.p0[i] + 3 * u * u * t * p.p1[i] +
      3 * u * t * t * p.p2[i] + t * t * t * p.p3[i]);
  };
  // The direction the WATER moves at the pipe's midpoint.
  const flowAtMid = (p) => {
    const sign = p.flipped ? -1 : 1;
    // B'(1/2) = 3/4 (P1 - P0) + 3/2 (P2 - P1) + 3/4 (P3 - P2); a line's is P3 - P0.
    return [0, 1].map((i) => sign * (p.cubic
      ? 0.75 * (p.p1[i] - p.p0[i]) + 1.5 * (p.p2[i] - p.p1[i]) +
        0.75 * (p.p3[i] - p.p2[i])
      : p.p3[i] - p.p0[i]));
  };
  // How well the chevron's axis agrees with the flow there: +1 is "points
  // exactly down the pipe", 0 "crosses it at a right angle", -1 "points
  // back up it". This is the number the bug got wrong.
  const report = (p) => {
    const mid = at(p, 0.5);
    const d = [p.chevron.apex[0] - mid[0], p.chevron.apex[1] - mid[1]];
    const T = flowAtMid(p);
    const dn = Math.hypot(d[0], d[1]);
    const tn = Math.hypot(T[0], T[1]);
    return {
      mid, d, dn, T,
      cos: (d[0] * T[0] + d[1] * T[1]) / (dn * tn),
      // The chord midpoint, which is where the glyph is anchored. For this
      // cubic the two coincide exactly -- the two 40-unit handles cancel --
      // and that is worth pinning, because the anchoring assumes it.
      chord: [(p.p0[0] + p.p3[0]) / 2, (p.p0[1] + p.p3[1]) / 2],
    };
  };
  const near = (a, b, eps) => Math.abs(a - b) <= (eps === undefined ? 1e-6 : eps);
  const byEdge = (list, e) => list.find((p) => p.edge === e);

  // The five orientations, each on a real pipe of a real drawing. Downhill
  // comes from the default rig; the uphill, flat, near-horizontal and
  // vertical cases are built, not found. The flat case has to be built
  // (R10-UX-SETUP). A cross-column pipe is level only when its two boxes have
  // equal heights AND equal tops. And one box's height now depends on how
  // many lines its labels wrap to, so no two boxes in any fixture are level
  // by accident any more. Its positions are solved from the measured heights
  // -- a levelling picked by hand would go stale the next time a label wraps.
  const rig = mkSetup();
  const cross = pipesOf(rig);
  const upCard = mkSetup({
    edges: [["wood_tank", "heat_pump"], ["heat_pump", "buffer_tank"]] });
  const downCard = mkSetup({
    edges: [["heat_pump", "wood_tank"], ["heat_pump", "buffer_tank"]] });
  // Solved from the measured heights like the flat case below: hand-picked
  // positions went steep the day the cards grew their Configure buttons
  // (R10-CARD-VOICE). The far end sits 1 unit below the near one.
  const tiltCard = (() => {
    const probe = mkSetup({ edges: [["heat_pump", "buffer_tank"]] });
    const a = setupBox(probe, "heat_pump");
    const b = setupBox(probe, "buffer_tank");
    const yB = 120 + a.h / 2 - b.h / 2 + 1;
    return mkSetup({ edges: [["heat_pump", "buffer_tank"]],
      positions: { heat_pump: [16, 120], buffer_tank: [260, yB] } });
  })();
  const flatCard = (() => {
    const probe = mkSetup({ edges: [["heat_pump", "buffer_tank"]] });
    const a = setupBox(probe, "heat_pump");
    const b = setupBox(probe, "buffer_tank");
    const yB = 100 + a.h / 2 - b.h / 2;
    return mkSetup({ edges: [["heat_pump", "buffer_tank"]],
      positions: { heat_pump: [16, 100], buffer_tank: [260, yB] } });
  })();
  // Uphill is built the same way (R10-CARD-VOICE): with every card ending in
  // its Configure button the default rig's uphill pipe lands 40+ units
  // steeper than its handles, past the band below. Solved so the far end
  // sits 40 units above the near one.
  const upCross = (() => {
    const probe = mkSetup({ edges: [["heat_pump", "buffer_tank"]] });
    const a = setupBox(probe, "heat_pump");
    const b = setupBox(probe, "buffer_tank");
    const yB = 200 + a.h / 2 - b.h / 2 - 40;
    return mkSetup({ edges: [["heat_pump", "buffer_tank"]],
      positions: { heat_pump: [16, 200], buffer_tank: [260, yB] } });
  })();

  const cases = [
    ["downhill cross-column", byEdge(cross, "heat_pump>buffer_tank")],
    ["uphill cross-column", byEdge(pipesOf(upCross), "heat_pump>buffer_tank")],
    ["flat cross-column", byEdge(pipesOf(flatCard), "heat_pump>buffer_tank")],
    ["near-horizontal cross-column",
      byEdge(pipesOf(tiltCard), "heat_pump>buffer_tank")],
    ["vertical, water flowing down",
      byEdge(pipesOf(downCard), "heat_pump>wood_tank")],
    ["vertical, water flowing up",
      byEdge(pipesOf(upCard), "wood_tank>heat_pump")],
  ];
  // The set is only worth anything if the orientations really differ, so
  // state each one's slope and insist the family covers the ground.
  const slopes = [];
  for (const [name, p] of cases) {
    if (!p || !p.chevron) {
      check(`${name}: the pipe is drawn with a chevron`, false,
        p ? "pipe drawn without one" : "pipe not found");
      continue;
    }
    const r = report(p);
    const dy = r.T[1] / Math.hypot(r.T[0], r.T[1]);
    slopes.push({ name, dy });
    check(`${name}: the chevron points down the pipe, not across it`,
      near(r.cos, 1, 1e-6) && near(r.dn, 2, 1e-3),
      `flow direction (${r.T.map((v) => v.toFixed(2))}), ` +
      `cos=${r.cos.toFixed(9)}, |apex-mid|=${r.dn.toFixed(4)}`);
    check(`${name}: it is anchored on the pipe's own midpoint`,
      near(r.mid[0], r.chord[0], 1e-6) && near(r.mid[1], r.chord[1], 1e-6),
      `curve mid ${r.mid} vs chord mid ${r.chord}`);
    // The tails straddle the axis 3 units back and 3 to each side, so the
    // glyph is the same arrowhead as before -- just rotated into frame.
    const tm = [(p.chevron.tail1[0] + p.chevron.tail2[0]) / 2,
      (p.chevron.tail1[1] + p.chevron.tail2[1]) / 2];
    const span = Math.hypot(p.chevron.tail1[0] - p.chevron.tail2[0],
      p.chevron.tail1[1] - p.chevron.tail2[1]);
    const reach = Math.hypot(tm[0] - p.chevron.apex[0],
      tm[1] - p.chevron.apex[1]);
    check(`${name}: the arrowhead keeps its 5-long, 6-wide proportions`,
      near(reach, 5, 1e-3) && near(span, 6, 1e-3),
      `apex-to-tailmid ${reach.toFixed(4)}, span ${span.toFixed(4)}`);
    // ...and it is a chevron, not a spike: the two tails are on opposite
    // sides of the axis.
    const nrm = [-r.T[1], r.T[0]];
    const side = (pt) => (pt[0] - r.mid[0]) * nrm[0] + (pt[1] - r.mid[1]) * nrm[1];
    check(`${name}: its two tails sit on opposite sides of the axis`,
      side(p.chevron.tail1) * side(p.chevron.tail2) < 0,
      `${side(p.chevron.tail1).toFixed(3)} and ` +
      `${side(p.chevron.tail2).toFixed(3)}`);
  }
  // Genuinely different orientations, not one orientation spelled six ways.
  // `dy` here is the flow direction's vertical component once normalised:
  // +1 straight down, -1 straight up, 0 dead level.
  const vy = slopes.map((x) => x.dy);
  const seen = (lo, hi) => vy.some((v) => v > lo && v < hi);
  check("the six cases really are six different slopes",
    slopes.length === 6 &&
    vy.some((v) => near(v, 1, 1e-9)) &&   // straight down
    vy.some((v) => near(v, -1, 1e-9)) &&  // straight up
    vy.some((v) => near(v, 0, 1e-9)) &&   // dead level
    seen(0.02, 0.5) &&                  // barely tilted
    seen(0.5, 0.999) &&                 // steeply down, but not vertical
    seen(-0.999, -0.5) &&               // steeply up, but not vertical
    new Set(vy.map((v) => v.toFixed(4))).size === 6,
    slopes.map((x) => `${x.name}=${x.dy.toFixed(4)}`).join("; "));

  // (2) The bug itself. A horizontal glyph on a sloped pipe puts the apex on
  //     the midpoint's own horizontal, and on the steepest pipe of the
  //     drawing that is nearly 90 degrees away from the pipe.
  const steep = byEdge(cross, "wood_tank>buffer_tank");
  const steepR = report(steep);
  const degrees = Math.acos(Math.max(-1, Math.min(1, steepR.cos))) * 180 / Math.PI;
  // 0.05 degrees, not zero: the card rounds the glyph's coordinates to
  // three decimals, which at a radius of 2 units is worth about 0.014
  // degrees of slack. The bug being excluded is 87 degrees wide.
  check("a steep pipe's chevron is no longer drawn horizontally",
    !near(steepR.d[1], 0, 1e-3) && degrees < 0.05,
    `dy=${(steep.p3[1] - steep.p0[1]).toFixed(1)}: apex is ` +
    `${steepR.d[1].toFixed(3)} off the midpoint's horizontal and ` +
    `${degrees.toFixed(6)} degrees off the tangent`);
  // The old code wrote `M mx-3s my-3 L mx+2s my L mx-3s my+3`, apex on the
  // midpoint's own y. Nowhere in the drawing now.
  const axisAligned = cross.filter((p) =>
    p.chevron && p.cubic &&
    Math.abs(p.p3[1] - p.p0[1]) > 1 &&
    near(p.chevron.apex[1], (p.p0[1] + p.p3[1]) / 2, 1e-3));
  check("no sloped pipe carries an axis-aligned chevron any more",
    axisAligned.length === 0, axisAligned.map((p) => p.edge).join(", "));

  // (3) What is left of the two suppressions. The valve's bowtie accent --
  // whose apex the chevron on the pipe into the valve used to merge with --
  // went with the silhouette vocabulary (R10-UX-SETUP), so a same-column
  // pipe carries its chevron like every other one.
  const intoValve = byEdge(cross, "buffer_tank>mixing_valve");
  check("a same-column pipe into the mixing valve carries its chevron too",
    !!intoValve && !!intoValve.chevron &&
    intoValve.p0[0] === intoValve.p3[0],
    intoValve ? JSON.stringify(intoValve.chevron) : "pipe not found");
  // An invalid pipe is drawn to be rejected, and an arrow on it would
  // endorse a connection the model refuses.
  const ed = mkSetup();
  ed.layoutEditor.edit = { active: true,
    edges: setupTopo().edges.map((e) => e.slice()),
    positions: {}, invalid: ["heat_pump>buffer_tank"], match: null,
    drag: null, verdict: null };
  ed.layoutEditor.refresh();
  const canvas = ed.shadowRoot.querySelector(".setup-canvas");
  const editedHtml = (canvas && canvas.innerHTML) || "";
  const painted = [...editedHtml.matchAll(
    /<path class="layout-pipe-paint([^"]*)"[^>]*\/>([\s\S]*?)<path class="layout-pipe-hit" data-hit-edge="([^"]+)"/g
  )].map((m) => ({ cls: m[1], deco: m[2], edge: m[3] }));
  const bad = painted.filter((p) => / invalid/.test(p.cls));
  const good = painted.find((p) => p.edge === "mixing_valve>lower_zone");
  check("an invalid pipe still carries dots but no chevron",
    bad.length === 1 && bad[0].edge === "heat_pump>buffer_tank" &&
    (bad[0].deco.match(/class="setup-pipe-dot"/g) || []).length === 2 &&
    !/class="setup-flow"/.test(bad[0].deco) &&
    !!good && /class="setup-flow"/.test(good.deco),
    `${bad.length} invalid pipes; deco ${bad.map((p) => p.deco.trim()).join(",")}`);

  // (4) Direction, stated the plain way: the apex is on the downstream side.
  for (const [name, p] of cases) {
    if (!p || !p.chevron) continue;
    const mid = at(p, 0.5);
    const far = p.flipped ? p.p0 : p.p3;
    const toEnd = [far[0] - mid[0], far[1] - mid[1]];
    const d = [p.chevron.apex[0] - mid[0], p.chevron.apex[1] - mid[1]];
    check(`${name}: the apex is on the downstream side of the midpoint`,
      d[0] * toEnd[0] + d[1] * toEnd[1] > 0,
      `apex offset ${d.map((v) => v.toFixed(3))} vs travel ` +
      `${toEnd.map((v) => v.toFixed(3))}`);
  }
}

// --- Scenario: the boxes have room to breathe (item C, v5.1.4) -------------
// Titles and slot rows started at x+10 and right-anchored values ended at
// x+190, against contour walls at x+2 and x+w-2: eight viewBox units of
// air, which at desktop width reads as text pressed against the wall it is
// inside. `SETUP_PAD` is now 16, so the margin is 14 units on both sides.
//
// The point of the change is that NOTHING ELSE moved. Box width, the three
// column abscissae, the viewBox and the row arithmetic that sets `b.h` are
// all as shipped. That is why the drawing's only literal geometry pin
// (`<rect class="setup-box" x="430" y="360"`, the moved-box test above)
// still reads true and did not have to be rewritten.
{
  const card = mkSetup();
  const page = collect(card.shadowRoot).join("\n");
  const boxes = card.layoutEditor.boxes || [];
  const PAD = 16;
  const COLW = 200;

  // (1) Nothing that was pinned moved.
  check("the columns, the box width and the viewBox are untouched",
    boxes.every((b) => b.w === COLW) &&
    boxes.every((b) => [16, 260, 504].includes(b.x)) &&
    /viewBox="0 0 720 \d+"/.test(page),
    `widths ${[...new Set(boxes.map((b) => b.w))]}, ` +
    `columns ${[...new Set(boxes.map((b) => b.x))].sort((a, c) => a - c)}, ` +
    `viewBox ${(/viewBox="([^"]*)"/.exec(page) || [])[1]}`);
  // b.h = 24 + 8 + 17 * drawn rows, still: how many ROWS the box holds
  // drives its height, and the padding and the caption wrapping that follows
  // from it may not change how many rows there are. A row is one line of a
  // label (a wrapped label is two), a caption line, or the folded block's
  // chip line. Counted off the drawing, so a label that started wrapping
  // differently would show up here as a height that no longer matches its
  // own content.
  const topo = setupTopo();
  const groups = page.split('<rect class="setup-box"').slice(1);
  const perBox = groups.map((g) => {
    const m = /^[^>]*x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"\s*height="([\d.]+)"/
      .exec(g);
    return {
      x: m && Number(m[1]), y: m && Number(m[2]),
      w: m && Number(m[3]), h: m && Number(m[4]),
      // The Configure button's own page-name lines are the button's, not
      // the box's rows: cut its text out before counting.
      rows: (g.replace(/<text class="setup-chip-page"[\s\S]*?<\/text>/g, "")
        .match(/<tspan(?! class="setup-value")/g) || []).length +
        (g.match(/<text class="setup-slot extra[" ]/g) || []).length,
      buttons: (g.match(/class="setup-chip-hit"/g) || []).length,
      buttonH: Number((/<rect class="setup-chip" [^>]*height="([\d.]+)"/.exec(g) || [])[1]),
    };
  });
  // Plus the Configure button every card ends with (R10-CARD-VOICE): its
  // own height, which grows by a line when the page name wraps, and two
  // units below the last row's band.
  const chipH = vm.runInContext("SETUP_CHIP_H", ctx);
  const chipLine = vm.runInContext("SETUP_CHIP_LINE", ctx);
  const heightWrong = perBox.filter((b) =>
    b.buttons !== 1 || (b.buttonH - chipH) % chipLine !== 0 ||
    b.h !== 24 + b.rows * 17 + 8 + b.buttonH + 2);
  check("the row arithmetic that sets each box height is unchanged",
    perBox.length === boxes.length && heightWrong.length === 0,
    `${perBox.length} boxes; ` + perBox.map((b) =>
      `${b.x},${b.y} h=${b.h} rows=${b.rows}`).join("; "));
  // ...and nothing is drawn past the bottom of its own card. A box's height
  // follows what it draws. So a row the height pass forgets (the folded
  // block's own count line, when it wraps to two) leaves the last caption
  // hanging outside the card (R10-UX-SETUP, found by the P9 grid's clipping
  // check at a narrow width).
  const overBottom = [];
  for (const g of page.split('<rect class="setup-box"').slice(1)) {
    const m = /^[^>]*x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"\s*height="([\d.]+)"/.exec(g);
    if (!m) continue;
    const bottom = Number(m[2]) + Number(m[4]);
    const ys = [...g.matchAll(/ y="([\d.]+)"/g)].map((t) => Number(t[1]));
    const low = Math.max(...ys);
    if (low + 3 > bottom) {
      overBottom.push(`${m[1]},${m[2]}: last baseline ${low} vs card bottom ${bottom}`);
    }
  }
  check("every row is drawn inside the card that sizes itself around it",
    overBottom.length === 0, overBottom.join("; "));
  check("the carrier rects are still written at the column abscissae",
    /<rect class="setup-box" x="16" y="16" width="200"/.test(page),
    (/<rect class="setup-box"[^>]*>/.exec(page) || [])[0]);

  // (2) The padding itself, measured against the contour walls the boxes
  //     are actually painted with (x+2 and x+w-2).
  const titles = [...page.matchAll(/<text class="setup-title" x="([\d.]+)"/g)]
    .map((m) => Number(m[1]));
  const labels = [...page.matchAll(/<text class="setup-slot[^"]*" x="([\d.]+)"/g)]
    .map((m) => Number(m[1]));
  const values = [...page.matchAll(
    /<tspan class="setup-value" x="([\d.]+)"/g)].map((m) => Number(m[1]));
  const cols = [...new Set(boxes.map((b) => b.x))].sort((a, b) => a - b);
  const leftGaps = [...new Set([...titles, ...labels])]
    .map((x) => x - (cols.reduce((best, c) => (x - c >= 0 && x - c < x - best
      ? c : best), -1e9) + 2));
  const rightGaps = [...new Set(values)].map((x) => {
    const c = cols.reduce((best, cc) => (x - cc >= 0 && x - cc < x - best
      ? cc : best), -1e9);
    return c + COLW - 2 - x;
  });
  check("every title and every row label clears the left wall by 14 units",
    titles.length > 0 && labels.length > 0 &&
    leftGaps.every((g) => g === 14),
    `text at x ${[...new Set([...titles, ...labels])].sort((a, b) => a - b)}, ` +
    `gaps ${[...new Set(leftGaps)]}`);
  check("every right-anchored value clears the right wall by 14 units",
    values.length > 0 && rightGaps.every((g) => g === 14),
    `values anchored at ${[...new Set(values)].sort((a, b) => a - b)}, ` +
    `gaps ${[...new Set(rightGaps)]}`);
  // Both are a real widening, not a shuffle: main put text 8 units off the
  // wall on both sides.
  check("that is a widening on both sides, not a shift",
    leftGaps.every((g) => g > 8) && rightGaps.every((g) => g > 8) &&
    leftGaps.every((g) => g <= 16) && rightGaps.every((g) => g <= 16));
  // The rule under a title starts where the title starts, or it reads as a
  // second, contradictory margin.
  const dividers = [...page.matchAll(
    /<path class="setup-accent divider" d="M ([\d.]+) [\d.]+ L ([\d.]+)/g)];
  check("the header rules start on the title's own left margin",
    dividers.length > 0 &&
    dividers.every((m) => cols.includes(Number(m[1]) - PAD)),
    dividers.map((m) => `${m[1]}->${m[2]}`).join(", "));

  // (3) The hit targets still cover the rows they belong to. A row that
  //     stops responding to the pointer is a worse regression than cramped
  //     text, so this is checked per row rather than in aggregate.
  const pairs = [...page.matchAll(new RegExp(
    '<text class="setup-slot" x="([\\d.]+)" y="([\\d.]+)">' +
    '((?:<tspan(?! class="setup-value")[^>]*>[^<]*</tspan>)+)' +
    '<tspan class="setup-value" x="([\\d.]+)"[^>]*' +
    'text-anchor="end">([^<]*)</tspan></text>\\s*' +
    '<rect class="setup-hit" data-key="([^"]+)"[^>]*?' +
    'x="([\\d.]+)" y="([\\d.]+)" width="([\\d.]+)"\\s*height="([\\d.]+)"',
    "g"))].map((m) => ({
      labelX: Number(m[1]), baseline: Number(m[2]), label: m[3],
      valueX: Number(m[4]), value: m[5], key: m[6],
      x: Number(m[7]), y: Number(m[8]), w: Number(m[9]), h: Number(m[10]),
    }));
  const configured = topo.slots.filter((x) => x.entity).length;
  check("every configured slot is matched with its own hit rect",
    pairs.length === configured,
    `${pairs.length} of ${configured} configured slots`);
  // 12px text: the cap line sits about 8.7 units above the baseline and the
  // descenders about 2.6 below, so a rect that spans that band covers every
  // glyph in the row as well as the gap between label and value.
  const uncovered = pairs.filter((r) =>
    !(r.x <= r.labelX && r.x + r.w >= r.valueX &&
      r.y <= r.baseline - 9 && r.y + r.h >= r.baseline + 3));
  check("and every hit rect covers its row's text from label to value",
    uncovered.length === 0,
    uncovered.map((r) =>
      `${r.key}: rect x${r.x}..${r.x + r.w} y${r.y}..${r.y + r.h} ` +
      `vs text x${r.labelX}..${r.valueX} baseline ${r.baseline}`).join("; "));
  // The rects are inset inside their box and off their neighbours, so the
  // focus ring drawn on them (item F) has all four sides on screen.
  const boxOf = (r) => boxes.find((b) => b.x + 4 === r.x);
  check("the hit rects sit inside the box, clear of the contour",
    pairs.every((r) => {
      const b = boxOf(r);
      return b && r.x > b.x + 2 && r.x + r.w < b.x + COLW - 2;
    }),
    pairs.map((r) => `${r.key} x${r.x}+${r.w}`).join("; "));
  const sameBox = {};
  for (const r of pairs) (sameBox[r.x] ||= []).push(r);
  const touching = [];
  for (const list of Object.values(sameBox)) {
    const sorted = list.slice().sort((a, b) => a.y - b.y);
    for (let i = 1; i < sorted.length; i++) {
      const gap = sorted[i].y - (sorted[i - 1].y + sorted[i - 1].h);
      if (gap < 1) touching.push(`${sorted[i - 1].key}/${sorted[i].key}=${gap}`);
    }
  }
  check("and neighbouring rows do not touch, so neither do their rings",
    touching.length === 0, touching.join(", "));

  // A block that is OPEN draws its own count line and its chip AND the rows
  // it stands for, so its box is three rows taller than the folded one. When
  // the fold was first written the height was computed for the FOLDED state
  // whatever the block's state was, and the last caption fell outside the
  // card. The P9 grid's clipping check found it on the cell that opens a
  // block. Opening one is what reaches the branch.
  {
    const c = mkSetup();
    c.setup.unsetOpen.add("wood_tank_top_entity");
    c._render();
    const opened = collect(c.shadowRoot).join("\n");
    const g = opened.split("<g>")
      .find((x) => x.includes("Wood furnace tank")) || "";
    // Anchored on the carrier rect: the box's <g> opens with its <title>
    // (R10-CARD-VOICE's accessible name), not with the rect.
    const m = /<rect class="setup-box"[^>]*? x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"\s*height="([\d.]+)"/
      .exec(g);
    const bottom = m ? Number(m[2]) + Number(m[4]) : 0;
    const ys = [...g.matchAll(/ y="([\d.]+)"/g)].map((t) => Number(t[1]));
    check("a block that is open sizes its box for the rows it now draws",
      !!m && /setup-slot empty/.test(g) && ys.length > 0 &&
      Math.max(...ys) + 3 <= bottom,
      m ? `${ys.length} baselines, last ${Math.max(...ys)} vs card bottom ${bottom}`
        : "no card drawn");
  }

  // (4) The outdoor node keeps no special treatment. An earlier ruling left
  //     its open composition (no walls, a tray baseline, a cloud) as
  //     shipped. The owner's 2026-10-14 acceptance supersedes it by name
  //     ("the sketchy hand-drawn boxes"), so the box is now the same card as
  //     every other one. What is pinned here is that it is drawn by the same
  //     code with the same numbers, not that it is drawn differently.
  const outdoorCard = /<rect class="setup-box" x="16" y="16" width="200"\s*height="([\d.]+)" rx="([\d.]+)"/.exec(page);
  check("the outdoor node is the same card as every other box",
    !!outdoorCard &&
    Number(outdoorCard[2]) === vm.runInContext("SETUP_CARD_R", ctx),
    outdoorCard ? `rx=${outdoorCard[2]}` : "no card at column 0 row 0");
  // ...and it is still an OPEN composition: no header rule, no side walls,
  // no closing Z on the tray.
  const outdoorBox = boxes.find((b) => b.place === "outdoor");
  const outdoorGroup = page.slice(
    page.indexOf("kind-outdoor"),
    page.indexOf("<g", page.indexOf("kind-outdoor")));
  check("the outdoor node still has no walls and no header rule",
    !!outdoorBox && outdoorBox.x === 16 && outdoorBox.y === 16 &&
    !/setup-accent divider/.test(outdoorGroup) &&
    !/\bZ"/.test((/kind-outdoor"\s+d="([^"]*)"/.exec(page) || ["", ""])[1]),
    outdoorGroup.slice(0, 160).replace(/\s+/g, " "));
}

// --- Scenario: the solar row's label and value never collide (item D) -------
// With no radiation probe the plan still has irradiance -- from Open-Meteo
// or from the weather forecast -- and the row says so: "123 W/m² ·
// Open-Meteo", right-anchored in the same 200-unit row as its label. The
// old rule sized the label by COUNTING CHARACTERS of the value ("longer
// than 10 characters, allow the label 15"), which prices an "i" and a "W"
// alike and never looked at the value's rendered width at all. On the
// reporter's install the two strings ran through each other.
//
// Both strings are measured now. The value is priced first, the label gets
// what is left, and only the LABEL is ever ellipsized. When the label
// would be squeezed below legibility the VALUE gives up its provenance tag
// instead, never a digit of the reading.
{
  const INNER = vm.runInContext("SETUP_COL_W - 2 * SETUP_PAD", ctx);
  const GAP = vm.runInContext("SETUP_ROW_GAP", ctx);
  const MINLABEL = vm.runInContext("SETUP_MIN_LABEL_W", ctx);
  const w = (s, bold) =>
    vm.runInContext(`setupTextW(${JSON.stringify(s)}, 12, ${!!bold})`, ctx);
  const fit = (label, alts) => vm.runInContext(
    `fitSlotRow(${JSON.stringify(label)}, ${JSON.stringify(alts)}, ` +
    `${INNER}, 12)`, ctx);
  // Every spelling of the fallback the card can actually produce, at both
  // ends of the reading's length, in both languages, plus the ordinary
  // rows it shares the drawing with.
  const cases = [
    ["Solar radiation", ["1000 W/m² · Open-Meteo", "1000 W/m²"]],
    ["Solar radiation", ["123 W/m² · Open-Meteo", "123 W/m²"]],
    ["Solar radiation", ["0 W/m² · Open-Meteo", "0 W/m²"]],
    ["Solar radiation", ["123 W/m² · weather forecast", "123 W/m²"]],
    ["Solar radiation", ["1000 W/m² · weather forecast", "1000 W/m²"]],
    ["Solinstrålning", ["1000 W/m² · väderprognos", "1000 W/m²"]],
    ["Solinstrålning", ["1000 W/m² · Open-Meteo", "1000 W/m²"]],
    ["Solar radiation", ["(not configured)"]],
    ["Outdoor temperature", ["unavailable"]],
    ["Lower floor temperature", ["21.3 °C"]],
    ["Buffer tank temperature", ["47.5 °C"]],
    ["Valve target", ["1000 W/m² · Open-Meteo", "1000 W/m²"]],
    ["Hot water temperature",
      ["a sensor whose state is a whole sentence about the weather"]],
  ];
  const collisions = [];
  const cutReadings = [];
  const dropped = [];
  const rows = [];
  for (const [label, alts] of cases) {
    const f = fit(label, alts);
    const lw = w(f.lines[0], false);
    const vw = w(f.value, true);
    rows.push(`${JSON.stringify(label)} + ${JSON.stringify(alts[0])} -> ` +
      `${lw.toFixed(1)}+${vw.toFixed(1)}=${(lw + vw).toFixed(1)}/${INNER}`);
    if (lw + vw + GAP > INNER + 1e-9 ||
        f.lines.some((l) => w(l, false) > INNER + 1e-9)) {
      collisions.push(`${label} | ${f.lines[0]} + ${f.value} = ` +
        `${(lw + vw).toFixed(2)} > ${INNER - GAP}`);
    }
    // R10-UX-SETUP: the label WRAPS instead of being cut, so the whole of it
    // is on the row's own lines.
    if (f.lines.join(" ") !== label) {
      dropped.push(`${label} -> ${JSON.stringify(f.lines)}`);
    }
    // The reading itself is never cut. Whatever spelling the row settles
    // on must still open with the same number the longest one did.
    const num = /^[\d.]+/.exec(alts[0]);
    if (num && !f.value.startsWith(num[0])) {
      cutReadings.push(`${alts[0]} -> ${f.value}`);
    }
  }
  check("no slot row's label and value can overlap, at any real length",
    collisions.length === 0, collisions.join("; ") || rows.join("\n    "));
  check("and the reading itself is never what gets cut",
    cutReadings.length === 0, cutReadings.join("; "));
  check("and the label is never cut either, at any real length",
    dropped.length === 0, dropped.join("; "));

  // The specific report: the longest fallback the card can write, beside
  // the label it shares its row with.
  const worst = fit("Solar radiation",
    ["1000 W/m² · weather forecast", "1000 W/m²"]);
  const worstL = w(worst.lines[0], false);
  const worstV = w(worst.value, true);
  check("the longest real solar value leaves the label whole and legible",
    worst.lines.join(" ") === "Solar radiation" &&
    worstL >= MINLABEL &&
    worst.value === "1000 W/m²" && worst.shortened === true &&
    worstL + worstV + GAP <= INNER &&
    worst.lines.every((l) => w(l, false) <= INNER),
    `label ${JSON.stringify(worst.lines)} (${worstL.toFixed(2)}u on line one) ` +
    `+ value ${JSON.stringify(worst.value)} (${worstV.toFixed(2)}u) = ` +
    `${(worstL + worstV).toFixed(2)}u of ${INNER}, ` +
    `${(INNER - worstL - worstV).toFixed(2)}u to spare`);
  // ...and the tag it dropped is still reachable, so nothing is lost.
  check("the dropped provenance tag is kept for the tooltip",
    worst.full === "1000 W/m² · weather forecast", worst.full);

  // The old rule, priced with the same metrics, on the same strings: this
  // is the collision the owner reported, in viewBox units. The old row was
  // 180 units wide (x+10 to x+190).
  const oldRow = (label, value) => {
    const room = value.length > 10 ? 15 : 19;
    const lab = label.length > room ? label.slice(0, room - 1) + "…" : label;
    return w(lab, false) + w(value, true) - 180;
  };
  const oldOverlaps = [
    ["Solar radiation", "1000 W/m² · Open-Meteo"],
    ["Solar radiation", "123 W/m² · Open-Meteo"],
    ["Solar radiation", "1000 W/m² · weather forecast"],
    ["Solinstrålning", "1000 W/m² · väderprognos"],
  ].map(([l, v]) => `${JSON.stringify(v)} overran by ` +
    `${oldRow(l, v).toFixed(2)}u`);
  check("the rule this replaced really did overlap on these very strings",
    oldRow("Solar radiation", "1000 W/m² · Open-Meteo") > 40 &&
    oldRow("Solar radiation", "123 W/m² · Open-Meteo") > 30 &&
    oldRow("Solar radiation", "1000 W/m² · weather forecast") > 60 &&
    oldRow("Solinstrålning", "1000 W/m² · väderprognos") > 40,
    oldOverlaps.join("; "));

  // A short label keeps a long value whole: the label only ever asks for
  // the room it actually needs, so the tag is not dropped out of habit.
  // (At 138.65u the tag is a near thing -- "Sun" reserves 21.6u and the row
  // has 138.4u to give -- which is exactly why this is measured and not
  // counted.)
  const roomy = fit("Sun", ["0 W/m² · Open-Meteo", "0 W/m²"]);
  check("a short label lets the value keep its source tag",
    roomy.lines.join(" ") === "Sun" && roomy.value === "0 W/m² · Open-Meteo" &&
    roomy.shortened === false &&
    w(roomy.lines[0], false) + w(roomy.value, true) + GAP <= INNER,
    `${JSON.stringify(roomy.lines)} + ${JSON.stringify(roomy.value)} = ` +
    `${(w(roomy.lines[0], false) + w(roomy.value, true)).toFixed(2)}u`);
  // The invariant behind that: a shorter label never costs the value room.
  const alts = ["123 W/m² · Open-Meteo", "123 W/m²"];
  const short = fit("Sun", alts);
  const long = fit("Solar radiation", alts);
  check("a shorter label never buys the value less room",
    w(short.value, true) >= w(long.value, true),
    `"Sun" keeps ${JSON.stringify(short.value)}, ` +
    `"Solar radiation" keeps ${JSON.stringify(long.value)}`);
  // An ellipsis is only ever spent when it buys something, and it never
  // leaves a dangling separator behind it.
  check("a label that fits is left exactly alone",
    fit("Valve target", ["21.3 °C"]).lines.join(" ") === "Valve target" &&
    !/…/.test(fit("Lower floor temperature", ["21.3 °C"]).lines.join(" ")),
    JSON.stringify(fit("Lower floor temperature", ["21.3 °C"]).lines));

  // ...and the whole thing again on the real drawing, which is where the
  // report came from: a solar slot with no probe, falling back to
  // Open-Meteo, rendered beside its label.
  const solarTopo = setupTopo();
  solarTopo.slots = solarTopo.slots.concat([{
    key: "solar_radiation_entity", label: "Solar radiation",
    place: "outdoor", entity: null, domains: SETUP_TEMP }]);
  // The harness already publishes an Open-Meteo irradiance sensor; drive it
  // to the widest reading the fallback can ever print.
  const solarStates = {};
  solarStates[SOLAR_ID] = {
    state: "1000",
    attributes: { forecast: solarForecast, source: "open_meteo",
      friendly_name: "Solar Irradiance", plan_kind: "solar",
      unit_of_measurement: "W/m²" },
  };
  const page = setupPage(solarTopo, solarStates);
  const row = new RegExp(
    '<text class="setup-slot" x="([\\d.]+)" y="[\\d.]+">' +
    '((?:<tspan(?! class="setup-value")[^>]*>[^<]*</tspan>)+)' +
    '<tspan class="setup-value" x="([\\d.]+)"[^>]*' +
    'text-anchor="end">([^<]*)</tspan></text>\\s*' +
    '<rect class="setup-hit" data-key="solar_radiation_entity"[^>]*' +
    'aria-label="([^"]*)"').exec(page);
  check("the drawing really does fall back to Open-Meteo for irradiance",
    !!row && /W\/m²/.test(row[4]), row ? row[4] : "no solar row drawn");
  if (row) {
    const labelX = Number(row[1]);
    const lines = [...row[2].matchAll(/<tspan[^>]*>([^<]*)<\/tspan>/g)]
      .map((m) => m[1]);
    const valueEnd = Number(row[3]);
    const lw = w(lines[0], false);
    const vw = w(row[4], true);
    check("on the page, the solar label ends before its value begins",
      labelX + lw <= valueEnd - vw,
      `label ${JSON.stringify(lines[0])} runs x${labelX}..` +
      `${(labelX + lw).toFixed(2)}; value ${JSON.stringify(row[4])} runs ` +
      `x${(valueEnd - vw).toFixed(2)}..${valueEnd}; ` +
      `${(valueEnd - vw - labelX - lw).toFixed(2)}u between them`);
    // R10-UX-SETUP: whole, wrapped if it has to be -- never cut.
    check("the label is the whole label, wrapped onto its own lines",
      lines.join(" ") === "Solar radiation" && lines.every((l) => w(l, false) <= 168),
      JSON.stringify(lines));
    // Nothing is lost by shortening: the row's accessible name and tooltip
    // still carry the reading with its provenance.
    check("and the row still says where the number came from, out loud",
      /1000 W\/m² · Open-Meteo/.test(row[5]) && row[4] === "1000 W/m²",
      `drawn ${JSON.stringify(row[4])}, spoken ${JSON.stringify(row[5])}`);
  }
}

// --- Scenario: the entity picker stops destroying assignments (item E) ------
// Three faults, and the first two combined into a data-loss bug rather than
// an inconvenience:
//
//  - The slot's own entity was offered only if it happened to fall inside
//    the candidate list. When it did not, the `<select>` fell back to
//    "(not configured)" -- so a configured slot was SHOWN as empty, and
//    pressing Assign wrote that emptiness and reloaded the integration.
//  - PICKER_MAX_OPTIONS truncated the alphabetical candidate list, so on a
//    large install the user's own probe was simply not in the list, with no
//    way to reach it. That is the case above, on every install big enough.
//  - Options were friendly names only. The reporter's two wood-tank probes
//    are both called "Example sensor"; one of them is silently
//    `..._2`. A list of identical labels is a list nobody can choose from.
{
  const MAX = vm.runInContext("PICKER_MAX_OPTIONS", ctx);
  // Parse a rendered picker into something to assert against.
  const pickerOf = (card) => {
    const page = collect(card.shadowRoot).join("\n");
    const html = (/<div class="setup-picker">[\s\S]*?<\/div>\s*$/m
      .exec(page) || [page])[0];
    const options = [...page.matchAll(
      /<option value="([^"]*)"( selected)?>([^<]*)<\/option>/g)]
      .map((m) => ({ value: m[1], selected: !!m[2], text: m[3] }));
    const note = (/<div class="sp-note">([^<]*)<\/div>/.exec(page) || [])[1];
    return { html, options, note,
      selected: options.filter((o) => o.selected) };
  };
  const openPicker = (card, key, viaKeyboard) => {
    const hit = slotHit(card, key);
    if (!hit) return null;
    if (viaKeyboard) {
      (hit._listeners.keydown || []).forEach((f) => f({ key: "Enter",
        currentTarget: hit, preventDefault() {}, stopPropagation() {} }));
    } else {
      (hit._listeners.click || []).forEach((f) => f({ currentTarget: hit,
        preventDefault() {}, stopPropagation() {} }));
    }
    return card.shadowRoot.querySelector(".setup-picker");
  };
  const clickBtn = async (card, sel) => {
    const b = card.shadowRoot.querySelector(sel);
    if (!b) return;
    await Promise.all((b._listeners.click || [])
      .map((f) => f({ stopPropagation() {}, preventDefault() {} })));
  };
  const typeFilter = (card, text) => {
    const box = card.shadowRoot.querySelector(".sp-filter");
    box.value = text;
    (box._listeners.input || []).forEach((f) =>
      f({ currentTarget: box, target: box }));
  };
  const chooseInSelect = (card, value) => {
    const sel = card.shadowRoot.querySelector(".sp-select");
    sel.value = value;
    (sel._listeners.change || []).forEach((f) =>
      f({ currentTarget: sel, target: sel }));
  };

  // A big install: 400 sensors whose names give nothing away, plus the two
  // wood-tank probes the report is actually about -- identical friendly
  // names, distinguishable only by their ids.
  const bigStates = {};
  for (let i = 0; i < 400; i++) {
    bigStates[`sensor.zz_probe_${String(i).padStart(3, "0")}`] = {
      state: "20.0",
      attributes: { unit_of_measurement: "°C",
        friendly_name: `Probe ${String(i).padStart(3, "0")}` },
    };
  }
  bigStates["sensor.example"] = {
    state: "71.2", attributes: { unit_of_measurement: "°C",
      friendly_name: "Example sensor" } };
  bigStates["sensor.example_2"] = {
    state: "48.9", attributes: { unit_of_measurement: "°C",
      friendly_name: "Example sensor" } };

  // (a) A slot that HAS an entity shows it, and shows it selected -- even
  //     when the install is far too big for it to survive the render cap.
  const assignedTopo = setupTopo();
  assignedTopo.slots = assignedTopo.slots.map((s) =>
    s.key === "wood_tank_top_entity"
      ? { ...s, entity: "sensor.example_2" }
      : s);
  const big = mkSetup(assignedTopo, bigStates);
  openPicker(big, "wood_tank_top_entity");
  const p1 = pickerOf(big);
  const mine = p1.options.find((o) =>
    o.value === "sensor.example_2");
  check("a slot's own entity is offered even on an install past the cap",
    !!mine, `${p1.options.length} options rendered, cap ${MAX}`);
  check("and it is the option the picker comes up on",
    !!mine && mine.selected && p1.selected.length === 1 &&
    p1.selected[0].value === "sensor.example_2",
    `selected: ${JSON.stringify(p1.selected)}`);
  check("so the placeholder is NOT what a configured slot shows",
    !p1.options.some((o) => o.value === "" && o.selected),
    JSON.stringify(p1.options.filter((o) => o.value === "")));
  // The bug's payload: pressing Assign on an untouched picker must not
  // write a clearance. It writes the entity that is already there, if it
  // writes anything at all.
  const calls = [];
  big._hass.callService = async (d, s2, data) => { calls.push([d, s2, data]); };
  await clickBtn(big, ".sp-save");
  check("Assign on an untouched configured slot never clears it",
    calls.length === 1 &&
    calls[0][2].entity_id === "sensor.example_2",
    JSON.stringify(calls));

  // ...and every option carries its entity id (possibly middle-ellipsised),
  // because the two probes this report is about are indistinguishable
  // without it. The truncation is collision-aware (`pickerLabelIds`), chosen
  // across every id THIS render puts on screen together, not per id in
  // isolation. A fixed per-id budget alone collapsed two of this
  // project's own unrelated entities (the space/DHW plan sensors) onto one
  // displayed string (P9 review, 2026-09-26).
  const pickerLabelIds = fn("pickerLabelIds");
  const shownIds = p1.options.filter((o) => o.value).map((o) => o.value);
  const idLabels = pickerLabelIds(shownIds);
  const twins = p1.options.filter((o) => /example/.test(o.value));
  check("every option shows its (possibly ellipsised) entity id next to the friendly name",
    p1.options.filter((o) => o.value).every((o) => o.text.includes(idLabels[o.value])),
    p1.options.filter((o) => o.value && !o.text.includes(idLabels[o.value]))
      .slice(0, 3).map((o) => `${o.value} -> ${o.text}`).join("; "));
  check("so the two identically-named wood-tank probes are tellable apart",
    twins.length === 2 && twins[0].text !== twins[1].text &&
    twins.every((o) => /Example sensor/.test(o.text)),
    twins.map((o) => o.text).join(" | "));
  // D4-s1-03: the native listbox clips (never ellipsises) an option's
  // trailing text at a fixed pixel width. And the id used to come LAST,
  // so the only part two same-named options ever differed by was exactly
  // the part truncation cut off. The (possibly ellipsised) id leads every
  // label now, so the head of whatever survives clipping starts with the
  // one thing guaranteed unique.
  check("the entity id leads the label, not the (possibly duplicate) friendly name (D4-s1-03)",
    p1.options.filter((o) => o.value).every((o) => o.text.startsWith(idLabels[o.value])),
    p1.options.filter((o) => o.value && !o.text.startsWith(idLabels[o.value]))
      .slice(0, 3).map((o) => `${o.value} -> ${o.text}`).join("; "));
  // A shared id prefix used to make the id-first fix worse, not better: two
  // ids sharing a long enough prefix produced IDENTICAL text once both were
  // cut at the same native clip point (P9 review, 2026-09-26). Simulate that
  // clip at a conservative narrow-dialog width and confirm every pair of
  // DIFFERENT ids in the shown list still reads apart at that width.
  const NATIVE_CLIP_WIDTH = 40;
  const clipCollisions = [];
  for (let i = 0; i < p1.options.length; i++) {
    for (let j = i + 1; j < p1.options.length; j++) {
      const a = p1.options[i], b = p1.options[j];
      if (!a.value || !b.value || a.value === b.value) continue;
      if (a.text.slice(0, NATIVE_CLIP_WIDTH) === b.text.slice(0, NATIVE_CLIP_WIDTH)) {
        clipCollisions.push(`${a.value} / ${b.value}`);
      }
    }
  }
  check("distinct entities stay distinct even after the native listbox's own clip (D4-s1-03)",
    clipCollisions.length === 0,
    clipCollisions.slice(0, 3).join("; "));

  // A fixed head+tail budget alone (rather than the collision-aware
  // `pickerLabelIds`) missed exactly this shape: two unrelated ids sharing
  // a long prefix AND a long suffix, differing only in the word between
  // them. The P9 grid's real-browser run caught this project's OWN
  // default plan sensor ids doing it (2026-09-26). And card.mjs's
  // string-only pin above did not, because a fixed 30/8 budget's kept head
  // and tail both land past where "space" and "dhw" part ways.
  {
    // Two ids in this project's own default install (the space and DHW
    // plan sensors) have exactly this shape: a long shared prefix, one
    // differing word, then a long shared suffix. Mirrored here under
    // different ids (never DEFAULT_SPACE/DEFAULT_DHW, which carry the
    // forecast data the whole card renders from and cannot be stubbed to
    // a bare `{state,attributes:{}}`).
    const midStates = { ...bigStates,
      "sensor.heat_pump_optimizer_probe_space_reading": { state: "1", attributes: {
        unit_of_measurement: "°C" } },
      "sensor.heat_pump_optimizer_probe_dhw_reading": { state: "1", attributes: {
        unit_of_measurement: "°C" } } };
    const midSetup = mkSetup(assignedTopo, midStates);
    openPicker(midSetup, "wood_tank_top_entity");
    const p2 = pickerOf(midSetup);
    const mid = p2.options.filter((o) =>
      /heat_pump_optimizer_probe_(space|dhw)_reading$/.test(o.value));
    check("a shared prefix AND suffix around the one differing word still disambiguates (D4-s1-03)",
      mid.length === 2 && mid[0].text !== mid[1].text,
      mid.map((o) => o.text).join(" | "));
  }

  // (b) Filtering. The cap is a RENDER bound applied after the filter, so
  //     anything on the install is reachable by typing, and the footnote
  //     says so while the list is standing on more than it shows.
  const fresh = mkSetup(setupTopo(), bigStates);
  openPicker(fresh, "wood_tank_top_entity");
  const p2 = pickerOf(fresh);
  const listed = p2.options.filter((o) => o.value).length;
  check("a big install's list is capped rather than built in full",
    listed === MAX, `${listed} options for 400+ candidates, cap ${MAX}`);
  check("and the footnote says what it is standing on",
    /showing 200 of 40\d/i.test(p2.note || "") ||
    /200 of 40\d/.test(p2.note || ""),
    p2.note);
  // The probe the reporter could not reach: past the cap alphabetically,
  // and found by typing part of its name.
  const reachable = (q) => {
    typeFilter(fresh, q);
    const opts = [...fresh.shadowRoot.querySelector(".sp-select").innerHTML
      .matchAll(/<option value="([^"]*)"/g)].map((m) => m[1]);
    return opts;
  };
  const byName = reachable("example");
  check("typing part of a friendly name reaches an entity past the cap",
    byName.includes("sensor.example") &&
    byName.includes("sensor.example_2"),
    `${byName.length} options: ${byName.slice(0, 4).join(", ")}`);
  const byId = reachable("EXAMPLE_2");
  check("and typing part of an entity id does too, case-insensitively",
    byId.includes("sensor.example_2"),
    `${byId.length} options: ${byId.slice(0, 4).join(", ")}`);
  const deep = reachable("probe 387");
  check("an entity 387 places down the alphabet is one search away",
    deep.includes("sensor.zz_probe_387"),
    `${deep.length} options: ${deep.slice(0, 4).join(", ")}`);
  // A filter that matches nothing says so rather than showing an empty box.
  typeFilter(fresh, "no such sensor anywhere");
  const emptyNote = fresh.shadowRoot.querySelector(".sp-note");
  check("a filter that matches nothing says so",
    /nothing matches/i.test(emptyNote.textContent || ""),
    emptyNote.textContent);
  // Narrowing below the cap drops the truncation notice.
  typeFilter(fresh, "example");
  check("and once the list fits, the footnote stops warning about the cap",
    !/\bof 40\d/.test(
      fresh.shadowRoot.querySelector(".sp-note").textContent || ""),
    fresh.shadowRoot.querySelector(".sp-note").textContent);

  // (c) A clearing Assign is confirmed, the way the what-if save is.
  const clearing = mkSetup(assignedTopo, bigStates);
  const clearCalls = [];
  clearing._hass.callService = async (d, s2, data) => {
    clearCalls.push([d, s2, data]);
  };
  openPicker(clearing, "wood_tank_top_entity");
  chooseInSelect(clearing, "");
  await clickBtn(clearing, ".sp-save");
  const saveBtn = clearing.shadowRoot.querySelector(".sp-save");
  check("choosing (not configured) does not clear the slot on one click",
    clearCalls.length === 0 && clearing.setup.pendingClear === true,
    JSON.stringify(clearCalls));
  check("the button says what the second click will do",
    /confirm/i.test(saveBtn.textContent || "") &&
    saveBtn.classList.contains("confirm"),
    `${JSON.stringify(saveBtn.textContent)} ` +
    `class=${saveBtn.className}`);
  check("and the warning names the entity that would be lost",
    /example_2/.test(clearing.setup.note || ""),
    clearing.setup.note);
  await clickBtn(clearing, ".sp-save");
  check("a second, deliberate click does clear it",
    clearCalls.length === 1 && clearCalls[0][1] === "assign_entity" &&
    clearCalls[0][2].entity_id === "" &&
    clearCalls[0][2].key === "wood_tank_top_entity",
    JSON.stringify(clearCalls));
  // Clearing a slot that was already empty is not destructive and is not
  // made to feel like it.
  const emptySlot = mkSetup(setupTopo(), bigStates);
  const emptyCalls = [];
  emptySlot._hass.callService = async (d, s2, data) => {
    emptyCalls.push([d, s2, data]);
  };
  openPicker(emptySlot, "wood_tank_top_entity");
  chooseInSelect(emptySlot, "");
  await clickBtn(emptySlot, ".sp-save");
  check("an empty slot does not demand confirmation to stay empty",
    emptyCalls.length === 1 && emptyCalls[0][2].entity_id === "",
    JSON.stringify(emptyCalls));
  // Changing your mind disarms it, so the armed state cannot be inherited
  // by a different answer.
  const rearm = mkSetup(assignedTopo, bigStates);
  rearm._hass.callService = async () => {};
  openPicker(rearm, "wood_tank_top_entity");
  chooseInSelect(rearm, "");
  await clickBtn(rearm, ".sp-save");
  chooseInSelect(rearm, "sensor.example");
  check("picking something else disarms the clear",
    rearm.setup.pendingClear === false &&
    !rearm.shadowRoot.querySelector(".sp-save").classList.contains("confirm"),
    `pendingClear=${rearm.setup.pendingClear}`);
  // Leaving the picker drops the arming with it.
  const leave = mkSetup(assignedTopo, bigStates);
  leave._hass.callService = async () => {};
  openPicker(leave, "wood_tank_top_entity");
  chooseInSelect(leave, "");
  await clickBtn(leave, ".sp-save");
  await clickBtn(leave, ".sp-cancel");
  check("and cancelling out of the picker disarms it too",
    leave.setup.pendingClear === false && leave.setup.pickerKey === null &&
    leave.setup.pickerFilter === "" && leave.setup.pickerChoice === null,
    `pendingClear=${leave.setup.pendingClear} key=${leave.setup.pickerKey} ` +
    `filter=${JSON.stringify(leave.setup.pickerFilter)}`);

  // Keyboard access has to survive all of that.
  const kb = mkSetup(assignedTopo, bigStates);
  check("Enter on a row still opens the picker",
    !!openPicker(kb, "wood_tank_top_entity", true));
  const kbPicker = kb.shadowRoot.querySelector(".setup-picker");
  (kbPicker._listeners.keydown || []).forEach((f) =>
    f({ key: "Escape", stopPropagation() {} }));
  check("Escape still closes it without assigning",
    !kb.shadowRoot.querySelector(".setup-picker") && kb.setup.pickerKey === null);
  check("and still hands focus back to the row it came from",
    !!document.activeElement &&
    document.activeElement.classList.contains("setup-hit") &&
    document.activeElement.dataset.key === "wood_tank_top_entity",
    document.activeElement && document.activeElement.className);
  // The filter is a labelled control, not an unexplained box.
  const kb2 = mkSetup(assignedTopo, bigStates);
  openPicker(kb2, "wood_tank_top_entity", true);
  const filterBox = kb2.shadowRoot.querySelector(".sp-filter");
  check("the filter box says out loud what it filters",
    !!filterBox && /wood tank top/i.test(filterBox["aria-label"] || "") &&
    !!filterBox.placeholder,
    filterBox && `${filterBox["aria-label"]} / ${filterBox.placeholder}`);
}

// --- Scenario: no focus ring is left behind by a mouse (item F) -------------
// Click a sensor field, click Cancel, click elsewhere: "a thin blue line
// remains at the left and above the sensor field". The rows have been
// focusable buttons since v4.2.0, and Cancel handed focus back to the row
// whether or not the person wanted it there. So a mouse user was left
// holding focus on a field they had just backed out of, ringed by an
// `outline` that the row's own geometry clipped down to two edges.
//
// Fixed by keeping the ring (keyboard users need it) and fixing everything
// around it. Focus goes back to the row only when the keyboard sent it
// there, and any pointer gesture off a row drops it. The ring is stroked
// onto the rect (part of the drawing, so nothing can clip it) inside a
// rect inset far enough for all four sides to show.
{
  const hitFor = (card, key) => card.shadowRoot.querySelectorAll(".setup-hit")
    .find((h) => h.dataset.key === key);
  const openBy = (card, key, viaKeyboard) => {
    const hit = hitFor(card, key);
    // A real pointer press focuses what it presses; the keyboard path
    // arrives on an already-focused row.
    hit.focus();
    if (viaKeyboard) {
      (hit._listeners.keydown || []).forEach((f) => f({ key: "Enter",
        currentTarget: hit, preventDefault() {}, stopPropagation() {} }));
    } else {
      (hit._listeners.click || []).forEach((f) => f({ currentTarget: hit,
        preventDefault() {}, stopPropagation() {} }));
    }
  };
  const cancel = (card) => {
    const b = card.shadowRoot.querySelector(".sp-cancel");
    (b._listeners.click || []).forEach((f) =>
      f({ stopPropagation() {}, preventDefault() {} }));
  };
  const focusedRow = () => {
    const a = document.activeElement;
    return a && a.classList && a.classList.contains("setup-hit")
      ? a.dataset.key : null;
  };
  // A pointer press somewhere in the dialog that is not a row. The card
  // parks the listener on the dialog, which is the root `_attachSetupEvents`
  // is handed.
  const clickElsewhere = (card, target) => {
    const dlg = card.shadowRoot.querySelector("dialog");
    ((dlg && dlg._listeners.pointerdown) || []).forEach((f) =>
      f({ target: target || new Node("div") }));
  };

  // The reported sequence, with a mouse throughout.
  const mouse = mkSetup();
  openBy(mouse, "indoor_temp_entity", false);
  check("a mouse click on a row opens the picker",
    !!mouse.shadowRoot.querySelector(".setup-picker"));
  cancel(mouse);
  check("Cancel does not hand the row back to a mouse user",
    focusedRow() === null,
    `focus is on ${focusedRow() || (document.activeElement || {}).tagName}`);
  // Put focus back on the row by hand first, so this is a real test of the
  // click and not of the line above it.
  hitFor(mouse, "indoor_temp_entity").focus();
  clickElsewhere(mouse);
  check("and clicking elsewhere afterwards leaves no row focused",
    focusedRow() === null, `focus is on ${focusedRow()}`);
  // The listener that does it is parked once per render, not once per
  // render since the dialog opened.
  const before = mouse.shadowRoot.querySelector("dialog")
    ._listeners.pointerdown.length;
  mouse._sig = null;
  mouse._maybeRender(true);
  const after = mouse.shadowRoot.querySelector("dialog")
    ._listeners.pointerdown.length;
  check("and re-rendering does not stack another copy of it",
    after === before, `${before} listeners before a re-render, ${after} after`);

  // The keyboard path is the one the ring exists for, and it is unchanged.
  const keys = mkSetup();
  openBy(keys, "indoor_temp_entity", true);
  check("Enter on a row opens the picker",
    !!keys.shadowRoot.querySelector(".setup-picker"));
  cancel(keys);
  check("Cancel does return the row to a keyboard user",
    focusedRow() === "indoor_temp_entity",
    `focus is on ${focusedRow()}`);
  // ...and Escape, the other way out, still does the same.
  const esc = mkSetup();
  openBy(esc, "buffer_tank_temp_entity", true);
  const pk = esc.shadowRoot.querySelector(".setup-picker");
  (pk._listeners.keydown || []).forEach((f) =>
    f({ key: "Escape", stopPropagation() {} }));
  check("Escape returns it too",
    focusedRow() === "buffer_tank_temp_entity", `focus is on ${focusedRow()}`);
  // A row a keyboard user is deliberately sitting on is not stolen from
  // them by an unrelated pointer gesture on that same row.
  const kept = mkSetup();
  hitFor(kept, "indoor_temp_entity").focus();
  clickElsewhere(kept, hitFor(kept, "indoor_temp_entity"));
  check("a pointer press on the row itself does not drop its focus",
    focusedRow() === "indoor_temp_entity", `focus is on ${focusedRow()}`);
  clickElsewhere(kept);
  check("but a pointer press anywhere else does",
    focusedRow() === null, `focus is on ${focusedRow()}`);

  // The ring itself: kept, and kept visible.
  check("the ring is still there for keyboard users",
    /\.setup-hit:focus-visible \{/.test(cardSrc),
    "no :focus-visible rule for setup rows");
  check("it is not painted with an outline that geometry can clip",
    /\.setup-hit:focus-visible \{[^}]*outline:\s*none/.test(cardSrc) &&
    /\.setup-hit:focus-visible \{[^}]*stroke:/.test(cardSrc) &&
    /\.setup-hit:focus-visible \{[^}]*stroke-width:\s*2/.test(cardSrc),
    (/\.setup-hit:focus-visible \{[^}]*\}/.exec(cardSrc) || [])[0]);
  check("and it is :focus-visible, so a mouse click cannot leave one",
    !/\.setup-hit:focus(?![-\w])/.test(cardSrc),
    "a bare :focus rule on .setup-hit would ring mouse clicks too");
  // Hover and focus-visible have equal specificity, so a hover rule using
  // element opacity would fade the ring on the row under the pointer.
  check("hovering a focused row does not fade its ring",
    /\.setup-hit:hover \{[^}]*fill-opacity/.test(cardSrc) &&
    !/\.setup-hit:hover \{[^}]*[^-]opacity:\s*0\.12/.test(cardSrc),
    (/\.setup-hit:hover \{[^}]*\}/.exec(cardSrc) || [])[0]);
  // Nobody's outline was hidden wholesale to make the report go away.
  check("no blanket outline suppression was added",
    !/outline:\s*none[^;]*;\s*\}\s*\/\* *hide/i.test(cardSrc) &&
    /\.slot-hit:focus-visible, \.lane:focus-visible \{[\s\S]{0,80}outline: 2px solid/
      .test(cardSrc),
    "the other focusable SVG parts keep their outlines");

  // Geometry: at stroke-width 2 centred on the path the ring reaches one
  // unit outside the rect, and must still clear the contour and the rows
  // above and below -- otherwise it is clipped again, differently.
  const geoCard = mkSetup();
  const page = collect(geoCard.shadowRoot).join("\n");
  const rects = [...page.matchAll(
    /<rect class="setup-hit" data-key="([^"]+)"[^>]*?x="([\d.]+)" y="([\d.]+)"\s*width="([\d.]+)"\s*height="([\d.]+)"/g)]
    .map((m) => ({ key: m[1], x: +m[2], y: +m[3], w: +m[4], h: +m[5] }));
  const boxes = geoCard.layoutEditor.boxes || [];
  const clipped = [];
  for (const r of rects) {
    const b = boxes.find((bb) => r.x > bb.x && r.x < bb.x + bb.w &&
      r.y > bb.y && r.y < bb.y + bb.h);
    if (!b) { clipped.push(`${r.key}: no box`); continue; }
    // 1 unit of ring on every side, against the contour at x+2 / x+w-2 and
    // the box's own top and bottom.
    if (r.x - 1 < b.x + 2) clipped.push(`${r.key}: left ${r.x - 1} < ${b.x + 2}`);
    if (r.x + r.w + 1 > b.x + b.w - 2) {
      clipped.push(`${r.key}: right ${r.x + r.w + 1} > ${b.x + b.w - 2}`);
    }
    if (r.y - 1 < b.y) clipped.push(`${r.key}: top ${r.y - 1} < ${b.y}`);
    if (r.y + r.h + 1 > b.y + b.h) {
      clipped.push(`${r.key}: bottom ${r.y + r.h + 1} > ${b.y + b.h}`);
    }
  }
  check("the ring has room for all four of its sides inside the box",
    clipped.length === 0, clipped.join("; "));
  // Two rings on adjacent rows must not merge into one smear.
  const merged = [];
  const byCol = {};
  for (const r of rects) (byCol[r.x] ||= []).push(r);
  for (const list of Object.values(byCol)) {
    const sorted = list.slice().sort((a, b) => a.y - b.y);
    for (let i = 1; i < sorted.length; i++) {
      const gap = sorted[i].y - (sorted[i - 1].y + sorted[i - 1].h) - 2;
      if (gap < 0) merged.push(`${sorted[i - 1].key}/${sorted[i].key} ${gap}`);
    }
  }
  check("and two neighbouring rings never touch each other",
    merged.length === 0, merged.join(", "));
}


// --- Scenario: tooltip prose wraps, and the box stays on the chart ---------
//
// `.tooltip` sets `white-space: nowrap`, which is right for the value rows
// ("House temperature: 22 °C" must not break) and wrong for everything else
// in the box. `.tt-shared` carried a `max-width: 180px` that could never take
// effect, because nowrap was never overridden on it: the ~110-character
// shared-step sentence rendered as one unbroken line roughly 500 px wide and
// spilled straight out of the box. `.tt-reason` is prose too and had no width
// bound at all.
//
// STRUCTURAL PIN, not a rendered-overflow test. This DOM stub has no layout
// engine: there is no box model, no text measurement and no `offsetWidth`, so
// nothing here can observe an overflow. What it can pin is the rule that
// prevents one — every prose block inside the tooltip declares
// `white-space: normal` and a `max-width`, and none is left inheriting nowrap.
// A future prose block added without those two declarations is caught; a
// declared max-width that is simply too narrow for its content is NOT, and
// neither is a real overflow arising from anything other than these rules.
{
  const styleOf = (cls) => {
    const re = new RegExp(
      "\\.tooltip \\." + cls + "\\s*\\{([\\s\\S]*?)\\}", "m"
    );
    const m = cardSrc.match(re);
    return m ? m[1] : null;
  };
  // Every block the tooltip builder emits, and whether it is prose.
  const PROSE = ["tt-shared", "tt-reason", "tt-why"];
  const VALUES = ["tt-row", "tt-time"];

  check("the tooltip itself still keeps short value rows on one line",
    /\.tooltip \{[\s\S]*?white-space:\s*nowrap[\s\S]*?\}/.test(cardSrc));
  for (const cls of PROSE) {
    const css = styleOf(cls);
    check(`${cls} declares a style block at all`, css !== null);
    check(`${cls} wraps instead of inheriting nowrap`,
      css !== null && /white-space:\s*normal/.test(css), css);
    check(`${cls} bounds its own width`,
      css !== null && /max-width:\s*\d/.test(css), css);
  }
  for (const cls of VALUES) {
    const css = styleOf(cls);
    check(`${cls} is left on one line, which is what nowrap is for`,
      css === null || !/white-space:\s*normal/.test(css), css);
  }
  // Every class the tooltip HTML emits must be one of the two lists above, so
  // a new prose block cannot be added without deciding which it is.
  const emitted = new Set(
    [...cardSrc.matchAll(/<div class="(tt-[\w-]+)"/g)].map((m) => m[1])
  );
  check("every tooltip block is classified as prose or as a value row",
    [...emitted].every((c) => PROSE.includes(c) || VALUES.includes(c)),
    [...emitted].join(", "));

  // The competing hypothesis, and a real second defect: placement clamped
  // only the LEFT edge (`Math.max(0, place)`) and flipped the box left of the
  // pointer past 60 % of the width assuming a 160 px box. A wider box near the
  // right-hand edge ran off the chart whether or not its text wrapped.
  const posCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  const rect = { width: 900, left: 0, top: 0 };
  // The stub has no layout, so `offsetWidth` is supplied by hand: this is the
  // one number the placement needs and the only thing standing in for layout.
  const TT_W = 420;
  const ttNode = posCard.shadowRoot.querySelector(".tooltip");
  ttNode.offsetWidth = TT_W;
  const place = (clientX) => {
    posCard._onPointerMove({
      clientX,
      currentTarget: { getBoundingClientRect: () => rect },
    });
    return parseFloat(ttNode.style.left);
  };
  // Inside the plot area: the pointer handler ignores anything outside it, so
  // these have to be plot coordinates, not card ones.
  const atRightEdge = place(830);
  check("the tooltip never starts past the chart's right edge",
    atRightEdge + TT_W <= rect.width,
    `left ${atRightEdge} + ${TT_W} > ${rect.width}`);
  check("and never starts left of the chart", place(95) >= 0,
    `left ${place(95)}`);
  check("a pointer in the middle still places it beside the crosshair",
    place(300) > 0 && place(300) + TT_W <= rect.width, `left ${place(300)}`);
  // R9-UX-1: past mid-width the box opens to the LEFT of the crosshair by its
  // own measured width, so it never covers the step it describes. And a
  // chart with a height caps the box at it (the idle explanation is tall).
  {
    const x = 600;
    const left = place(x);
    check("UX-1 past mid-width the tooltip sits wholly left of the crosshair",
      left + TT_W <= x, `left ${left} + ${TT_W} > ${x}`);
    // Between 50 % and the 60 % it used to flip at: still left.
    const x55 = 0.55 * rect.width;
    const left55 = place(x55);
    check("UX-1 at 55 % of the width the tooltip already sits left of the crosshair",
      left55 + TT_W <= x55, `left ${left55} + ${TT_W} > ${x55}`);
    // fitWhy, with layout stood in for: the box is 16 px a value row and
    // 15 px an explanation line or its heading.
    const fitWhy = fn("fitWhy");
    const box = (rowsN, linesN) => {
      const html = '<div class="tt-row">r</div>'.repeat(rowsN) +
        '<div class="tt-why"><span class="why-head">h</span><ul>' +
        "<li>l</li>".repeat(linesN) + "</ul></div>";
      const el = document.createElement("div");
      el.innerHTML = html;
      Object.defineProperty(el, "offsetHeight", { get: () =>
        16 * el.querySelectorAll(".tt-row").length +
        (el.querySelector(".tt-why") ? 15 : 0) +
        15 * el.querySelectorAll(".tt-why li").length });
      return el;
    };
    const roomy = box(3, 4);
    fitWhy(roomy, 130);
    check("UX-1 an explanation that fits is left whole",
      roomy.querySelectorAll(".tt-why li").length === 4);
    const shortened = box(3, 4);
    fitWhy(shortened, 100);
    check("UX-1 on a short chart the explanation loses its last lines, not its value rows",
      shortened.offsetHeight <= 100 && shortened.querySelectorAll(".tt-row").length === 3 &&
        shortened.querySelectorAll(".tt-why li").length === 2, shortened.offsetHeight);
    // Room for the heading but for no line under it: a heading with no
    // reason is no explanation, so the block goes.
    const cramped = box(4, 4);
    fitWhy(cramped, 80);
    check("UX-1 and is dropped whole when not even one line fits",
      !cramped.querySelector(".tt-why") && cramped.querySelectorAll(".tt-row").length === 4);
    // Still too tall with no explanation (a shared step's rows and sentence
    // on the phone dialog's short chart at the 12 px floor): the reason line
    // goes first, then the shared-step sentence, never a value row.
    const prose = (rowsN) => {
      const el = document.createElement("div");
      el.innerHTML = '<div class="tt-row">r</div>'.repeat(rowsN) +
        '<div class="tt-shared">s</div><div class="tt-reason">w</div>';
      Object.defineProperty(el, "offsetHeight", { get: () =>
        16 * el.querySelectorAll(".tt-row").length +
        30 * el.querySelectorAll(".tt-shared").length +
        15 * el.querySelectorAll(".tt-reason").length });
      return el;
    };
    const noReason = prose(4);
    fitWhy(noReason, 100);
    check("UX-1 a box too tall with no explanation drops its reason line and keeps the shared-step sentence",
      !noReason.querySelector(".tt-reason") && !!noReason.querySelector(".tt-shared") &&
        noReason.querySelectorAll(".tt-row").length === 4, noReason.offsetHeight);
    const noShared = prose(4);
    fitWhy(noShared, 70);
    check("UX-1 and drops the shared-step sentence only when the rows alone fit",
      !noShared.querySelector(".tt-reason") && !noShared.querySelector(".tt-shared") &&
        noShared.querySelectorAll(".tt-row").length === 4 && noShared.offsetHeight <= 70, noShared.offsetHeight);
  }
  // R9-UI-4: the crosshair crosses every panel, from the top of the first
  // to at least the bottom of the last (on through the lane strip under it,
  // where there is one), wherever the pointer is.
  {
    const cross = posCard.shadowRoot.querySelector(".crosshair");
    const pl = posCard._plot;
    const ps = (pl && pl.panels) || [];
    place(300);
    check("the crosshair spans all three panels",
      cross && ps.length === 3 && cross.getAttribute("visibility") !== "hidden" &&
        Math.abs(+cross.getAttribute("y1") - ps[0].top) < 1e-9 &&
        +cross.getAttribute("y2") >= ps[2].bottom - 1e-9,
      cross ? `y ${cross.getAttribute("y1")}..${cross.getAttribute("y2")}, ` +
        `panels ${ps.map((p) => `${p.key} ${p.top.toFixed(1)}..${p.bottom.toFixed(1)}`).join(", ")}` : "no crosshair");
  }
  // ... and the plan editor's lanes sit UNDER the bottom panel, so a slot
  // never covers a temperature, on the tile and in the dialog alike.
  {
    const laneTops = [];
    for (const open of [false, true]) {
      if (open) posCard.dialog.open();
      else posCard._render();
      const geoms = (posCard._geoms || []).filter(Boolean);
      const ps = (posCard._plot && posCard._plot.panels) || [];
      for (const g of geoms) laneTops.push({ open, top: g.laneTop, bottom: ps.length ? ps[ps.length - 1].bottom : NaN });
    }
    check("the lane strip sits under the bottom panel, on the tile and in the dialog",
      laneTops.length >= 2 && laneTops.every((l) => l.top >= l.bottom - 1e-9),
      laneTops.map((l) => `${l.open ? "dialog" : "tile"} lanes at ${l.top}, bottom panel ends ${l.bottom}`).join("; "));
  }
}

// --- Scenario: the zone traces are named, in one legend entry ------------
//
// The house-temperature series draws `room` solid and `upper`/`lower` dashed
// in one colour. Until v5.1.7 all three shared one legend chip and one label,
// and the tooltip reported `s.lines.find(l => l.primary)` — the ROOM value —
// for whichever line the pointer was over. A two-zone house whose downstairs
// trace sat at 28 °C therefore hovered as 21 °C, which is how a display defect
// reads as the optimizer overheating the house.
//
// v5.1.7 named every trace in both places at once, which put three chips in
// the legend under one colour. They all carry the series' data-key — the only
// granularity the visibility model has — so clicking any of them toggled all
// three lines together, and the owner reported three legend entries that
// resolve to one line. The naming belongs in the tooltip, which points at the
// trace under the pointer; the legend gets one entry per series.
{
  const twoZone = (opts) => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    // Same timestamps, three genuinely different temperatures.
    st[DEFAULT_SPACE].attributes.forecast =
      plan.space_plan.forecast.map((p) => ({
        ...p,
        // Whole degrees apart: the chart formats anything at or above 10
        // with `toFixed(0)`, so smaller gaps would render identically and the
        // "own value" check below would pass on a coincidence.
        room: 22.0,
        upper: 20.0,
        lower: 28.0,
      }));
    if (opts && opts.topology) {
      st[DEFAULT_SPACE].attributes.setup_topology = {
        slots: [
          { key: "indoor_temp_entity", entity: "sensor.indoor" },
          { key: "lower_floor_temp_entity", entity: opts.lowerEntity || null },
        ],
      };
    }
    return st;
  };

  // Just the chips: the legend div ends at the first </div>, and nothing
  // inside a chip is one. Slicing rather than regex-matching keeps unrelated
  // markup (which may legitimately contain the word "modelled") out of the
  // labelling assertions below.
  const legendOf = (dump) => {
    const i = dump.indexOf('<div class="legend">');
    if (i < 0) return "";
    const end = dump.indexOf("</div>", i);
    return dump.slice(i, end < 0 ? undefined : end);
  };
  /** The `title` of one series' legend chip: what the chip claims beyond
   * its visible name. One chip per series, so one title per key. */
  const titleOf = (lg, key) => {
    const m = lg.match(new RegExp(`data-key="${key}" title="([^"]*)"`));
    return m ? m[1] : "";
  };
  const chipsFor = (lg, key) =>
    (lg.match(new RegExp(`<button[^>]*data-key="${key}"`, "g")) || []).length;
  const zc = build(twoZone());
  const zdump = collect(zc.shadowRoot).join("\n");
  const zlegend = legendOf(expandedDump(zc));

  // The regression the owner reported. Three lines are drawn — the count
  // below proves the drop rule kept all three — and the legend still gets
  // exactly one entry for them, because one chip is all the visibility model
  // can act on.
  const zlines = zc._series.find((s) => s.key === "house_temp").lines;
  check("a two-zone house draws all three house-temperature traces",
    zlines.length === 3 &&
    zlines.map((l) => l.field).join(",") === "room,upper,lower",
    JSON.stringify(zlines.map((l) => l.field)));
  check("a multi-line series gets one legend entry, not one per line",
    chipsFor(zlegend, "house_temp") === 1, zlegend);
  check("and the zone names are not chips of their own",
    !/>\s*Upper floor/.test(zlegend) && !/>\s*Lower floor/.test(zlegend),
    zlegend);
  // Every other series keeps exactly one chip too, so the count above is not
  // passing because the legend lost entries wholesale. Eight since the
  // history pan added the actioned-power series its own chip; ten since the
  // heat price added one per channel (#4167), both carried by the fixture plan.
  check("the legend still carries one chip per series",
    (zlegend.match(/<button[^>]*data-key=/g) || []).length === 10, zlegend);
  check("the one chip still says what else rides on its line",
    /also drawn: Upper floor, Lower floor/.test(zlegend), zlegend);

  // Hover: three rows, each with its own name and its OWN value. This is
  // where the disambiguation lives now, and it is the half of v5.1.7 the
  // owner did not ask to lose.
  const hovered = (card) => {
    card._onPointerMove({
      clientX: 450,
      currentTarget: {
        getBoundingClientRect: () => ({ width: 900, left: 0, top: 0 }),
      },
    });
    const tt = card.shadowRoot.querySelector(".tooltip");
    return tt ? tt.innerHTML : "";
  };
  const tip = hovered(zc);
  check("the tooltip names all three house-temperature traces",
    /House temperature/.test(tip) && /Upper floor/.test(tip) &&
    /Lower floor/.test(tip), tip);
  check("and reports each trace's own value, not the room's three times",
    /House temperature: 22 °C/.test(tip) &&
    /Upper floor: 20 °C/.test(tip) &&
    /Lower floor: 28 °C/.test(tip), tip);
  // One row per rendered line, with no two rows sharing a label: a tooltip
  // that lost a row, or repeated one, is the pre-v5.1.7 defect coming back.
  const ttRows = (tt) =>
    (tt.match(/<div class="tt-row">.*?<\/div>/g) || []).map((r) =>
      parseHtml(r, (t) => new Node(t))[0].textContent.split(":")[0].trim()
    );
  const zoneRows = ttRows(tip).filter((l) => /floor|House temperature/i.test(l));
  check("the tooltip carries one row per drawn trace, all distinctly labelled",
    zoneRows.length === 3 && new Set(zoneRows).size === 3, zoneRows.join(" | "));
  check("a dashed trace gets a dashed swatch in the tooltip, not a solid dot",
    /repeating-linear-gradient/.test(tip), tip);

  // A single-zone house publishes upper == lower == room (the one-zone
  // dynamics assign both from the room temperature every step). Naming those
  // copies would put three identical rows in the tooltip for a house with one
  // zone, so an exact duplicate is dropped instead.
  const oneZone = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  const olegend = legendOf(expandedDump(oneZone));
  check("a single-zone house still gets one house-temperature chip",
    chipsFor(olegend, "house_temp") === 1 && !/Upper floor/.test(olegend),
    olegend);
  check("and the duplicate traces are dropped rather than drawn",
    oneZone._series.find((s) => s.key === "house_temp").lines.length === 1);
  // Scoped to the house chip's own title, not the whole legend. V5.2.0
  // gives the tank series extra traces of its own on this same fixture, and
  // "does the legend contain the words 'also drawn' anywhere" stopped being
  // a question about the house the moment a second series could answer it.
  check("so its chip claims no extra traces",
    !/also drawn/.test(titleOf(olegend, "house_temp")),
    titleOf(olegend, "house_temp"));
  const otip = ttRows(hovered(oneZone)).filter((l) =>
    /floor|House temperature/i.test(l));
  check("and its tooltip carries the one house row",
    otip.length === 1 && otip[0] === "House temperature", otip.join(" | "));

  // Modelled vs measured. With no lower-floor thermometer the trace is the
  // model running open-loop, and the tooltip has to say so.
  const modelled = build(twoZone({ topology: true }));
  const mtip = hovered(modelled);
  check("an unmeasured lower zone is labelled as modelled in the tooltip",
    /Lower floor \(modelled\): 28 °C/.test(mtip), mtip);
  const measured = build(twoZone({ topology: true, lowerEntity: "sensor.down" }));
  const stip = hovered(measured);
  check("a lower zone with its own thermometer is not",
    /Lower floor: 28 °C/.test(stip) && !/modelled/.test(stip), stip);
  check("no topology published means no claim either way",
    !/modelled/.test(tip), tip);
  // The distinction reaches the legend too, without costing a second chip.
  check("the chip's title carries the modelled wording as well",
    /also drawn: Upper floor, Lower floor \(modelled\)/.test(
      legendOf(expandedDump(modelled))),
    legendOf(expandedDump(modelled)));

  // Swedish, like every other user-visible string on this card.
  const svZone = new Card();
  svZone.setConfig({ type: "custom:heatpump-optimizer-card" });
  svZone.hass = { states: twoZone({ topology: true }), language: "sv-SE" };
  const svTip = hovered(svZone);
  check("the zone traces are named in Swedish too",
    /Övre plan/.test(svTip) && /Nedre plan \(modellerad\)/.test(svTip), svTip);
  const svLegend = legendOf(expandedDump(svZone));
  check("and the Swedish legend says one thing, in Swedish",
    chipsFor(svLegend, "house_temp") === 1 &&
    /ritas också: Övre plan, Nedre plan \(modellerad\)/.test(svLegend),
    svLegend);

  // A channel paused by the pump's own operating mode carries no power, so
  // the hover would show nothing at all -- and "cannot do this", the old
  // label, was true but never actionable. The explanation is channel-aware
  // and says where the setting lives: on the unit, not in this card.
  const pumpBlocked = (dhwBlocked, spaceBlocked) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_DHW].attributes.forecast =
      plan.dhw_plan.forecast.map((p) => ({
        ...p, dhw_power: 0,
        reason: dhwBlocked ? "pump_mode" : p.reason,
      }));
    states[DEFAULT_SPACE].attributes.forecast =
      plan.space_plan.forecast.map((p) => ({
        ...p, space_power: 0,
        reason: spaceBlocked ? "pump_mode" : p.reason,
      }));
    return states;
  };
  const dhwBlockedCard = (() => {
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: pumpBlocked(true, false) };
    return c;
  })();
  const dbTip = hovered(dhwBlockedCard);
  check("a mode-blocked hot-water channel explains itself on hover",
    /cannot heat water/.test(dbTip) && /heat-only or cooling/.test(dbTip),
    dbTip);
  check("and points at the setting on the unit, not at the optimizer",
    /set on the unit/.test(dbTip), dbTip);
  const spaceBlockedCard = (() => {
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: pumpBlocked(false, true) };
    return c;
  })();
  check("a mode-blocked heating channel gets its own half of the explanation",
    /cannot heat rooms/.test(hovered(spaceBlockedCard)) &&
    !/cannot heat water/.test(hovered(spaceBlockedCard)),
    hovered(spaceBlockedCard));
  const svBlocked = new Card();
  svBlocked.setConfig({ type: "custom:heatpump-optimizer-card" });
  svBlocked.hass = { states: pumpBlocked(true, false), language: "sv-SE" };
  check("and the mode explanation is in Swedish too",
    /kan inte värma vatten/.test(hovered(svBlocked)),
    hovered(svBlocked));
}

// --- Scenario: the hot-water expected-error band (v5.2.0) ------------------
//
// `dhw_temp_lo` / `dhw_temp_hi` bracket the tank curve with the model's own
// expected error. It rides v5.1.7's multi-trace machinery: the same `extra`
// array, the same dashed stroke, the same one-chip-toggles-the-series rule,
// the same duplicate-drop. It differs in exactly one deliberate way: the
// pair is ONE envelope, so it collapses to a single named ± row and a single
// chip instead of two of each.
{
  const mkCard = (mut, lang) => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    if (mut) {
      states[DEFAULT_DHW].attributes.forecast = plan.dhw_plan.forecast.map(mut);
    }
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states, ...(lang ? { language: lang } : {}) };
    // Legend toggles persist to the shared localStorage stub and earlier
    // scenarios switch series off; these assertions are about the band.
    c.legend.hidden = {};
    c.hass = { states, ...(lang ? { language: lang } : {}) };
    // The folded card's dump, with the expanded dialog's legend after it: the
    // path counts below read the one inline chart, the legend checks the
    // chips and notes that render only in the dialog (R10-CARD-COLLAPSE).
    const closed = collect(c.shadowRoot).join("\n");
    return { card: c, dump: `${closed}\n${legendOnly(expandedDump(c))}` };
  };
  const dhwPaths = (dump) =>
    [...dump.matchAll(/<path class="series" data-key="dhw_temp"[^>]*>/g)]
      .map((m) => m[0]);
  const dashed = (paths) =>
    paths.filter((x) => /stroke-dasharray="3 3"/.test(x));
  const ptsOf = (c, field) => {
    const s = c._series.find((x) => x.key === "dhw_temp");
    return s.lines.filter((l) => l.field === field).flatMap((l) => l.points);
  };
  const hover = (c) => {
    c._onPointerMove({
      clientX: 400,
      currentTarget: { getBoundingClientRect: () => ({ width: 900, left: 0 }) },
    });
    const tt = c.shadowRoot.querySelector(".tooltip");
    return (tt && tt._html) || "";
  };
  const legendOnly = (dump) => {
    const i = dump.indexOf('<div class="legend">');
    if (i < 0) return "";
    const end = dump.indexOf("</div>", i);
    return dump.slice(i, end < 0 ? undefined : end);
  };

  const banded = plan.dhw_plan.forecast.filter(
    (p) => p.dhw_temp_lo !== null && p.dhw_temp_lo !== undefined
  );
  check("the plan fixture actually carries a hot-water band to draw",
    banded.length > 0 && banded.every(
      (p) => p.dhw_temp_lo <= p.dhw_temp && p.dhw_temp <= p.dhw_temp_hi),
    `${banded.length} banded steps of ${plan.dhw_plan.forecast.length}`);

  const on = mkCard(null);
  const onPaths = dhwPaths(on.dump);
  check("the tank curve draws with its two dashed band edges",
    onPaths.length === 3 && dashed(onPaths).length === 2,
    `${onPaths.length} dhw_temp paths, ${dashed(onPaths).length} dashed`);
  // Matching the room's dashes visually is the whole request: the chart must
  // have ONE vocabulary for "this line is a companion, not a plan". The
  // default fixture publishes upper == lower == room, which v5.1.7 rightly
  // drops as duplicates, so the comparison needs a genuinely two-zone card.
  const twoZoneEl = (() => {
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_SPACE].attributes.forecast =
      plan.space_plan.forecast.map((p, i) => ({
        ...p, upper: p.room + 1.5, lower: p.room - 1.5 + (i % 3) * 0.1,
      }));
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states };
    c.legend.hidden = {};
    c.hass = { states };
    return c;
  })();
  const twoZoneCard = collect(twoZoneEl.shadowRoot).join("\n");
  const roomDashed = [...twoZoneCard.matchAll(
    /<path class="series" data-key="house_temp"[^>]*>/g)]
    .map((m) => m[0]).filter((x) => /stroke-dasharray/.test(x));
  const dashAttrs = (x) =>
    (String(x).match(/stroke-dasharray="[^"]*" stroke-opacity="[^"]*"/) || [""])[0];
  check("the band's dashes match the room extras' pattern and opacity exactly",
    roomDashed.length === 2 &&
    dashAttrs(dashed(onPaths)[0]) === dashAttrs(roomDashed[0]) &&
    dashAttrs(dashed(onPaths)[0]) ===
      'stroke-dasharray="3 3" stroke-opacity="0.7"',
    `band ${dashAttrs(dashed(onPaths)[0])} vs `
    + `room[${roomDashed.length}] ${dashAttrs(roomDashed[0])}`);
  check("and the band is drawn in the tank series' own colour",
    dashed(onPaths).every((x) => x.includes(`stroke="${vm.runInContext(
      'seriesPaint(SERIES_DEFS.find((d) => d.key === "dhw_temp"))', ctx)}"`)),
    dashed(onPaths).join("\n"));
  check("the band brackets the curve it belongs to at every plotted step",
    (() => {
      const lo = ptsOf(on.card, "dhw_temp_lo");
      const hi = ptsOf(on.card, "dhw_temp_hi");
      const mid = new Map(ptsOf(on.card, "dhw_temp").map((q) => [q.t, q.v]));
      const hiAt = new Map(hi.map((q) => [q.t, q.v]));
      return lo.length > 0 && lo.every(
        (q) => q.v <= mid.get(q.t) && mid.get(q.t) <= hiAt.get(q.t));
    })());

  // A fresh install: null at every step, and the card must draw no band at
  // all rather than a zero-width one lying on the curve.
  const off = mkCard((p) => ({ ...p, dhw_temp_lo: null, dhw_temp_hi: null }));
  const offPaths = dhwPaths(off.dump);
  check("null band values draw nothing -- only the tank curve remains",
    offPaths.length === 1 && dashed(offPaths).length === 0,
    `${offPaths.length} dhw_temp paths`);
  check("and the tank curve keeps exactly the data it had with the band",
    JSON.stringify(ptsOf(off.card, "dhw_temp").map((q) => [q.t, q.v])) ===
    JSON.stringify(ptsOf(on.card, "dhw_temp").map((q) => [q.t, q.v])));

  // v5.1.7's duplicate rule, which the band inherits: a record that has
  // scored pairs but never been wrong answers sigma 0, so both edges land
  // exactly on the curve. That is a zero-width envelope and must not draw.
  const flat = mkCard((p) => ({
    ...p, dhw_temp_lo: p.dhw_temp, dhw_temp_hi: p.dhw_temp,
  }));
  const flatPaths = dhwPaths(flat.dump);
  check("a zero-width band is dropped by the same rule that drops a copied "
    + "zone, not drawn on top of the curve",
    flatPaths.length === 1 && dashed(flatPaths).length === 0,
    `${flatPaths.length} dhw_temp paths`);
  check("and it contributes no tooltip row either",
    !/expected error/.test(hover(flat.card)), hover(flat.card));

  // A hole in the middle must BREAK each dashed edge, not bridge it, and not
  // plot the null as a zero -- a zero would drag the shared temperature axis
  // down and flatten every other curve sharing it.
  const gapFrom = 30, gapTo = 40;
  const gapNulled = new Set(
    plan.dhw_plan.forecast.slice(gapFrom, gapTo).map((p) => Date.parse(p.t)));
  const gapped = mkCard((p, i) =>
    i >= gapFrom && i < gapTo
      ? { ...p, dhw_temp_lo: null, dhw_temp_hi: null }
      : p);
  const gapPaths = dhwPaths(gapped.dump);
  check("a null in the middle breaks each band edge into two paths",
    gapPaths.length === 5 && dashed(gapPaths).length === 4,
    `${gapPaths.length} dhw_temp paths, ${dashed(gapPaths).length} dashed`);
  const gapPts = ptsOf(gapped.card, "dhw_temp_lo");
  check("and no null is plotted -- not as a zero, not as anything",
    gapPts.length > 0 && gapPts.every((q) => !gapNulled.has(q.t)),
    `${gapPts.filter((q) => gapNulled.has(q.t)).length} nulled steps plotted`);
  check("every step that DID have a value is still drawn",
    (() => {
      const kept = new Set(gapPts.map((q) => q.t));
      return ptsOf(on.card, "dhw_temp_lo")
        .filter((q) => !gapNulled.has(q.t))
        .every((q) => kept.has(q.t));
    })());
  check("the hole is a real break: the two segments do not share a step",
    (() => {
      const segs = gapped.card._series
        .find((x) => x.key === "dhw_temp")
        .lines.filter((l) => l.field === "dhw_temp_lo");
      if (segs.length !== 2) return false;
      const endA = segs[0].points[segs[0].points.length - 1].t;
      const startB = segs[1].points[0].t;
      return endA < startB && [...gapNulled].some(
        (t) => t > endA && t < startB);
    })());
  // A segmented field is still ONE trace to the reader: v5.1.7 names every
  // trace in the legend and the tooltip, and naming each fragment would say
  // the same thing three times.
  const chipCount = (dump, key) =>
    (legendOnly(dump).match(
      new RegExp(`data-key="${key}"`, "g")) || []).length;
  // The chip carries other attributes between `data-key` and `title` now
  // (#558 C2's aria-pressed and aria-describedby), so this cannot assume they
  // are adjacent. An anchored match would report every title as empty and
  // pass every "named once" check below on an empty string.
  const legendTitle = (dump, key) => {
    const m = legendOnly(dump).match(
      new RegExp(`data-key="${key}"[^>]*title="([^"]*)"`));
    return m ? m[1] : "";
  };
  // ... and the explanatory sentence is no longer in that title at all: it is
  // the .legend-note the chip points at with aria-describedby (#558 C2).
  const legendNote = (dump, key) => {
    const m = legendOnly(dump).match(
      // The id is scoped to the legend COPY (card-/dlg-), so match the
      // series suffix rather than the whole id.
      new RegExp(`<p class="legend-note" id="hpo-note-[^"]*${key}">([^<]*)</p>`));
    return m ? m[1] : "";
  };
  check("a broken band is still named once and reported once, not once per "
    + "segment",
    chipCount(gapped.dump, "dhw_temp") === 1 &&
    (legendTitle(gapped.dump, "dhw_temp")
      .match(/Hot water, expected error/g) || []).length === 1 &&
    (hover(gapped.card).match(/expected error/g) || []).length === 1,
    legendTitle(gapped.dump, "dhw_temp"));

  // --- what the dashed lines SAY -----------------------------------------
  const ttEn = hover(on.card);
  check("the tooltip names the band as the model's expected error, with a ±",
    /Hot water, expected error: ±[\d.]+ °C/.test(ttEn), ttEn);
  check("the solid tank row still reads as an absolute temperature",
    /DHW tank temperature: [\d.-]+ °C/.test(ttEn), ttEn);
  check("the band is ONE row, not two absolute temperatures nobody asked for",
    (ttEn.match(/expected error/g) || []).length === 1 &&
    !/dhw_temp_lo|dhw_temp_hi/.test(ttEn), ttEn);
  const ttOff = hover(off.card);
  check("with no band there is no expected-error row to mislead anyone",
    !/expected error/.test(ttOff) && /DHW tank temperature:/.test(ttOff), ttOff);

  // The legend chip carries the explanation, which is where a reader puzzled
  // by a dashed line actually looks.
  const legEn = legendOnly(on.dump);
  check("the legend says what the tank's dashed pair is",
    /widens further ahead/.test(legendNote(on.dump, "dhw_temp")),
    legendNote(on.dump, "dhw_temp"));
  // v5.1.9: ONE chip per series, extras named inside its title. The band
  // gets no chip of its own and must not: the chip toggles the series, and
  // there is no such thing as hiding one edge of it.
  check("and it is the tank's own single chip that says so, not a second one",
    chipCount(on.dump, "dhw_temp") === 1 &&
    /also drawn: Hot water, expected error\./.test(
      legendTitle(on.dump, "dhw_temp")),
    legendTitle(on.dump, "dhw_temp"));
  // The sentence used to ride in the chip's `title` for exactly one reason.
  // Stretched across the legend row it would push every other chip off the
  // card. #558 C2 keeps the chip the size it was and gives the sentence a row
  // of its own underneath. A `title` renders on hover and on nothing
  // else: a keyboard user never reaches it and a touch device has no hover
  // to give. So: still not inside the button, and now genuinely rendered.
  check("the explanation is a row of its own, not text inside the chip",
    />DHW tank temperature\s*<\/button>/.test(legEn) &&
    !/>[^<]*widens further ahead[^<]*<\/button>/.test(legEn) &&
    /widens further ahead/.test(legendNote(on.dump, "dhw_temp")), legEn);
  // The band is named ONCE in that title, not once per edge -- which is the
  // whole point of enumerating traces through `_extraFields`: a legend
  // rewritten to stop repeating a name must not start repeating this one.
  // Counted on the band's NAME, not on the words "expected error": the
  // explanatory sentence that follows legitimately contains them again.
  check("and it names the pair once, not once per edge",
    (legendTitle(on.dump, "dhw_temp")
      .match(/Hot water, expected error/g) || []).length === 1 &&
    !/DHW tank temperature.*also drawn.*DHW tank temperature/.test(
      legendTitle(on.dump, "dhw_temp")),
    legendTitle(on.dump, "dhw_temp"));

  // A band is a PAIR or it is nothing. Either edge can go missing on its own
  // (a key absent from the payload, an edge published null the whole way
  // across, or an edge dropped by v5.1.7's duplicate rule). Before this
  // was enforced the card drew ONE dashed line hugging the curve, still
  // offered the "expected error" legend chip, and reported nothing in the
  // tooltip. Three parts of the card disagreeing about whether a band exists.
  for (const [how, mut] of [
    ["the high edge absent",
      (p) => { const q = { ...p }; delete q.dhw_temp_hi; return q; }],
    ["the low edge absent",
      (p) => { const q = { ...p }; delete q.dhw_temp_lo; return q; }],
    ["the high edge null throughout", (p) => ({ ...p, dhw_temp_hi: null })],
    ["the low edge null throughout", (p) => ({ ...p, dhw_temp_lo: null })],
  ]) {
    const half = mkCard(mut);
    const paths = dhwPaths(half.dump);
    check(`with ${how} the card draws no band at all, not half of one`,
      paths.length === 1 && dashed(paths).length === 0,
      `${paths.length} dhw_temp paths, ${dashed(paths).length} dashed`);
    check(`and offers no expected-error chip for a band it is not drawing`,
      !/expected error/.test(legendOnly(half.dump)),
      legendOnly(half.dump));
    check(`and the tank curve itself is untouched`,
      ptsOf(half.card, "dhw_temp").length ===
      ptsOf(on.card, "dhw_temp").length);
  }

  // --- the legend toggle --------------------------------------------------
  const chipFor = (c, key) =>
    [...c.shadowRoot.querySelectorAll(".chip")]
      .find((el) => el.getAttribute("data-key") === key);
  // `_onLegendClick` reads `currentTarget`, which the stub's dispatch does
  // not set, so the handler is called directly with the chip as its target.
  const clickChip = (c, key) => {
    c.dialog.open();
    const el = chipFor(c, key);
    for (const f of el._listeners.click || []) {
      f({ currentTarget: el, stopPropagation() {}, preventDefault() {} });
    }
    c.dialog.close();
    const closed = collect(c.shadowRoot).join("\n");
    return `${closed}\n${legendOnly(expandedDump(c))}`;
  };
  const toggled = mkCard(null);
  const hiddenDump = clickChip(toggled.card, "dhw_temp");
  check("turning the tank series off takes its band with it",
    dhwPaths(hiddenDump).length === 0,
    `${dhwPaths(hiddenDump).length} dhw_temp paths after the toggle`);
  // Compared against the SAME card before the toggle, not against the
  // two-zone card above: the point is that hiding one series leaves the
  // other exactly as it was.
  const housePaths = (dump) =>
    [...dump.matchAll(/<path class="series" data-key="house_temp"[^>]*>/g)]
      .map((m) => m[0]);
  // Trace count and dash treatment, not path geometry: hiding a series frees
  // the shared temperature axis to rescale, so the remaining curve's
  // coordinates legitimately move. What must not change is how many traces
  // the room series has and which of them are dashed.
  const dashCount = (paths) =>
    paths.filter((x) => /stroke-dasharray/.test(x)).length;
  check("while the room's own traces are untouched -- one chip, one series",
    housePaths(hiddenDump).length === housePaths(on.dump).length &&
    dashCount(housePaths(hiddenDump)) === dashCount(housePaths(on.dump)),
    `${housePaths(hiddenDump).length}/${dashCount(housePaths(hiddenDump))} vs `
    + `${housePaths(on.dump).length}/${dashCount(housePaths(on.dump))}`);
  check("and the chip count is unchanged: the room keeps its own chips",
    chipCount(hiddenDump, "house_temp") === chipCount(on.dump, "house_temp"),
    `${chipCount(hiddenDump, "house_temp")} vs `
    + `${chipCount(on.dump, "house_temp")}`);
  const backDump = clickChip(toggled.card, "dhw_temp");
  check("and turning it back on restores the curve and both band edges",
    dhwPaths(backDump).length === 3 && dashed(dhwPaths(backDump)).length === 2,
    `${dhwPaths(backDump).length} paths, `
    + `${dashed(dhwPaths(backDump)).length} dashed`);
  const hoverHidden = (() => {
    clickChip(toggled.card, "dhw_temp");
    const tt = hover(toggled.card);
    clickChip(toggled.card, "dhw_temp");
    return tt;
  })();
  check("a hidden tank series contributes no band row to the tooltip either",
    !/expected error/.test(hoverHidden) &&
    !/DHW tank temperature:/.test(hoverHidden), hoverHidden);

  // --- naming the band WITHOUT a chip of its own --------------------------
  //
  // This branch draws one chip per named trace. A sibling change replaces
  // that with one chip per SERIES, naming the rest of its traces inside that
  // chip's `title`. The band must not assume either shape: what it owes any
  // such consumer is that "how many traces are there, and what is each
  // called" has a right answer, which is `_extraFields` + `_lineLabel`.
  // Asserted against those two directly, because the markup this branch
  // happens to render cannot show it.
  //
  // Both failure modes here are silent and would ship. Iterating `lines`
  // instead of `_extraFields` names a band twice and a gapped trace once per
  // fragment. Without `extraLabels` an edge falls back to the series
  // label and calls itself "DHW tank temperature" -- a second, wrong
  // absolute temperature in a legend built to remove duplicates.
  {
    const traces = (c, key) => {
      const s = c._series.find((x) => x.key === key);
      return extraFields(s).map((line) => lineLabelOf(c)(s, line));
    };
    check("the band is ONE named trace, however many paths draw it",
      JSON.stringify(traces(on.card, "dhw_temp")) ===
        JSON.stringify(["Hot water, expected error"]),
      JSON.stringify(traces(on.card, "dhw_temp")));
    check("and it stays one when a hole splits both edges in two",
      JSON.stringify(traces(gapped.card, "dhw_temp")) ===
        JSON.stringify(["Hot water, expected error"]),
      JSON.stringify(traces(gapped.card, "dhw_temp")));
    check("neither edge ever answers to the tank curve's own name",
      !traces(on.card, "dhw_temp").includes("DHW tank temperature"),
      JSON.stringify(traces(on.card, "dhw_temp")));
    // The collapse is the BAND's, not every extra's: two floors are two
    // real temperatures and must keep two names.
    check("while the room's two floors stay two separately named traces",
      JSON.stringify(traces(twoZoneEl, "house_temp")) ===
        JSON.stringify(["Upper floor", "Lower floor"]),
      JSON.stringify(traces(twoZoneEl, "house_temp")));
    check("and a series with no band is unaffected by any of it",
      traces(on.card, "house_temp").length === 0,
      JSON.stringify(traces(on.card, "house_temp")));
    check("the explanation is fetched per trace too, so a one-chip legend "
      + "can reach it",
      (() => {
        const s = on.card._series.find((x) => x.key === "dhw_temp");
        const zs = twoZoneEl._series.find((x) => x.key === "house_temp");
        return /widens further ahead/.test(
          lineNote(s, extraFields(s)[0])) &&
          lineNote(zs, extraFields(zs)[0]) === "";
      })());
  }

  // Swedish: both dictionaries carry the new keys, or the band is explained
  // to half the users only.
  const sv = mkCard(null, "sv-SE");
  const svTt = hover(sv.card);
  check("the band is named in Swedish too",
    /Varmvatten, förväntat fel: ±[\d.]+ °C/.test(svTt), svTt);
  check("the Swedish legend explains the dashed pair",
    /förväntade fel/.test(legendOnly(sv.dump)), legendOnly(sv.dump));
  check("and no English band string leaks into the Swedish render",
    !/expected error/.test(svTt) && !/expected error/.test(legendOnly(sv.dump)),
    svTt);
}

// --- Scenario: DHW band display overlay (option 1 + option 3) --------------
//
// Card-only. Published forecast lo/hi stay the historical lead envelope;
// the chart may replace the live sample and floor in-window lo. Collapse-
// after-heat (option 2) is not on.
{
  const TANK = "sensor.heat_pump_optimizer_dhw_temperature";
  const overlayDhwDisplay = (() => {
    try { return fn("overlayDhwDisplay"); } catch { return null; }
  })();
  const stamp = (y, mo, d, h, mi = 0) => {
    const p = (n) => String(n).padStart(2, "0");
    return `${y}-${p(mo)}-${p(d)}T${p(h)}:${p(mi)}:00`;
  };
  // Thursday / Saturday in the plan_view.py week (2026-01-15 is Thursday).
  const thu0600 = stamp(2026, 1, 15, 6, 0);
  const thu0615 = stamp(2026, 1, 15, 6, 15);
  const thu2030 = stamp(2026, 1, 15, 20, 30);
  const thu2145 = stamp(2026, 1, 15, 21, 45);
  const thu2300 = stamp(2026, 1, 15, 23, 0);
  const sat0700 = stamp(2026, 1, 17, 7, 0);
  const sat0800 = stamp(2026, 1, 17, 8, 0);
  const sample = (t, temp, lo, hi, extra) => ({
    t, dhw_temp: temp, dhw_temp_lo: lo, dhw_temp_hi: hi, ...(extra || {}),
  });
  const published = [
    sample(thu0600, 53.74, 49.44, 58.04, { reason: "dhw_ready", dhw_power: 4.8 }),
    sample(thu0615, 53.5, 49.2, 57.8, { reason: "idle", dhw_power: 0 }),
    sample(thu2030, 45.21, 38.21, 52.21, { reason: "dhw_window", dhw_power: 2.1 }),
    sample(thu2145, 45.2, 38.2, 52.2, { reason: "idle", dhw_power: 0 }),
    sample(thu2300, 42.89, 34.79, 50.99, { reason: "idle", dhw_power: 0 }),
  ];
  const WINDOWS = "06:00-08:30, 17:00-22:00";
  const W = 45;
  const apply = (fc, opts) =>
    overlayDhwDisplay ? overlayDhwDisplay(fc, opts) : null;
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const ptsOf = (c, field) => {
    const s = c._series.find((x) => x.key === "dhw_temp");
    return s.lines.filter((l) => l.field === field).flatMap((l) => l.points);
  };
  const hoverAt = (c, t) => {
    const plot = c._plot;
    const x = plot
      ? plot.scaleX(t)
      : 400;
    c._onPointerMove({
      clientX: x,
      currentTarget: { getBoundingClientRect: () => ({ width: 900, left: 0 }) },
    });
    const tt = c.shadowRoot.querySelector(".tooltip");
    return (tt && tt._html) || "";
  };

  check("overlayDhwDisplay is the display-layer overlay",
    typeof overlayDhwDisplay === "function");

  const noProbe = apply(published, {
    probe: null, now: Date.parse(thu0600), windowMin: W, windowsSpec: "",
  });
  check("with no probe the published centres and edges are unchanged",
    noProbe && same(noProbe, published),
    noProbe ? JSON.stringify(noProbe[0]) : "no overlay");
  check("and the input forecast is not mutated",
    published[0].dhw_temp === 53.74 && published[0].dhw_temp_lo === 49.44);

  const liveNow = Date.parse(thu0600);
  const live = apply(published, {
    probe: 50.004, now: liveNow, windowMin: W, windowsSpec: "",
  });
  check("a live probe replaces the first displayed centre and omits the band",
    live && live[0].dhw_temp === 50 && live[0].t === thu0600 &&
    live[0].dhw_temp_lo == null && live[0].dhw_temp_hi == null,
    live ? JSON.stringify(live[0]) : "no overlay");
  check("later published centres stay on the live overlay when there is no clip",
    live && live[2].dhw_temp === 45.21 && live[2].dhw_temp_lo === 38.21);

  const farNow = Date.parse(thu0600) + 3 * 3600 * 1000;
  const prepended = apply(published, {
    probe: 50, now: farNow, windowMin: W, windowsSpec: "",
  });
  check("a stale now prepends a display-only probe sample and leaves the first plan step",
    prepended && prepended.length === published.length + 1 &&
    Date.parse(prepended[0].t) === farNow &&
    prepended[0].dhw_temp === 50 &&
    prepended[0].dhw_temp_lo == null &&
    prepended[1].dhw_temp === 53.74 && prepended[1].dhw_temp_lo === 49.44,
    prepended ? JSON.stringify(prepended[0]) : "no overlay");

  const unknown = apply(published, {
    probe: null, now: liveNow, windowMin: W, windowsSpec: WINDOWS,
  });
  check("an unavailable probe does not invent a tank sample",
    unknown && unknown[0].dhw_temp === 53.74 && unknown[0].t === thu0600);

  const clipped = apply(published, {
    probe: null, now: liveNow, windowMin: W, windowsSpec: WINDOWS,
  });
  check("an in-window heating step floors displayed lo at the window minimum",
    clipped && clipped[2].dhw_temp_lo === 45 && clipped[2].dhw_temp_hi === 52.21 &&
    clipped[2].dhw_temp === 45.21,
    clipped ? JSON.stringify(clipped[2]) : "no overlay");
  check("idle-in-window is clipped too, not only reason==dhw_window",
    clipped && clipped[3].reason === "idle" && clipped[3].dhw_temp_lo === 45,
    clipped ? JSON.stringify(clipped[3]) : "no overlay");
  check("a step outside the windows keeps its published lo",
    clipped && clipped[4].dhw_temp === 42.89 && clipped[4].dhw_temp_lo === 34.79,
    clipped ? JSON.stringify(clipped[4]) : "no overlay");
  // #4242: a window opens at the start of the plan step it falls in, as the
  // plan binds it: 20:40 opens at the 20:30 step; 21:45 is past its close.
  const offGrid = apply(published, {
    probe: null, now: liveNow, windowMin: W, windowsSpec: "20:40-21:00",
  });
  check("a window opening inside a step floors that step's lo, as the plan binds it (#4242)",
    offGrid && offGrid[2].dhw_temp_lo === 45 && offGrid[3].dhw_temp_lo === 38.2,
    offGrid ? JSON.stringify(offGrid.slice(2, 4)) : "no overlay");

  const inverted = apply(
    [sample(thu2030, 44.0, 38.0, 50.0, { reason: "dhw_window" })],
    { probe: null, now: Date.parse(thu2030), windowMin: W, windowsSpec: WINDOWS },
  );
  check("a centre below the window minimum is not inverted by the clip",
    inverted && inverted[0].dhw_temp === 44.0 && inverted[0].dhw_temp_lo === 38.0);

  const noWin = apply(published, {
    probe: null, now: liveNow, windowMin: W, windowsSpec: "",
  });
  check("empty windows do not clip",
    noWin && noWin[2].dhw_temp_lo === 38.21);

  const liveClipped = apply(published, {
    probe: 50, now: liveNow, windowMin: W, windowsSpec: WINDOWS,
  });
  check("the clip does not put a band back on the probe sample",
    liveClipped && liveClipped[0].dhw_temp === 50 &&
    liveClipped[0].dhw_temp_lo == null && liveClipped[0].dhw_temp_hi == null);

  const weekly = "weekdays 06:00-08:30, weekend 08:00-09:30";
  const satIn = apply(
    [sample(sat0800, 46.0, 38.0, 54.0, { reason: "idle" })],
    { probe: null, now: Date.parse(sat0800), windowMin: W, windowsSpec: weekly },
  );
  const satOut = apply(
    [sample(sat0700, 46.0, 38.0, 54.0, { reason: "idle" })],
    { probe: null, now: Date.parse(sat0700), windowMin: W, windowsSpec: weekly },
  );
  check("a Saturday hour inside the weekend window is clipped",
    satIn && satIn[0].dhw_temp_lo === 45, satIn && JSON.stringify(satIn[0]));
  check("a Saturday hour inside the weekday window is not clipped",
    satOut && satOut[0].dhw_temp_lo === 38.0, satOut && JSON.stringify(satOut[0]));

  const night = [sample(stamp(2026, 1, 15, 3, 0), 46.0, 38.0, 54.0)];
  const always = apply(night, {
    probe: null, now: Date.parse(night[0].t), windowMin: W, windowsSpec: "always",
  });
  const fullDay = apply(night, {
    probe: null, now: Date.parse(night[0].t), windowMin: W, windowsSpec: "00:00-24:00",
  });
  check("a full-day window clips the whole horizon",
    always && always[0].dhw_temp_lo === 45 &&
    fullDay && fullDay[0].dhw_temp_lo === 45,
    always && JSON.stringify(always[0]));

  // Option 2 is off: a later step must keep the published half-width, not
  // a re-clock from the last qualifying heat.
  const afterHeat = apply(published, {
    probe: null, now: liveNow, windowMin: W, windowsSpec: "",
  });
  check("collapse-after-heat is not applied: later published σ stays",
    afterHeat && afterHeat[4].dhw_temp_lo === 34.79 &&
    afterHeat[4].dhw_temp_hi === 50.99);

  const savedDate = ctx.Date;
  const firstT = Date.parse(plan.dhw_plan.forecast[0].t);
  const firstPub = plan.dhw_plan.forecast[0];
  const mkLive = (tankState, at, extra) => {
    ctx.Date = frozenDateClass(Date, at);
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    if (extra) Object.assign(states[DEFAULT_DHW].attributes, extra);
    if (tankState !== undefined) {
      states[TANK] = tankState;
    }
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states };
    c.legend.hidden = {};
    c.hass = { states };
    return c;
  };

  const noSensor = mkLive(undefined, firstT);
  const firstPlotted = ptsOf(noSensor, "dhw_temp")[0];
  check("without a tank sensor the first plotted sample is the published first point",
    firstPlotted && firstPlotted.v === firstPub.dhw_temp,
    firstPlotted && `${firstPlotted.v} vs published ${firstPub.dhw_temp}`);

  const liveCard = mkLive({ state: "50.0", attributes: {} }, firstT);
  const livePts = ptsOf(liveCard, "dhw_temp");
  const liveLo = ptsOf(liveCard, "dhw_temp_lo");
  const liveHi = ptsOf(liveCard, "dhw_temp_hi");
  check("with a live tank sensor the first displayed sample is the probe",
    livePts[0] && livePts[0].v === 50,
    livePts[0] && String(livePts[0].v));
  check("and that probe sample has no dashed extras",
    liveLo.every((q) => q.t !== livePts[0].t) &&
    liveHi.every((q) => q.t !== livePts[0].t),
    `${liveLo.filter((q) => livePts[0] && q.t === livePts[0].t).length} lo extras`);
  const liveTt = hoverAt(liveCard, livePts[0].t);
  check("the tooltip at the probe sample has no expected-error row",
    /DHW tank temperature: 50/.test(liveTt) && !/expected error/.test(liveTt),
    liveTt);
  check("the published HA forecast is not rewritten by the overlay",
    liveCard.hass.states[DEFAULT_DHW].attributes.forecast[0].dhw_temp ===
      firstPub.dhw_temp &&
    liveCard.hass.states[DEFAULT_DHW].attributes.forecast[0].dhw_temp_lo ===
      firstPub.dhw_temp_lo);

  const dead = mkLive({ state: "unavailable", attributes: {} }, firstT);
  check("an unavailable tank sensor leaves the published first point on the chart",
    ptsOf(dead, "dhw_temp")[0].v === firstPub.dhw_temp);

  const unknownSt = mkLive({ state: "unknown", attributes: {} }, firstT);
  check("an unknown tank sensor leaves the published first point on the chart",
    ptsOf(unknownSt, "dhw_temp")[0].v === firstPub.dhw_temp);

  if (savedDate === undefined) delete ctx.Date;
  else ctx.Date = savedDate;
  const hourOf = (iso) => {
    const d = new Date(Date.parse(iso));
    return d.getHours() + d.getMinutes() / 60;
  };
  const clockIn = (iso) => {
    const h = hourOf(iso);
    return (h >= 6 && h < 8.5) || (h >= 17 && h < 22);
  };
  const winStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  winStates[DEFAULT_DHW].attributes.dhw_windows = WINDOWS;
  const winCard = (() => {
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: winStates };
    c.legend.hidden = {};
    c.hass = { states: winStates };
    return c;
  })();
  const winLoAt = new Map(ptsOf(winCard, "dhw_temp_lo").map((q) => [q.t, q.v]));
  const winMidAt = new Map(ptsOf(winCard, "dhw_temp").map((q) => [q.t, q.v]));
  const inWinPub = plan.dhw_plan.forecast.filter(
    (p) => clockIn(p.t) && p.dhw_temp >= W && p.dhw_temp_lo != null &&
      winLoAt.has(Date.parse(p.t)));
  const outWinPub = plan.dhw_plan.forecast.filter(
    (p) => !clockIn(p.t) && p.dhw_temp_lo != null &&
      winLoAt.has(Date.parse(p.t)));
  check("the card floors every in-window plotted lo at the window minimum",
    inWinPub.length > 0 && inWinPub.every((p) => {
      const lo = winLoAt.get(Date.parse(p.t));
      const mid = winMidAt.get(Date.parse(p.t));
      return lo >= W && lo <= mid;
    }),
    `${inWinPub.length} in-window plotted steps`);
  check("and a step outside the windows keeps its published lo on the card",
    outWinPub.length > 0 && outWinPub.every((p) =>
      winLoAt.get(Date.parse(p.t)) === p.dhw_temp_lo),
    `${outWinPub.length} outside-window plotted steps`);
  const winNote = (expandedDump(winCard).match(
    /<p class="legend-note" id="hpo-note-[^"]*dhw_temp">([^<]*)<\/p>/) || ["", ""])[1];
  check("the floored-band legend names the window-minimum floor",
    /floored at the window minimum|window minimum/.test(winNote), winNote);

  // #1260: the band prefers the resolved per-day schedule the plan was
  // actually made against. Same payload, one added attribute: the resolved
  // spec names a weekday window the configured spec does not, and the
  // floored band follows the RESOLVED one, not the configured one.
  const RESOLVED = "weekdays 18:30-22:00";
  const resStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  resStates[DEFAULT_DHW].attributes.dhw_windows = WINDOWS;
  resStates[DEFAULT_DHW].attributes.dhw_windows_spec = WINDOWS;
  resStates[DEFAULT_DHW].attributes.dhw_windows_resolved = RESOLVED;
  const resCard = (() => {
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: resStates };
    c.legend.hidden = {};
    c.hass = { states: resStates };
    return c;
  })();
  const resLoAt = new Map(ptsOf(resCard, "dhw_temp_lo").map((q) => [q.t, q.v]));
  const resMidAt = new Map(ptsOf(resCard, "dhw_temp").map((q) => [q.t, q.v]));
  const inResolved = plan.dhw_plan.forecast.filter((p) => {
    const h = hourOf(p.t);
    return h >= 18.5 && h < 22 && p.dhw_temp >= W && p.dhw_temp_lo != null &&
      resLoAt.has(Date.parse(p.t));
  });
  const inOldOnly = plan.dhw_plan.forecast.filter((p) => {
    const h = hourOf(p.t);
    return clockIn(p.t) && !(h >= 18.5 && h < 22) && p.dhw_temp >= W &&
      p.dhw_temp_lo != null && resLoAt.has(Date.parse(p.t));
  });
  const inResolvedLowLo = inResolved.filter((p) => p.dhw_temp_lo < W);
  check("the plan-tab band floors the hours the RESOLVED schedule names",
    inResolved.length > 0 && inResolved.every((p) => {
      const lo = resLoAt.get(Date.parse(p.t));
      return lo >= W && lo <= resMidAt.get(Date.parse(p.t));
    }) && inResolvedLowLo.length > 0,
    `${inResolved.length} resolved-window steps, ${inResolvedLowLo.length} published below the floor`);
  check("and hours only the CONFIGURED schedule names keep their published lo",
    inOldOnly.length > 0 && inOldOnly.every((p) =>
      resLoAt.get(Date.parse(p.t)) === p.dhw_temp_lo),
    `${inOldOnly.length} configured-only steps`);
  // The what-if editor is NOT moved by the resolved spec: it edits the
  // configuration it saves, so it keeps reading `dhw_windows_spec`.
  const editStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  editStates[DEFAULT_DHW].attributes.dhw_windows_spec = WINDOWS;
  editStates[DEFAULT_DHW].attributes.dhw_windows_resolved = RESOLVED;
  const editCard = build(editStates, { what_if: true });
  editCard._hass = mkHass(editCard._hass.states);
  editCard._onCardClick({});
  const editRows = editCard.whatIf.draft().dhwWindows;
  check("the what-if editor still pre-fills from the configured spec",
    editRows.length === 2 && editRows[0].days === "daily" &&
    editRows[0].start === "06:00" && editRows[1].end === "22:00",
    JSON.stringify(editRows));
}


// ===========================================================================
// Card setup and what-if surfaces (a2)
// ===========================================================================

// --- Scenario: hot water guaranteed until midnight -------------------------
// `dhw_schedule.format_windows` renders a window that runs to the end of the
// day as "20:00-24:00" ON PURPOSE, and `parse_windows` reads it straight back
// to the same window. The card's `hourOf` has no 24:00 — nor should it, since
// it also parses `<input type="time">` values and there is no 24:00 in one.
//
// The two paths differ, and only one of them was broken:
//
//   * The SAVE path and the Apply button both call `_onSlotEdit` first, which
//     re-reads the window rows out of the DOM, where the browser has already
//     turned an unrepresentable 24:00 into something a time input can hold.
//   * The slider path does NOT. `_onWhatIfInput` writes one number into the
//     memoised draft and schedules `_runWhatIf`, which validates that draft —
//     the one seeded straight from the sensor's published "20:00-24:00".
//
// So a household whose hot water is guaranteed until midnight could not price
// a single change: every simulate was refused by the card itself, with a
// message blaming the schedule the integration had just published.
{
  const calls = [];
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.day_start_hour = 7;
  st[DEFAULT_SPACE].attributes.day_end_hour = 22;
  st[DEFAULT_DHW].attributes.dhw_windows = "20:00-24:00";
  const mid = build(st, { what_if: true });
  mid._hass = {
    states: st,
    callService: async (domain, service, data) => {
      calls.push({ domain, service, data });
      return { response: { results: { abc: simResult } } };
    },
  };
  mid._onCardClick({});

  const seeded = mid.whatIf.draft().dhwWindows;
  check("the editor seeds one window from the published schedule",
    seeded.length === 1 && seeded[0].start === "20:00",
    JSON.stringify(seeded));

  // The slider path: nothing re-reads the DOM, so what is validated is the
  // seeded draft itself.
  mid.whatIf.onInput({
    stopPropagation() {},
    target: { value: "21.5", classList: { contains: () => false } },
  });
  clearTimeout(mid.whatIf.timer);
  mid.whatIf.timer = null;
  await mid.whatIf.run();
  const sims = calls.filter((c) => c.service === "simulate_plan");
  check("a 20:00-24:00 household reaches simulate_plan",
    sims.length === 1,
    `${calls.length} service call(s): ${JSON.stringify(calls.map((c) => c.service))}`);
  check("and the panel does not call the house's own schedule invalid",
    !/not a valid time/.test(
      mid.shadowRoot.querySelector(".wi-result").textContent || ""),
    mid.shadowRoot.querySelector(".wi-result").textContent);
  // What it prices has to still be the window the house runs. "20:00-00:00"
  // is the same window to `parse_windows`; anything else is a different
  // schedule wearing the same label.
  check("and the window it prices is still the one the house runs",
    sims.length === 1 && sims[0].data.dhw_windows === "20:00-00:00",
    sims.length === 1 ? JSON.stringify(sims[0].data.dhw_windows) : "no call");

  // A window that is genuinely not a time still stops the run — and now says
  // WHICH one, because a household with four windows given "one of them is
  // wrong" has to check all four by hand.
  mid.whatIf.draft().dhwWindows = [
    { start: "06:00", end: "08:00" },
    { start: "17:00", end: "25:70" },
  ];
  const beforeBad = calls.length;
  await mid.whatIf.run();
  check("a genuinely malformed window still stops the run",
    calls.length === beforeBad,
    JSON.stringify(calls.slice(beforeBad).map((c) => c.service)));
  check("and the error names the window that is wrong",
    /17:00-25:70/.test(
      mid.shadowRoot.querySelector(".wi-result").textContent || ""),
    mid.shadowRoot.querySelector(".wi-result").textContent);
  check("without naming the windows that are fine",
    !/06:00-08:00/.test(
      mid.shadowRoot.querySelector(".wi-result").textContent || ""),
    mid.shadowRoot.querySelector(".wi-result").textContent);
}

// --- Scenario: the slot menu's document listener is not for keeps ----------
// The menu parks an Escape handler on the DOCUMENT, because a mouse-opened
// menu leaves focus on the chart and the menu element never sees the key.
// Two paths dropped the menu without dropping the listener:
//
//   * `_render` replaces the whole shadow root — on the coordinator's
//     schedule, not the user's — so the menu element is destroyed under the
//     open menu on the next plan refresh.
//   * `disconnectedCallback` never called `_closeSlotMenu` at all, so a card
//     scrolled off a dashboard left its listener behind for the lifetime of
//     the page: one per card visit.
{
  const kb = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  const count = () => (docListeners.keydown || []).length;
  const base = count();
  kb.dialog.open();
  const openMenu = (card) => {
    // The editor's chart, which is the dialog's (D4-02).
    const svgs = chartSvgs(card.shadowRoot);
    const svg = svgs[svgs.length - 1];
    const slot = svg.querySelector(".slot-hit");
    const runs = card.manual.draft()[slot.dataset.channel] || [];
    const run = runs[Number(slot.dataset.index)];
    card.lanes.openMenu(slot.dataset.channel,
      (run.start + run.end) / 2, 120, 300, svg);
  };

  check("no card leaves a document keydown listener behind at rest",
    base === 0, `${base} listener(s) already parked`);
  openMenu(kb);
  check("an open slot menu parks exactly one document keydown listener",
    !!kb.lanes.menu && count() === base + 1, `${count()} listener(s)`);

  // A plan refresh. The menu's markup goes with the shadow root either way;
  // the question is whether its listener does.
  kb._render();
  check("a re-render takes the menu's document listener with the menu",
    count() === base, `${count()} listener(s), expected ${base}`);
  check("and leaves no menu state behind on the card",
    kb.lanes.menu === null && kb.lanes.menuEscape === null,
    `slotMenu=${kb.lanes.menu} escape=${kb.lanes.menuEscape}`);

  // Repeated refreshes with a menu open each time must not accumulate.
  for (let i = 0; i < 5; i++) { openMenu(kb); kb._render(); }
  check("five open-and-refresh cycles leak nothing",
    count() === base, `${count()} listener(s), expected ${base}`);

  // Teardown: the card is removed from the dashboard with its menu open.
  openMenu(kb);
  check("the menu is open before the card goes away",
    count() === base + 1, `${count()} listener(s)`);
  kb.disconnectedCallback();
  check("disconnecting the card releases the document listener too",
    count() === base, `${count()} listener(s), expected ${base}`);
  check("and the whole page is back to no parked keydown listeners",
    count() === 0, `${count()} listener(s)`);
}

// --- Scenario: the Setup tab before the first solve ------------------------
// `sensor.py` publishes `setup_topology` with no plan at all, and says why in
// as many words: "Configuration-derived, so it exists before the first plan
// does; the card's setup page should not need a solve to draw." The card
// gated the expand affordance AND the dialog on plan data, so the one page
// that could have told a user which sensor is missing was reachable only
// after a solve that the missing sensor was preventing.
{
  const preStates = {};
  preStates[DEFAULT_SPACE] = {
    state: "unknown",
    attributes: {
      plan_kind: "space",
      friendly_name: "Space Heating Plan",
      manual_plan_window_hours: 6,
      setup_topology: setupTopo(),
      currency: "SEK",
    },
  };
  preStates[DEFAULT_DHW] = {
    state: "unknown",
    attributes: { plan_kind: "dhw", friendly_name: "DHW Heating Plan",
      currency: "SEK" },
  };
  preStates["sensor.livingroom"] = { state: "21.3",
    attributes: { unit_of_measurement: "°C", friendly_name: "Living room" } };
  const pre = build(preStates);
  const preDump = collect(pre.shadowRoot).join("\n");
  check("with no plan the card still says there is no plan",
    /no plan data/i.test(preDump), preDump.slice(0, 200));
  check("but it still offers a way in to the setup page",
    /class="expand"/.test(preDump),
    "no expand affordance rendered");

  pre._onExpandClick({ stopPropagation() {} });
  const openDump = collect(pre.shadowRoot).join("\n");
  check("expanding before the first solve opens the dialog",
    pre.dialog.expanded === true && /<dialog/.test(openDump),
    `expanded=${pre.dialog.expanded}`);
  check("and it lands on the setup page rather than an empty plan",
    pre.dialog.page === "setup" && /class="setup-page"/.test(openDump),
    `page=${pre.dialog.page}`);
  check("the diagram is drawn from the published topology",
    /class="setup-hit"/.test(openDump) && /Indoor temperature/.test(openDump),
    "no clickable slots rendered");
  check("so an unassigned sensor can be assigned without a plan first",
    !!slotHit(pre, "lower_floor_temp_entity"),
    pre.shadowRoot.querySelectorAll(".setup-hit")
      .map((h) => h.dataset.key || `fold:${h.dataset.fold}`).join(", "));
  // The Plan tab is still there and still honest about having nothing.
  const planTab = pre.shadowRoot.querySelectorAll(".dlg-tab")
    .find((t) => t.dataset.page === "plan");
  check("the Plan tab is still offered", !!planTab);
  ((planTab && planTab._listeners.click) || []).forEach((f) =>
    f({ currentTarget: planTab, stopPropagation() {} }));
  // Scoped to the DIALOG's own body: the card underneath says "no plan data"
  // too, so a match anywhere in the shadow root would pass against a dialog
  // page that drew nothing at all.
  const dlgBody = pre.shadowRoot.querySelector("dialog .dlg-body");
  check("and switching to it explains the absence rather than drawing nothing",
    pre.dialog.page === "plan" && !!dlgBody &&
    /no plan data/i.test(dlgBody.textContent || ""),
    `page=${pre.dialog.page} body=${JSON.stringify(
      (dlgBody && dlgBody.textContent) || null)}`);

  // An install with genuinely nothing published has nothing to expand to:
  // no plan, and no topology either. That empty state stays as it was.
  const nothing = build({});
  check("an install with nothing published still offers no expansion",
    !/class="expand"/.test(collect(nothing.shadowRoot).join("\n")) &&
    !/<ha-card class="clickable"/.test(collect(nothing.shadowRoot).join("\n")));
}

// --- Scenario: what a slot is asking for comes from the slot ---------------
// The picker ranks a matching device_class to the top, which is what makes a
// temperature slot usable on an install with hundreds of sensors. That
// expectation used to live in a hardcoded map inside the card, keyed by slot
// id — a second copy of something `topology._SLOTS` already describes, and
// one that no test touched. It is published on the slot now, beside the
// domains it sits with in the same table.
{
  const bigStates = {};
  for (let i = 0; i < 250; i++) {
    bigStates[`sensor.aaa_meter_${String(i).padStart(3, "0")}`] = {
      state: "3.2",
      attributes: { device_class: "power", unit_of_measurement: "kW",
        friendly_name: `Meter ${String(i).padStart(3, "0")}` },
    };
  }
  bigStates["sensor.zzz_wood_probe"] = {
    state: "71.2",
    attributes: { device_class: "temperature", unit_of_measurement: "°C",
      friendly_name: "Wood probe" },
  };
  const topo = setupTopo();
  topo.slots = topo.slots.map((s) =>
    s.key === "wood_tank_top_entity"
      ? { ...s, device_class: "temperature" }
      : s);
  const card = mkSetup(topo, bigStates);
  const hit = slotHit(card, "wood_tank_top_entity");
  (hit._listeners.click || []).forEach((f) =>
    f({ currentTarget: hit, preventDefault() {}, stopPropagation() {} }));
  const pickerHtml = collect(card.shadowRoot).join("\n");
  const opts = [...pickerHtml.matchAll(/<option value="([^"]*)"/g)]
    .map((m) => m[1]).filter(Boolean);
  check("a slot that wants a temperature ranks one above 250 power meters",
    opts[0] === "sensor.zzz_wood_probe",
    `first five: ${opts.slice(0, 5).join(", ")}`);
  // Ranking, not filtering. A house full of sensors carrying no device
  // class at all is normal, and a picker that hid them would hide the very
  // probe the user is trying to assign.
  check("and hides none of the ones it did not ask for",
    opts.some((id) => /aaa_meter/.test(id)) &&
    opts.length === vm.runInContext("PICKER_MAX_OPTIONS", ctx),
    `${opts.length} options, ${opts.filter((id) => /aaa_meter/.test(id)).length} of them power meters`);
}

// --- Scenario: the assignment the picker could not see ---------------------
// The picker prepends the slot's own entity as the SELECTED option, outside
// the text filter and outside the 200-option cap, because an option that is
// absent reads as "(not configured)" and Assign writes that absence back as a
// clearance. That production line has been there since v5.1.4 — and until now
// nothing reached it. The scenario above assigns
// `sensor.example_2`, which sorts BEFORE 400
// `sensor.zz_probe_*` and therefore lands inside the cap on its own merits;
// replacing `if (chosen && !listed.has(chosen))` with `if (false)` left the
// whole suite green. Three ordinary ways an assignment falls outside the list
// the picker would otherwise build, and the write that used to follow.
{
  const MAX = vm.runInContext("PICKER_MAX_OPTIONS", ctx);
  const bigStates = {};
  for (let i = 0; i < 400; i++) {
    bigStates[`sensor.zz_probe_${String(i).padStart(3, "0")}`] = {
      state: "20.0",
      attributes: { unit_of_measurement: "°C",
        friendly_name: `Probe ${String(i).padStart(3, "0")}` },
    };
  }
  const assignedTo = (id) => {
    const t = setupTopo();
    t.slots = t.slots.map((s) =>
      s.key === "wood_tank_top_entity" ? { ...s, entity: id } : s);
    return t;
  };
  const openAndRead = (card, filter) => {
    const hit = card.shadowRoot.querySelectorAll(".setup-hit")
      .find((h) => h.dataset.key === "wood_tank_top_entity");
    (hit._listeners.click || []).forEach((f) =>
      f({ currentTarget: hit, preventDefault() {}, stopPropagation() {} }));
    if (filter !== undefined) {
      const box = card.shadowRoot.querySelector(".sp-filter");
      box.value = filter;
      (box._listeners.input || []).forEach((f) =>
        f({ currentTarget: box, target: box }));
    }
    const page = collect(card.shadowRoot).join("\n");
    return [...page.matchAll(
      /<option value="([^"]*)"( selected)?>([^<]*)<\/option>/g)]
      .map((mm) => ({ value: mm[1], selected: !!mm[2], text: mm[3] }));
  };

  // (a) Past the cap on its own merits: 400 candidates, and the assigned one
  //     is the last of them alphabetically. The cap is a RENDER bound, so the
  //     answer is 200 listed candidates PLUS the one that is already
  //     configured — not 200 that happen to exclude it.
  const past = mkSetup(assignedTo("sensor.zz_probe_399"), bigStates);
  const pastOpts = openAndRead(past);
  const pastMine = pastOpts.find((o) => o.value === "sensor.zz_probe_399");
  check("an assignment 200 places past the cap is still offered",
    !!pastMine && pastOpts.filter((o) => o.value).length === MAX + 1,
    `${pastOpts.filter((o) => o.value).length} options for 400 candidates, ` +
    `cap ${MAX}`);
  check("and it is the one and only option the picker comes up on",
    !!pastMine && pastMine.selected &&
    pastOpts.filter((o) => o.selected).length === 1,
    JSON.stringify(pastOpts.filter((o) => o.selected)));

  // (b) A filter the assignment does not match. Narrowing the list to look
  //     for something else must not quietly deselect what is configured.
  const filtered = mkSetup(assignedTo("sensor.zz_probe_399"), bigStates);
  const fOpts = openAndRead(filtered, "probe 012");
  check("a filter that excludes the assignment does not drop it",
    fOpts.some((o) => o.value === "sensor.zz_probe_399" && o.selected),
    fOpts.map((o) => o.value).join(", ").slice(0, 120));

  // (c) The strongest form: the assignment is in no list the picker builds,
  //     because the entity is not in `states` at all — renamed, removed, or
  //     an integration that has not come up yet. Ranking and filtering can
  //     never reach it; only the prepend can.
  const gone = mkSetup(assignedTo("sensor.renamed_away"), bigStates);
  const goneOpts = openAndRead(gone);
  const ghost = goneOpts.find((o) => o.value === "sensor.renamed_away");
  check("an assignment that is not a candidate at all is still shown",
    !!ghost && ghost.selected,
    JSON.stringify(goneOpts.slice(0, 3)));
  check("and it is labelled with its raw id, and said to be unavailable",
    !!ghost && ghost.text.includes("sensor.renamed_away") &&
    /not available/i.test(ghost.text),
    ghost && ghost.text);
  // The payload. This is the write that used to arrive as a clearance.
  const calls = [];
  gone._hass.callService = async (d, s2, data) => { calls.push([d, s2, data]); };
  const saveBtn = gone.shadowRoot.querySelector(".sp-save");
  await Promise.all((saveBtn._listeners.click || [])
    .map((f) => f({ stopPropagation() {}, preventDefault() {} })));
  check("and Assign on an untouched picker writes it back, not a clearance",
    calls.length === 1 && calls[0][2].entity_id === "sensor.renamed_away",
    JSON.stringify(calls));
}




// --- Weekly hot-water windows in the schedule editor -------------------------
// v6.2.5 let a hot-water window carry a day selector; the editor showed such a
// schedule flattened to one day and would have saved it that way. The plan
// sensors now publish the configured spec (`dhw_windows_spec`) beside the
// plan's flat reading, every window row carries a day selector, and what is
// sent back is the integration's own grammar.
{
  const weekly = "weekdays 06:00-08:30, weekend 08:00-09:30";
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30"; // the plan's reading: today's set
  st[DEFAULT_DHW].attributes.dhw_windows_spec = weekly;
  const wk = build(st, { what_if: true });
  wk._hass = mkHass(wk._hass.states);
  wk._onCardClick({});
  const rows = wk.whatIf.draft().dhwWindows;
  check("the editor pre-fills from the configured spec, not the plan's flat reading",
    rows.length === 2 && rows[0].days === "weekdays" && rows[0].start === "06:00" &&
    rows[1].days === "weekend" && rows[1].end === "09:30", JSON.stringify(rows));
  const dump = collect(wk.shadowRoot).join("\n");
  check("every window row carries a day selector",
    (dump.match(/class="wi-win-days"/g) || []).length === 2);
  check("with the window's own days selected",
    /<option value="weekdays" selected>Weekdays<\/option>/.test(dump) &&
    /<option value="weekend" selected>Weekend<\/option>/.test(dump));
  check("and the selector is labelled for a screen reader",
    /aria-label="Window 1 days"/.test(dump));
  called = null;
  await wk.whatIf.run();
  check("simulating sends the weekly spec back in the integration's grammar",
    called && called.data.dhw_windows === weekly, called && called.data.dhw_windows);
  // Changing a selector in the editor changes what is sent.
  const sel = wk.shadowRoot.querySelectorAll(".wi-win-days")[1];
  sel.value = "daily";
  wk.whatIf.onSlotEdit({ stopPropagation(){} });
  called = null;
  await wk.whatIf.onApplySlots({ stopPropagation(){} });
  check("a window switched to every day drops its selector",
    called && called.data.dhw_windows === "weekdays 06:00-08:30, 08:00-09:30",
    called && called.data.dhw_windows);
  wk.whatIf.onAddWindow({ stopPropagation(){} });
  check("a new window applies every day",
    wk.whatIf.draft().dhwWindows[2].days === "daily");

  // A day list typed in the options flow is not something the picker offers,
  // but it must survive a round trip through the card untouched.
  const listSpec = "Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30";
  const st2 = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st2[DEFAULT_DHW].attributes.dhw_windows_spec = listSpec;
  const custom = build(st2, { what_if: true });
  custom._hass = mkHass(custom._hass.states);
  custom._onCardClick({});
  const cw = custom.whatIf.draft().dhwWindows;
  check("a day list is read as one selector, its comma and all",
    cw.length === 3 && cw[0].days === "Mo" && cw[1].days === "Tu-Fr" && cw[2].days === "Sa,Su",
    JSON.stringify(cw));
  check("and offered as the row's own option",
    /<option value="Sa,Su" selected>Sa,Su<\/option>/.test(collect(custom.shadowRoot).join("\n")));
  custom.whatIf.onSlotEdit({ stopPropagation(){} });
  called = null;
  await custom.whatIf.run();
  check("and sent back exactly as configured after a pass through the editors",
    called && called.data.dhw_windows === listSpec, called && called.data.dhw_windows);
  // The Swedish editor names the same three sets.
  const sv = new Card();
  sv.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
  sv.hass = { states: st, language: "sv-SE" };
  sv._onCardClick({});
  check("the day sets are named in Swedish too",
    /<option value="weekdays" selected>Vardagar<\/option>/.test(collect(sv.shadowRoot).join("\n")));
  build(st); // leave the module back in English

  // Older integrations publish no spec; the plan's reading is still the source,
  // and an empty spec (nothing configured, windows learned) defers to it too.
  const st3 = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st3[DEFAULT_DHW].attributes.dhw_windows = "17:00-22:00";
  const old = build(st3, { what_if: true });
  old._onCardClick({});
  check("without a published spec the plan's windows still pre-fill the editor",
    old.whatIf.draft().dhwWindows.length === 1 && old.whatIf.draft().dhwWindows[0].days === "daily",
    JSON.stringify(old.whatIf.draft().dhwWindows));
  st3[DEFAULT_DHW].attributes.dhw_windows_spec = "";
  const learned = build(st3, { what_if: true });
  learned._onCardClick({});
  check("an empty spec defers to the learned windows the plan runs on",
    learned.whatIf.draft().dhwWindows.length === 1);
  // A flat spec keeps sending the flat string: nothing changes for a flat install.
  const flat = build((() => { const t = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    t[DEFAULT_DHW].attributes.dhw_windows_spec = "06:00-08:30, 17:00-22:00"; return t; })(), { what_if: true });
  flat._hass = mkHass(flat._hass.states);
  flat._onCardClick({});
  called = null;
  await flat.whatIf.run();
  check("a flat schedule is sent back flat",
    called && called.data.dhw_windows === "06:00-08:30, 17:00-22:00", called && called.data.dhw_windows);
}

// --- #1416: the window day selector offers specific weekdays -----------------
// The backend ships per-weekday keys (`dhw_windows_mon..sun`) and the card's
// own grammar already reads and writes a single day as its day token ("Mo"),
// but the selector offered only the three named sets. So a Monday-only window
// could only be reached by typing it in the options flow.
{
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_DHW].attributes.dhw_windows_spec = "Mo 05:30-07:00, Fr 17:00-19:00";
  const wd = build(st, { what_if: true });
  wd._hass = mkHass(wd._hass.states);
  wd._onCardClick({});
  const dump = collect(wd.shadowRoot).join("\n");
  check("a single-day window pre-fills its own day token",
    wd.whatIf.draft().dhwWindows.length === 2 &&
    wd.whatIf.draft().dhwWindows[0].days === "Mo" &&
    wd.whatIf.draft().dhwWindows[1].days === "Fr",
    JSON.stringify(wd.whatIf.draft().dhwWindows));
  check("the selector offers Monday through Sunday, the day token selected",
    /<option value="Mo" selected>Monday<\/option>/.test(dump) &&
    /<option value="Fr" selected>Friday<\/option>/.test(dump) &&
    /<option value="Su">Sunday<\/option>/.test(dump),
    "expected the seven weekday options, each keyed by its day token");
  // Selecting a weekday and simulating sends that day's token back.
  const sel = wd.shadowRoot.querySelectorAll(".wi-win-days")[0];
  sel.value = "Tu";
  wd.whatIf.onSlotEdit({ stopPropagation(){} });
  called = null;
  await wd.whatIf.run();
  check("a window switched to a weekday keeps that day's token",
    called && called.data.dhw_windows === "Tu 05:30-07:00, Fr 17:00-19:00",
    called && called.data.dhw_windows);
}


// --- #1912 R9-SW-3: silent windows in the schedule editor and chart ----------
// The backend (R9-SW-1) already stores two specs and publishes them on the
// plan sensors. The card edits them beside the hot-water windows: same row
// shape plus an action, the shared fraction slider, overlap refused before
// any call, and the resolved actions drawn as a band in the power panel.
{
  const quietOverlapProblem = fn("quietOverlapProblem");
  check("quietOverlapProblem is the card's overlap predicate",
    typeof quietOverlapProblem === "function");
  check("an off window overlapping a hot-water window is refused with the overlap named",
    typeof quietOverlapProblem("","05:00-07:00","06:00-08:30") === "string"
    && /05:00/.test(quietOverlapProblem("","05:00-07:00","06:00-08:30"))
    && /hot-water/.test(quietOverlapProblem("","05:00-07:00","06:00-08:30")),
    String(quietOverlapProblem("","05:00-07:00","06:00-08:30")));
  check("a silent window may overlap a hot-water window; silent and off may not",
    quietOverlapProblem("05:00-07:00","","06:00-08:30") === null
    && typeof quietOverlapProblem("05:00-07:00","06:00-07:30","") === "string",
    `silent/dhw ${quietOverlapProblem("05:00-07:00","","06:00-08:30")}, `
    + `silent/off ${quietOverlapProblem("05:00-07:00","06:00-07:30","")}`);
  check("an off window on a disjoint day of a weekly spec is allowed",
    quietOverlapProblem("","weekend 08:00-09:00","weekdays 08:00-08:30") === null
    && typeof quietOverlapProblem("","weekend 08:00-09:00","weekend 08:30-08:45") === "string");

  const quietStates = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.quiet_silent_windows_spec = "22:00-06:00";
    st[DEFAULT_SPACE].attributes.quiet_off_windows_spec = "14:00-15:00";
    st[DEFAULT_SPACE].attributes.silent_mode_power_fraction = 0.8;
    st[DEFAULT_DHW].attributes.dhw_windows_spec = "06:00-08:30, 17:00-22:00";
    return st;
  })();
  const qed = build(quietStates, { what_if: true });
  qed._hass = mkHass(qed._hass.states);
  qed._onCardClick({});
  const qDump = collect(qed.shadowRoot).join("\n");
  check("the silent windows list sits under the hot-water windows",
    /class="wi-quiet"/.test(qDump) &&
    qDump.indexOf("wi-windows") < qDump.indexOf("wi-quiet") &&
    /Silent windows/.test(qDump));
  check("each silent row is the hot-water row plus an action select",
    (qDump.match(/class="wi-quiet-window"/g) || []).length === 2 &&
    (qDump.match(/class="wi-quiet-action/g) || []).length === 2 &&
    /<option value="silent" selected>Silent<\/option>/.test(qDump) &&
    /<option value="off" selected>Off<\/option>/.test(qDump),
    `windows=${(qDump.match(/class="wi-quiet-window"/g) || []).length} ` +
    `actions=${(qDump.match(/class="wi-quiet-action/g) || []).length} ` +
    `silent=${/<option value="silent" selected>Silent<\/option>/.test(qDump)} ` +
    `off=${/<option value="off" selected>Off<\/option>/.test(qDump)}`);
  check("the draft splits the two published specs by action",
    qed.whatIf.draft().quietWindows.length === 2 &&
    qed.whatIf.draft().quietWindows[0].action === "silent" &&
    qed.whatIf.draft().quietWindows[0].start === "22:00" &&
    qed.whatIf.draft().quietWindows[1].action === "off" &&
    qed.whatIf.draft().quietWindows[1].start === "14:00",
    JSON.stringify(qed.whatIf.draft().quietWindows));
  check("a Silent row shows the fraction slider, pre-filled from the plan sensor",
    qed.whatIf.draft().silentFraction === 0.8 &&
    /class="wi-quiet-frac"/.test(qDump) &&
    /value="0\.8"/.test(qDump));
  check("the fraction-unset note is absent when the fraction is not 1.0",
    !/unset/.test(qDump.toLowerCase()) || !/1\.0/.test(qed.shadowRoot.querySelector(".wi-quiet-frac-note") &&
      qed.shadowRoot.querySelector(".wi-quiet-frac-note").textContent || ""));

  qed.whatIf.onAddQuietWindow({ stopPropagation(){} });
  check("a silent window can be added",
    qed.whatIf.draft().quietWindows.length === 3 &&
    qed.whatIf.draft().quietWindows[2].action === "silent");
  qed.whatIf.onRemoveQuietWindow({
    stopPropagation(){},
    currentTarget: { getAttribute: (k) => (k === "data-index" ? "2" : null) },
  });
  check("a silent window can be removed",
    qed.whatIf.draft().quietWindows.length === 2);

  called = null;
  await qed.whatIf.run();
  check("simulating sends both quiet specs and the fraction",
    called && called.data.quiet_silent_windows === "22:00-06:00" &&
    called.data.quiet_off_windows === "14:00-15:00" &&
    called.data.silent_mode_power_fraction === 0.8,
    called && JSON.stringify(called.data));

  const offOnly = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.quiet_off_windows_spec = "14:00-15:00";
    return st;
  })();
  const offCard = build(offOnly, { what_if: true });
  offCard._hass = mkHass(offCard._hass.states);
  offCard._onCardClick({});
  check("the fraction slider is absent when no row is Silent",
    !/class="wi-quiet-frac"/.test(collect(offCard.shadowRoot).join("\n")) &&
    offCard.whatIf.draft().quietWindows.every((w) => w.action === "off"));

  const fracOne = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.quiet_silent_windows_spec = "22:00-06:00";
    st[DEFAULT_SPACE].attributes.silent_mode_power_fraction = 1.0;
    return st;
  })();
  const oneCard = build(fracOne, { what_if: true });
  oneCard._onCardClick({});
  check("a Silent row at fraction 1.0 says the fraction is unset",
    /wi-quiet-frac-note/.test(collect(oneCard.shadowRoot).join("\n")));

  const notEnf = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.quiet_silent_windows_spec = "22:00-06:00";
    st[DEFAULT_SPACE].attributes.quiet_off_windows_spec = "14:00-15:00";
    st[DEFAULT_SPACE].attributes.quiet_silent_not_enforced = true;
    return st;
  })();
  const neCard = build(notEnf, { what_if: true });
  neCard._onCardClick({});
  const neDump = collect(neCard.shadowRoot).join("\n");
  check("a not-enforced silent row says so on the row",
    /not enforced/i.test(neDump));
  const silentRow = (neDump.match(/class="wi-quiet-window"[^>]*>[\s\S]*?<\/div>/g) || [])
    .find((row) => /value="silent" selected/.test(row));
  const offRow = (neDump.match(/class="wi-quiet-window"[^>]*>[\s\S]*?<\/div>/g) || [])
    .find((row) => /value="off" selected/.test(row));
  check("the not-enforced marker is on the Silent row, not the Off row",
    silentRow && /not enforced/i.test(silentRow) && offRow && !/not enforced/i.test(offRow),
    `silent ${!!silentRow && /not enforced/i.test(silentRow)} off ${!!offRow && /not enforced/i.test(offRow)}`);

  const clash = build(slotStates, { what_if: true });
  clash._hass = mkHass(clash._hass.states);
  clash._onCardClick({});
  clash.whatIf.draft().dhwWindows = [{ days: "daily", start: "06:00", end: "08:30" }];
  clash.whatIf.draft().quietWindows = [{ days: "daily", start: "05:00", end: "07:00", action: "off" }];
  called = null;
  await clash.whatIf.run();
  check("an off/hot-water overlap is refused on the card before any call",
    called === null &&
    /overlap/i.test(clash.shadowRoot.querySelector(".wi-result").textContent),
    clash.shadowRoot.querySelector(".wi-result") &&
      clash.shadowRoot.querySelector(".wi-result").textContent);

  clash.whatIf.draft().quietWindows = [
    { days: "daily", start: "22:00", end: "06:00", action: "silent" },
    { days: "daily", start: "05:00", end: "07:00", action: "off" },
  ];
  called = null;
  await clash.whatIf.run();
  check("a silent/off overlap is refused on the card before any call",
    called === null &&
    /overlap/i.test(clash.shadowRoot.querySelector(".wi-result").textContent));

  clash.whatIf.draft().quietWindows = [
    { days: "daily", start: "06:00", end: "08:00", action: "silent" },
  ];
  called = null;
  await clash.whatIf.run();
  check("a silent window overlapping a hot-water window is sent, not refused",
    called && called.service === "simulate_plan" &&
    called.data.quiet_silent_windows === "06:00-08:00");

  const quietServiceFields = fn("quietServiceFields");
  const bothRows = quietServiceFields({
    quietWindows: [
      { days: "daily", start: "22:00", end: "06:00", action: "silent" },
      { days: "daily", start: "14:00", end: "15:00", action: "off" },
    ],
    silentFraction: 0.8,
  });
  check("quietServiceFields sends both specs and the fraction",
    bothRows.quiet_silent_windows === "22:00-06:00" &&
    bothRows.quiet_off_windows === "14:00-15:00" &&
    bothRows.silent_mode_power_fraction === 0.8,
    JSON.stringify(bothRows));
  const lastSilentGone = quietServiceFields({
    quietWindows: [
      { days: "daily", start: "14:00", end: "15:00", action: "off" },
    ],
    silentFraction: 0.8,
  });
  check("clearing the last silent window sends an empty silent spec",
    lastSilentGone.quiet_silent_windows === "" &&
    "quiet_silent_windows" in lastSilentGone &&
    lastSilentGone.quiet_off_windows === "14:00-15:00" &&
    lastSilentGone.silent_mode_power_fraction === 0.8,
    JSON.stringify(lastSilentGone));
  const allGone = quietServiceFields({
    quietWindows: [],
    silentFraction: 0.8,
  });
  check("clearing every quiet window sends both empty specs",
    allGone.quiet_silent_windows === "" &&
    allGone.quiet_off_windows === "" &&
    "quiet_silent_windows" in allGone &&
    "quiet_off_windows" in allGone &&
    allGone.silent_mode_power_fraction === 0.8,
    JSON.stringify(allGone));

  const emptyQ = build(slotStates, { what_if: true });
  emptyQ._hass = mkHass(emptyQ._hass.states);
  emptyQ._onCardClick({});
  emptyQ.whatIf.draft().quietWindows = [];
  called = null;
  await emptyQ.whatIf.onApplySlots({ stopPropagation(){} });
  check("an empty quiet schedule is sent explicitly, matching a Python empty-spec write",
    called && called.data.quiet_silent_windows === "" &&
    called.data.quiet_off_windows === "" &&
    "quiet_silent_windows" in called.data &&
    "quiet_off_windows" in called.data,
    called && JSON.stringify(called.data));
  called = null;
  await emptyQ.whatIf.onSaveSchedule({ stopPropagation(){} });
  await emptyQ.whatIf.onSaveSchedule({ stopPropagation(){} });
  check("Save sends empty quiet specs so a stored schedule is cleared",
    called && called.service === "apply_schedule" &&
    called.data.quiet_silent_windows === "" &&
    called.data.quiet_off_windows === "",
    called && JSON.stringify(called.data));

  const svQ = new Card();
  svQ.setConfig({ type: "custom:heatpump-optimizer-card", what_if: true });
  svQ.hass = { states: quietStates, language: "sv-SE" };
  svQ._onCardClick({});
  check("the silent-window labels are named in Swedish too",
    /Tysta fönster/.test(collect(svQ.shadowRoot).join("\n")) &&
    /<option value="silent" selected>Tyst<\/option>/.test(collect(svQ.shadowRoot).join("\n")));
  build(slotStates); // leave the module back in English

  const bandStates = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    const fc = st[DEFAULT_SPACE].attributes.forecast;
    const n = fc.length;
    const actions = Array(n).fill(0);
    // The harness freezes now six hours into the captured day, so the
    // default window is [now, now+hours]. Steps before that are clipped.
    let silentLeft = 8, offLeft = 4;
    for (let i = 0; i < n; i++) {
      const t = Date.parse(fc[i].t);
      if (!Number.isFinite(t) || t < FROZEN) continue;
      if (silentLeft > 0) { actions[i] = 1; silentLeft--; }
      else if (offLeft > 0) { actions[i] = 2; offLeft--; }
    }
    st[DEFAULT_SPACE].attributes.quiet_silent_windows_spec = "06:00-08:00";
    st[DEFAULT_SPACE].attributes.quiet_off_windows_spec = "08:00-09:00";
    st[DEFAULT_SPACE].attributes.quiet_actions = actions;
    return st;
  })();
  const bandCard = build(bandStates, { what_if: true });
  const bandDump = collect(bandCard.shadowRoot).join("\n");
  check("the chart draws silent and off steps as a band in the power panel",
    (bandDump.match(/class="quiet-band"/g) || []).length >= 2 &&
    /data-action="silent"/.test(bandDump) &&
    /data-action="off"/.test(bandDump));
  const bandEsc = panelEscapes(bandCard);
  check("the quiet band stays inside the heating-power panel",
    bandEsc.measured > 0 &&
    !bandEsc.out.some((s) => s.startsWith("quiet-band")),
    JSON.stringify(bandEsc));
  check("the quiet band's series sit in the power panel for the colour-vision pairs",
    vm.runInContext(
      "SERIES_DEFS.filter((d) => d.key === 'quiet_silent' || d.key === 'quiet_off')"
      + ".every((d) => d.panel === 'power' && d.style === 'band')",
      ctx));
}


// --- #142: a no-data render forgets the lane geometry ---------------------------
{
  const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  check("a rendered plan records the lane geometry", !!c._geom);
  c.hass = { states: {} };
  check("a render with no plan forgets it, as it forgets the hover geometry",
    c._geom === null && c._plot === null);
}

// --- #137: a card removed mid-gesture takes its listeners and timers with it ----
// The drag and the pan park their move/up handlers on `window` so they survive
// a mid-gesture rebuild; the edge auto-pan renders on an interval; a view
// change waits on a frame. None of them may outlive the card.
{
  const xOfGeom = (geom, t) =>
    geom.plotL + ((t - geom.windowStart) / (geom.windowEnd - geom.windowStart)) * geom.plotW;
  const listeners = () => (winListeners.pointermove || []).length;

  // A slot drag, held against the plot's right edge in a zoomed view: the
  // handlers are on window and the auto-pan interval is armed.
  const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  c._onCardClick({});
  c.view.zoom(0.25);
  const geom = c._geom;
  const runs = c.manual.draft().dhw;
  const [lo] = c.manual.bounds();
  const i = runs.findIndex((r) => r.end > lo && r.start >= lo);
  const before = listeners();
  const intervalsBefore = intervals.size;
  if (i >= 0) {
    const target = { dataset: { channel: "dhw", index: String(i) } };
    fire(svgOf(c), "pointerdown", { clientX: xOfGeom(geom, runs[i].start + 60000), clientY: 0,
      target, stopPropagation() {}, preventDefault() {} });
    fireWindow("pointermove", { clientX: 899 });
  }
  check("a drag parks its handlers on window and arms the edge auto-pan",
    i >= 0 && listeners() === before + 1 && intervals.size === intervalsBefore + 1 && c.lanes.drag !== null,
    `slot ${i}, listeners ${before} -> ${listeners()}, intervals ${intervalsBefore} -> ${intervals.size}`);
  c.disconnectedCallback();
  check("removing the card mid-drag takes them off again",
    listeners() === before && intervals.size === intervalsBefore &&
    c.lanes.drag === null && c.lanes.dragPan === null && c.lanes.gesture === null,
    `listeners ${listeners()}, intervals ${intervals.size}`);

  // A pan gesture likewise.
  const p = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  p._onCardClick({});
  const b2 = listeners();
  p.view.onPanDown({ currentTarget: svgOf(p), target: {}, clientX: 100, preventDefault() {} });
  check("a pan parks its handlers on window", listeners() === b2 + 1 && p.view.panGesture !== null);
  p.disconnectedCallback();
  check("removing the card mid-pan takes them off again",
    listeners() === b2 && p.view.panGesture === null);

  // A redraw waiting on a frame. The stub's requestAnimationFrame is
  // synchronous, so the timer fallback is what can be caught in flight.
  const q = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  q._onCardClick({});
  const savedRaf = ctx.requestAnimationFrame;
  ctx.requestAnimationFrame = undefined;
  let renders = 0;
  const realRender = q._render.bind(q);
  q._render = () => { renders++; realRender(); };
  q.view.zoom(0.5);
  check("a view change waits on a frame", q.view.pendingFrame !== 0 && renders === 0);
  q.disconnectedCallback();
  ctx.requestAnimationFrame = savedRaf;
  await new Promise((r) => setTimeout(r, 40));
  check("removing the card cancels the pending redraw",
    renders === 0 && q.view.pendingFrame === 0 && q.view.cancelFrame === null,
    `${renders} render(s) after removal`);
}


// --- #139: one reading of a plan sensor's forecast ------------------------------
// The chart read a forecast through `forecast` (unavailable means none; a
// JSON string is parsed) and the slot editor through `forecastOf` (the raw
// attribute, array or nothing). A sensor gone unavailable with its last
// forecast still attached was therefore "no plan" to the chart and "a plan"
// to the lanes, the bounds, the delta and the apply payload.
{
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_DHW].state = "unavailable";
  const gone = build(st, { what_if: true });
  gone._onCardClick({});
  check("an unavailable channel has no forecast for the editor either",
    gone.plan.forecastOf("dhw").length === 0 && gone.manual.draft().dhw.length === 0,
    `${gone.plan.forecastOf("dhw").length} steps, ${gone.manual.draft().dhw.length} runs`);
  check("while the other channel still does",
    gone.plan.forecastOf("space").length > 0 && gone.manual.draft().space.length > 0);
  // ...so Apply leaves the unavailable channel automatic rather than pinning
  // the stale arrangement: the payload omits it.
  const calls = [];
  gone._hass = { states: gone._hass.states, callService: async (d, s2, data) => { calls.push(data); return {}; } };
  gone.manual.apply();
  await new Promise((r) => setTimeout(r, 0));
  check("and Apply omits it instead of pinning stale slots",
    calls.length === 1 && !("dhw_slots" in calls[0]) && "space_slots" in calls[0],
    JSON.stringify(calls[0] || null));

  const st2 = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st2[DEFAULT_DHW].attributes.forecast = JSON.stringify(st2[DEFAULT_DHW].attributes.forecast);
  const stringy = build(st2, { what_if: true });
  stringy._onCardClick({});
  check("a forecast published as a JSON string reaches the editor as the chart already saw it",
    stringy.plan.forecastOf("dhw").length > 0 && stringy.manual.draft().dhw.length > 0);
}


// --- #140: the picker's slot is read, not remembered by the markup builder -----
{
  const TEMP = ["sensor", "number", "input_number"];
  const topoWith = (entity) => ({
    two_zone: false, dhw: true, valve_mode: "none", positions: {},
    edges: [["heat_pump", "buffer_tank"], ["buffer_tank", "upper_zone"]],
    slots: [
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
        place: "buffer_tank", entity, domains: TEMP },
      { key: "indoor_temp_entity", label: "Indoor temperature",
        place: "upper_zone", entity: "sensor.livingroom", domains: TEMP },
    ],
  });
  const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  states[DEFAULT_SPACE].attributes.setup_topology = topoWith("sensor.tank_a");
  states["sensor.tank_a"] = { state: "47.5", attributes: { unit_of_measurement: "°C" } };
  states["sensor.tank_b"] = { state: "48.0", attributes: { unit_of_measurement: "°C" } };
  states["sensor.livingroom"] = { state: "21.3", attributes: { unit_of_measurement: "°C" } };
  const c = build(states);
  c._onCardClick({});
  c.dialog.page = "setup";
  c._render();
  check("rendering the setup page keeps no memo of a slot",
    !("pickerSlot" in c.setup) && c.setup.openSlot() === null);
  const hit = c.shadowRoot.querySelectorAll(".setup-hit").find((h) => h.dataset.key === "buffer_tank_temp_entity");
  (hit._listeners.click || []).forEach((f) => f({ currentTarget: hit, preventDefault() {}, stopPropagation() {} }));
  check("the open picker's slot is the one the topology holds now",
    c.setup.pickerKey === "buffer_tank_temp_entity" && c.setup.openSlot().entity === "sensor.tank_a");
  // The integration republishes the topology while the picker is open (an
  // assignment elsewhere reloaded it): what Assign writes back for an
  // untouched picker is what the slot holds NOW, not what it held at open.
  const fresh = { ...states };
  fresh[DEFAULT_SPACE] = { ...states[DEFAULT_SPACE], last_updated: "later",
    attributes: { ...states[DEFAULT_SPACE].attributes, setup_topology: topoWith("sensor.tank_b") } };
  const calls = [];
  c.hass = { states: fresh, callService: async (d, s2, data) => { calls.push(data); return {}; } };
  check("the picker survives the republish", c.setup.pickerKey === "buffer_tank_temp_entity" &&
    !!c.shadowRoot.querySelector(".setup-picker"));
  const save = c.shadowRoot.querySelector(".sp-save");
  await Promise.all((save._listeners.click || []).map((f) => f({ stopPropagation() {} })));
  check("Assign on an untouched picker writes the slot's current entity, not a stale memo",
    calls.length === 1 && calls[0].entity_id === "sensor.tank_b", JSON.stringify(calls));
}


// --- #141: shared-band pattern ids are the card's own, and start over per render
// They used to come from a page-global counter shared by every card, so the
// ids in one card's markup depended on how often any other card had rendered.
{
  const shared = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    const sp = st[DEFAULT_SPACE].attributes.forecast;
    const heating = new Set(sp.filter((p) => Number(p.space_power) > 0.05).map((p) => p.t));
    st[DEFAULT_DHW].attributes.forecast = st[DEFAULT_DHW].attributes.forecast.map((p) =>
      heating.has(p.t) ? { ...p, dhw_power: 1.5 } : p);
    return st;
  })();
  const ids = (card) => (collect(card.shadowRoot).join("\n").match(/<pattern id="([^"]+)"/g) || [])
    .map((m) => m.slice(13, -1));
  const a = build(shared);
  a._onCardClick({});
  const first = ids(a);
  check("the two charts of one render get distinct ids",
    first.length === 2 && first[0] !== first[1], first.join(","));
  a._render();
  check("and a second render hands out the same ids again",
    JSON.stringify(ids(a)) === JSON.stringify(first), ids(a).join(","));
  const b = build(shared);
  b._onCardClick({});
  check("a second card on the page starts from the same ids, not after the first's",
    JSON.stringify(ids(b)) === JSON.stringify(first), ids(b).join(","));
  check("the page-global counter is gone", !("_sharedPatternSeq" in Card));
}


// --- #138: each chart copy keeps its own lane geometry --------------------------
// With the dialog open two charts render into one shadow root, and the
// geometry the lanes and the hit-tests used was whichever was drawn last --
// the expanded copy's. Its font is 15 against the compact chart's 10, and on
// a phone the compact chart's boosted font moves its margins too, so a drag
// on the inline chart was hit-tested against the dialog's plot.
{
  const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  c._onCardClick({});
  const svgs = chartSvgs(c.shadowRoot);
  check("two chart copies, two geometries",
    svgs.length === 2 && c.geomAt(0) !== c.geomAt(1) && c.geomAt(0).font === 10 && c.geomAt(1).font === 15,
    `fonts ${c.geomAt(0) && c.geomAt(0).font}, ${c.geomAt(1) && c.geomAt(1).font}`);
  check("and the one the event's chart gets is its own",
    geomOfChart(c, svgs[0]) === c.geomAt(0) && geomOfChart(c, svgs[1]) === c.geomAt(1) &&
    c.geomAt() === c.geomAt(1));
  // The labels live in their own layer above the series since #935, and the
  // redraw refreshes it from the same per-copy geometry as the lanes' group.
  const labelFont = (svg) => ((svg.querySelector(".lane-labels") || { innerHTML: "" }).innerHTML.match(/class="lane-label"[^>]*font-size="([\d.]+)"/) || [])[1];
  c.lanes.refreshLanes();
  check("a redraw draws the inline lanes at the inline font and the dialog's at the dialog's",
    labelFont(svgs[0]) === "8" && labelFont(svgs[1]) === "12",
    `inline ${labelFont(svgs[0])}, expanded ${labelFont(svgs[1])}`);

  // On a phone-width card the compact chart's boosted font widens its margins
  // (D4-01), so the same screen x is a different time on the two copies. The
  // inline chart's own geometry is what a pointer on it must be read with.
  const narrow = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { what_if: true });
  narrow._refitCharts = () => {};
  { const s0 = chartSvgs(narrow.shadowRoot)[0];
    if (s0) s0.getBoundingClientRect = () => ({ width: 287, height: 121, left: 0, top: 0 }); }
  narrow._onCardClick({});
  const [inl, exp] = chartSvgs(narrow.shadowRoot);
  const gi = geomOfChart(narrow, inl), ge = geomOfChart(narrow, exp);
  check("the compact copy's margins differ from the dialog's", gi.plotL !== ge.plotL, `${gi.plotL} vs ${ge.plotL}`);
  const t = gi.windowStart + 4 * HOUR;
  const x = gi.plotL + ((t - gi.windowStart) / (gi.windowEnd - gi.windowStart)) * gi.plotW;
  check("a point on the inline chart maps back to its own time",
    Math.abs(timeAtClientX(inl, x, geomOfChart(narrow, inl)) - t) < 60000 &&
    Math.abs(timeAtClientX(inl, x, ge) - t) > 60000,
    "the dialog's geometry would have read it as a different time");
}

// --- D4-08 (#263): chart series colours against the card background --------
// WCAG 1.4.11 asks 3:1 of graphical objects on #ffffff and #1c1c1c: each
// theme's own colour (`colorDark` on the dark card, R9-UI-4's palette).
{
  const hex = (h) => {
    const n = parseInt(h.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => {
    const la = lum(a), lb = lum(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  };
  const defs = vm.runInContext("SERIES_DEFS", ctx);
  const BG = { light: hex("#ffffff"), dark: hex("#1c1c1c") };
  let low = { light: 0, dark: 0 };
  for (const d of defs) {
    if (ratio(hex(d.color), BG.light) < 3) low.light++;
    if (ratio(hex(d.colorDark || d.color), BG.dark) < 3) low.dark++;
  }
  check("every series colour clears WCAG 1.4.11's 3:1 on a light card",
    low.light === 0, `${low.light} of ${defs.length} below 3:1 on #fff`);
  check("every series colour clears WCAG 1.4.11's 3:1 on a dark card",
    low.dark === 0, `${low.dark} of ${defs.length} below 3:1 on #1c1c1c`);
}

// --- C1 (#558): the chart's graphical objects, in BOTH default themes ------
//
// The shipped witness (tests/card_browser.mjs) measures four TEXT sites at
// 4.5:1 under HA_LIGHT only, so nothing here was ever measured: a stroke, a
// fill and a marker are not text, and a dark card is not a light one. These
// checks read the rendered chart markup, resolve each `var(--token,fallback)`
// against Home Assistant's own default light and dark themes, composite any
// alpha, and apply a threshold chosen per KIND of object.
//
// The kind split is a design choice and is stated rather than implied
// (`dev/governance/roles/fixer.md` step 11). WCAG 1.4.11 asks 3:1 of "parts of
// graphics required to understand the content", which is the series, the
// "now" reference and the boundary of the estimated-price region. It is not the
// plot frame and not the gridlines, whose job is to be legible without
// competing with the data. Gridlines therefore get a PERCEPTIBILITY floor,
// well under 3:1; demanding 3:1 of them would force a grid that drowns the
// series, which is the opposite of the fix.
//
// Token substitution, not layout: this is the Node lane, so the numbers are
// what the theme's own values imply. Measuring what Chromium actually
// composites is tests/card_browser.mjs's job (item C4).
{
  const THEMES = {
    // Home Assistant's default light and dark themes, the two a stock
    // install can be in. The card's own `var(...)` fallbacks are exercised
    // by tests/card_browser.mjs's second lane.
    light: {
      "--card-background-color": "#ffffff", "--primary-text-color": "#212121",
      "--secondary-text-color": "#727272", "--primary-color": "#03a9f4",
      "--divider-color": "rgba(0,0,0,.12)",
    },
    dark: {
      "--card-background-color": "#1c1c1c", "--primary-text-color": "#e1e1e1",
      "--secondary-text-color": "#9b9b9b", "--primary-color": "#03a9f4",
      "--divider-color": "rgba(225,225,225,.12)",
    },
  };
  // The card's own `--hpo-` tokens, as tokenDeclarations declares them for
  // each theme: the HA variable a token stands for where it has one, else
  // its literal. The chart's in-panel text and series are painted with them.
  for (const [name, t] of Object.entries(vm.runInContext("CARD_TOKENS", ctx))) {
    for (const k of ["light", "dark"]) {
      THEMES[k][name] = t.ha && THEMES[k][t.ha] !== undefined ? THEMES[k][t.ha] : t[k];
    }
  }
  const rgba = (s) => {
    s = String(s).trim();
    if (s.startsWith("#")) {
      let h = s.slice(1);
      if (h.length === 3) h = h.split("").map((c) => c + c).join("");
      const n = parseInt(h, 16);
      return [(n >> 16) & 255, (n >> 8) & 255, n & 255, 1];
    }
    const m = s.match(/^rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(?:,\s*([\d.]+)\s*)?\)$/);
    if (!m) return null;
    return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
  };
  // `var(--token, fallback)` as the theme resolves it. One level deep is
  // all the card writes.
  const resolve = (spec, theme) => {
    const m = String(spec).match(/^var\(\s*(--[\w-]+)\s*(?:,\s*(.+?)\s*)?\)$/);
    if (!m) return rgba(spec);
    return rgba(theme[m[1]] !== undefined ? theme[m[1]] : m[2]);
  };
  const overBg = (c, bg, extra = 1) => {
    const a = c[3] * extra;
    return [0, 1, 2].map((i) => c[i] * a + bg[i] * (1 - a)).concat(1);
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => {
    const la = lum(a), lb = lum(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  };
  // Contrast of one drawn object against the card it sits on, in one theme.
  const against = (spec, theme, opacity) => {
    const c = resolve(spec, theme);
    if (!c) return null;
    const bg = rgba(theme["--card-background-color"]);
    return ratio(overBg(c, bg, opacity === undefined ? 1 : +opacity), bg);
  };

  // The chart with a half-published horizon, so the estimated-price region
  // is drawn. Read from the rendered tree, not from the source: a check
  // pins the artifact it reads (`fixer.md` step 11).
  const est = (() => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.forecast =
      plan.space_plan.forecast.map((p, i) => ({ ...p, price_known: i < 40 }));
    return st;
  })();
  const estDump = collect(build(est, { what_if: true }).shadowRoot).join("\n");
  const attrs = (tag) => {
    const out = {};
    for (const m of tag.matchAll(/([\w-]+)="([^"]*)"/g)) out[m[1]] = m[2];
    return out;
  };
  const tagsOf = (name, src) =>
    (src.match(new RegExp(`<${name}\\b[^>]*>`, "g")) || []).map(attrs);
  const lines = tagsOf("line", estDump);
  const rects = tagsOf("rect", estDump);
  const texts = tagsOf("text", estDump);

  // ---- the "now" marker: a full-height dashed rule -----------------------
  // Located by its dash signature rather than by a class, so this check
  // measures the CONTRAST of whatever the tree draws there and cannot pass
  // merely because a class was renamed.
  const nowLine = lines.find((a) => a["stroke-dasharray"] === "4 3" && a.x1 === a.x2);
  check("the chart draws a 'now' marker at all", !!nowLine,
    `${lines.length} <line> elements, none dashed 4 3 and vertical`);
  if (nowLine) {
    for (const t of ["light", "dark"]) {
      const r = against(nowLine.stroke, THEMES[t], nowLine.opacity);
      check(`the 'now' marker clears WCAG 1.4.11's 3:1 on a ${t} card (#558 C1)`,
        r !== null && r >= 3, `${nowLine.stroke} measures ${r === null ? "unparseable" : r.toFixed(2)}:1`);
    }
  }
  // Its label is text, so 4.5:1 -- and in BOTH themes, which is what a
  // light-only witness could never have said.
  const nowLabel = texts.find((a) => /now/i.test(a.class || "")) ||
    texts.find((a) => a.fill && a.fill.startsWith("#") && a.fill !== "#888");
  if (nowLabel) {
    for (const t of ["light", "dark"]) {
      const r = against(nowLabel.fill, THEMES[t]);
      check(`the 'now' label clears 4.5:1 on a ${t} card (#558 C1)`,
        r !== null && r >= 4.5, `${nowLabel.fill} measures ${r === null ? "unparseable" : r.toFixed(2)}:1`);
    }
  }

  // ---- the estimated-price region ---------------------------------------
  // The wash alone cannot carry this: a tint dark enough to reach 3:1 would
  // bury the series underneath it. So the region is required to be
  // DELIMITED by an object that reaches 3:1, and the wash only has to be
  // perceptible. Absence of a delimiter is the defect, so "missing" is the
  // correct failure here rather than a low number.
  const wash = rects.find((a) => (a.class || "").includes("estimated"));
  check("the estimated-price region is drawn", !!wash, "no rect.estimated");
  if (wash) {
    for (const t of ["light", "dark"]) {
      const r = against(wash.fill, THEMES[t], wash["fill-opacity"]);
      check(`the estimated-price wash is perceptible on a ${t} card (#558 C1)`,
        r !== null && r >= 1.15,
        `${wash.fill} at fill-opacity ${wash["fill-opacity"]} measures ` +
        `${r === null ? "unparseable" : r.toFixed(3)}:1`);
    }
    // The edge must declare itself part of the region: any vertical rule
    // that merely shares the region's x would pass vacuously, and on a tree
    // with an hourly gridline at every hour one always does.
    const edge = lines.find(
      (a) => (a.class || "").includes("estimated") && a.x1 === a.x2);
    check("the estimated-price region has a delimiting edge (#558 C1)", !!edge,
      `nothing marks where the guesses start at x=${wash.x}; the region's only ` +
      `marker is a ${(against(wash.fill, THEMES.light, wash["fill-opacity"]) || 0).toFixed(3)}:1 wash`);
    if (edge) {
      for (const t of ["light", "dark"]) {
        const r = against(edge.stroke, THEMES[t], edge.opacity);
        check(`the estimated-price edge clears 3:1 on a ${t} card (#558 C1)`,
          r !== null && r >= 3, `${edge.stroke} measures ${r === null ? "unparseable" : r.toFixed(2)}:1`);
      }
    }
  }

  // ---- gridlines ---------------------------------------------------------
  // Vertical rules that are not the now marker. On a tree that emits an
  // unlabelled rule at every hour these are the invisible ones.
  const gridV = lines.filter(
    (a) => a.x1 === a.x2 && a !== nowLine && a["stroke-dasharray"] === undefined &&
      Math.abs(+a.y2 - +a.y1) > 100);
  const gridH = lines.filter((a) => a.y1 === a.y2 && Math.abs(+a.x2 - +a.x1) > 100);
  check("the chart draws horizontal gridlines to compare values against (#558 C1)",
    gridH.length > 0,
    `${gridV.length} vertical rules, ${gridH.length} horizontal — a reader ` +
    `comparing two values has nothing to sight along`);
  for (const [kind, set] of [["vertical", gridV], ["horizontal", gridH]]) {
    if (!set.length) continue;
    for (const t of ["light", "dark"]) {
      const worst = set.reduce((w, a) => {
        const r = against(a.stroke, THEMES[t], a.opacity);
        return r !== null && r < w.r ? { r, a } : w;
      }, { r: Infinity, a: null });
      check(`every ${kind} gridline is perceptible on a ${t} card (#558 C1)`,
        worst.r >= 1.3,
        worst.a && `${worst.a.stroke} at opacity ${worst.a.opacity} measures ${worst.r.toFixed(3)}:1`);
    }
  }
}

// --- R9-UI-4: the series paint reaches the card through its theme's token ---
// The checks below measure SERIES_DEFS' literals; what a card paints is the
// `--hpo-series-<key>` token tokenDeclarations writes for the theme the card
// is in. Each token must carry that theme's literal, and every series in the
// markup must be painted through its token.
{
  const defs = vm.runInContext("SERIES_DEFS", ctx);
  const wrong = [];
  for (const [dark, theme] of [[false, "light"], [true, "dark"]]) {
    const block = vm.runInContext(`tokenDeclarations(${dark})`, ctx);
    for (const d of defs) {
      const want = dark ? d.colorDark || d.color : d.color;
      if (!block.includes(`--hpo-series-${d.key}: ${want};`)) wrong.push(`${d.key} ${theme}`);
    }
  }
  check("every series token carries its own theme's colour",
    wrong.length === 0, wrong.join(", "));
  const painted = vm.runInContext(
    "SERIES_DEFS.every((d) => seriesPaint(d) === `var(--hpo-series-${d.key}, ${d.color})`)", ctx);
  check("every series is painted through its token", painted);
}

// --- C1 (#558) and D4 (#1791): series colours must survive colour-blindness --
// D4-08 above asks each colour to read against the CARD. This asks the
// colours to read against EACH OTHER, which is what tells one line from
// another. #558 asked it of a deuteranope (the commonest form, and the one
// that collapses the amber/gold axis the old palette leaned on). D4 by tvofi
// (2026-09-30, #1791) extends it to protanopia and tritanopia.
//
// Two design choices, stated (`dev/governance/roles/fixer.md` step 11):
// - The pairs are the series drawn in ONE PANEL (`panel` in SERIES_DEFS,
//   R9-UI-4's concept A). Two series in different panels never share a y
//   range or a stretch of plot, so their colours are not what tells them
//   apart. A tree without `panel` draws every series on one plot, and every
//   pair is compared.
// - Each theme's own colours: `colorDark` where a series has one. A dark
//   card never shows a light colour, so a light/dark pair is not compared.
//
// The simulations: deuteranopia and protanopia by Vienot 1999's reduced
// model (one LMS plane each). Tritanopia is by Machado 2009 at severity 1,
// because the reduced model has no tritan plane and the one-plane tritan
// shortcut collapses blue against green that the dichromat keeps apart.
{
  const hex = (h) => {
    const n = parseInt(h.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  const g = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  const ug = (v) => {
    v = v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055;
    return Math.min(255, Math.max(0, v * 255));
  };
  // Vienot 1999: into LMS, replace the missing cone's signal by its plane
  // through the other two, back to sRGB.
  const vienot = (lose) => (c) => {
    const [R, G, B] = [g(c[0]), g(c[1]), g(c[2])];
    let L = 17.8824 * R + 43.5161 * G + 4.11935 * B;
    let M = 3.45565 * R + 27.1554 * G + 3.86714 * B;
    const S = 0.0299566 * R + 0.184309 * G + 1.46709 * B;
    if (lose === "M") M = 0.494207 * L + 1.24827 * S;
    else L = 2.02344 * M - 2.52581 * S;
    return [
      ug(0.080944 * L - 0.130504 * M + 0.116721 * S),
      ug(-0.0102485 * L + 0.0540194 * M - 0.113615 * S),
      ug(-0.000365294 * L - 0.00412163 * M + 0.693513 * S),
    ];
  };
  const deuter = vienot("M");
  const protan = vienot("L");
  // Machado, Oliveira and Fernandes 2009, tritanomaly at severity 1.0,
  // applied to linear RGB.
  const TRITAN = [
    [1.255528, -0.076749, -0.178779],
    [-0.078411, 0.930809, 0.147602],
    [0.004733, 0.691367, 0.3039],
  ];
  const tritan = (c) => {
    const l = c.map(g);
    return TRITAN.map((r) => ug(r[0] * l[0] + r[1] * l[1] + r[2] * l[2]));
  };
  // CIE Lab, so the distance is perceptual rather than a contrast ratio --
  // a ratio only sees lightness, and two colours can differ in hue while
  // sharing it exactly, which is this defect.
  const lab = (c) => {
    const [r, gg, b] = [g(c[0]), g(c[1]), g(c[2])];
    let X = (0.4124 * r + 0.3576 * gg + 0.1805 * b) / 0.95047;
    let Y = 0.2126 * r + 0.7152 * gg + 0.0722 * b;
    let Z = (0.0193 * r + 0.1192 * gg + 0.9505 * b) / 1.08883;
    const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
    [X, Y, Z] = [f(X), f(Y), f(Z)];
    return [116 * Y - 16, 500 * (X - Y), 200 * (Y - Z)];
  };
  const dE = (a, b) => {
    const A = lab(a), B = lab(b);
    return Math.hypot(A[0] - B[0], A[1] - B[1], A[2] - B[2]);
  };
  const defs = vm.runInContext("SERIES_DEFS", ctx);
  const paint = (d, theme) => (theme === "dark" && d.colorDark ? d.colorDark : d.color);
  const panelOf = (d) => d.panel || "plot";
  // Every pair of series sharing a panel, once per theme.
  const pairs = [];
  for (const theme of ["light", "dark"])
    for (let i = 0; i < defs.length; i++)
      for (let j = i + 1; j < defs.length; j++)
        if (panelOf(defs[i]) === panelOf(defs[j]))
          pairs.push({ theme, a: defs[i], b: defs[j] });
  check("the colour-vision checks have series pairs to compare",
    pairs.length > 0, `${defs.length} series, no two in one panel`);
  // A CIE Lab dE of about 2.3 is the just-noticeable difference. 10 is a
  // deliberate margin over it: below that two traces are not "hard to tell
  // apart", they are the same colour.
  const JND_MARGIN = 10;
  for (const [name, sim, tag] of [
    ["deuteranope", deuter, "#558 C1"],
    ["protanope", protan, "D4, #1791"],
    ["tritanope", tritan, "D4, #1791"],
  ]) {
    let worst = { d: Infinity, pair: "" };
    for (const { theme, a, b } of pairs) {
      const d = dE(sim(hex(paint(a, theme))), sim(hex(paint(b, theme))));
      if (d < worst.d)
        worst = { d, pair: `${a.key}/${b.key} in ${panelOf(a)}, ${theme}` };
    }
    check(`no two series in one panel are the same colour to a ${name} (${tag})`,
      worst.d >= JND_MARGIN,
      `${worst.pair} differ by dE ${worst.d.toFixed(1)} simulated ${name} ` +
      `(just-noticeable is about 2.3)`);
  }

  // Colour cannot carry it alone where two series share a draw style, and
  // the reason is a CONVENTION rather than a measurement. The S-cone
  // blue-yellow axis survives deuteranopia, so colours far apart to a
  // deuteranope do exist. What made the dash necessary on #558's palette
  // was that price and solar were the only pair drawn by the SAME branch of
  // seriesPath -- same shape, same fill treatment -- and solar is warm by
  // convention. So two series of one style IN ONE PANEL must differ in
  // stroke pattern unless their colours are far apart on their own, which
  // 20 dE simulated deuteranope stands for. Solar keeps its dash in the
  // price panel either way: it is a relative curve, not a second price.
  const undistinguished = [];
  for (const { theme, a, b } of pairs) {
    if (a.style !== b.style) continue;
    const d = dE(deuter(hex(paint(a, theme))), deuter(hex(paint(b, theme))));
    if (d < 20 && !a.dash === !b.dash)
      undistinguished.push(`${a.key}/${b.key} (${a.style}, ${theme}, dE ${d.toFixed(1)}, neither dashed)`);
  }
  check("series sharing a draw style are separated by more than colour (#558 C1)",
    undistinguished.length === 0, undistinguished.join("; "));
}

// --- D4-12 (#266): what-if delta sentence grammar -------------------------
{
  vm.runInContext(`setLanguage("en")`, ctx);
  let badEn = 0;
  for (const [verdict, detailKey] of [
    ["stats.cheaper", "stats.delta_detail"],
    ["stats.dearer", "stats.delta_detail"],
    ["stats.the_same", "stats.delta_detail_same"],
  ]) {
    const s = vm.runInContext(
      `L(${JSON.stringify(detailKey)}, { verdict: L(${JSON.stringify(verdict)}), ` +
      `planned: "31.97", edited: "31.97", currency: "SEK" })`,
      ctx);
    if (/\bthe same than\b/.test(s)) badEn++;
  }
  check("no English delta sentence reads 'the same than'",
    badEn === 0, `${badEn} of 3 verdicts ungrammatical`);
  vm.runInContext(`setLanguage("sv")`, ctx);
  let badSv = 0;
  for (const verdict of ["stats.cheaper", "stats.dearer", "stats.the_same"]) {
    const s = vm.runInContext(
      `L("stats.delta_detail", { verdict: L(${JSON.stringify(verdict)}), ` +
      `planned: "31.97", edited: "31.97", currency: "SEK" })`,
      ctx);
    if (/oförändrad än/.test(s)) badSv++;
  }
  check("Swedish delta sentences stay grammatical for all three verdicts",
    badSv === 0, `${badSv} of 3 verdicts ungrammatical`);
}

// --- 3L-G9 (#463): wood alert, Wood lane, what-if --------------------------
{
  const slotT0 = plan.space_plan.forecast[0].t;
  const slotT1 = plan.space_plan.forecast[Math.min(4, plan.space_plan.forecast.length - 1)].t;
  const withFuel = (fuel) => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE].attributes.wood_fuel = fuel;
    return st;
  };
  const cheaper = build(withFuel({
    cheaper: true, show_whatif: true, ready: true, slots: [],
  }));
  const cheaperDump = collect(cheaper.shadowRoot).join("\n");
  check("wood alert when cheaper",
    /class="wood-alert"/.test(cheaperDump),
    cheaperDump.match(/ha-card[\s\S]{0,400}/)?.[0]);
  const quiet = build(withFuel({
    cheaper: false, show_whatif: true, ready: true, slots: [],
  }));
  check("no wood alert when not cheaper",
    !/class="wood-alert"/.test(collect(quiet.shadowRoot).join("\n")));
  const lane = build(withFuel({
    cheaper: false, show_whatif: true, ready: true,
    slots: [{ start: slotT0, end: slotT1, source: "detected" }],
  }));
  const laneDump = collect(lane.shadowRoot).join("\n");
  check("Wood lane renders one detected slot",
    /data-channel="wood"/.test(laneDump) && /slots\.lane_wood|Wood/.test(laneDump),
    laneDump.match(/lane-label[\s\S]{0,80}/g)?.join(" | "));
  check("laneSpecs length stays 2 with a Wood display lane",
    lane.manual.laneSpecs().length === 2,
    String(lane.manual.laneSpecs().length));
  const wi = build(withFuel({
    cheaper: false, show_whatif: true, ready: true, slots: [],
  }), { what_if: true });
  wi._onCardClick({});
  const wiDump = collect(wi.shadowRoot).join("\n");
  check("what-if wood editor when show_whatif",
    /wi-add-wood/.test(wiDump) && /whatif\.wood|Wood fire/.test(wiDump),
    wiDump.match(/wi-add-wood[\s\S]{0,80}/)?.[0]);
  const off = build(withFuel({
    cheaper: false, show_whatif: false, ready: false, slots: [],
  }), { what_if: true });
  off._onCardClick({});
  check("no what-if wood editor when furnace off",
    !/wi-add-wood/.test(collect(off.shadowRoot).join("\n")));
}

// --- 3L-G10 (#465): Plan-page Away toggle ---------------------------------
{
  function withAway(states, { sw = false, returnIso = null, resolved = false } = {}) {
    const st = { ...states };
    st["switch.heat_pump_optimizer_away"] = { state: sw ? "on" : "off", attributes: {} };
    st["datetime.heat_pump_optimizer_away_return"] = {
      state: returnIso || "unknown", attributes: {},
    };
    st["binary_sensor.heat_pump_optimizer_away_mode"] = {
      state: resolved ? "on" : "off",
      attributes: { source: resolved && !sw ? "person.alice" : "none" },
    };
    return st;
  }
  const awayOff = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)));
  awayOff._onCardClick({});
  const awayOffHtml = collect(awayOff.shadowRoot).join("\n");
  check("expanded plan shows the away toggle", /data-away-toggle/.test(awayOffHtml));
  check("collapsed card has no away toggle",
    !/data-away-toggle/.test(collect(build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true))).shadowRoot).join("\n")));
  check("return datetime is hidden while the switch is off",
    !/data-away-return/.test(awayOffHtml));
  const awayOn = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { sw: true }));
  awayOn._onCardClick({});
  check("return datetime is shown while the switch is on",
    /data-away-return/.test(collect(awayOn.shadowRoot).join("\n")));
  const awaySetup = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { sw: true }));
  awaySetup._onCardClick({});
  awaySetup.dialog.page = "setup";
  awaySetup._render();
  check("setup page has no away strip",
    !/data-away-toggle/.test(collect(awaySetup.shadowRoot).join("\n"))
    && !/data-away-return/.test(collect(awaySetup.shadowRoot).join("\n")));
  const awaySav = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { sw: true }));
  awaySav._onCardClick({});
  awaySav.dialog.page = "savings";
  awaySav._render();
  check("savings page has no away strip",
    !/data-away-toggle/.test(collect(awaySav.shadowRoot).join("\n"))
    && !/data-away-return/.test(collect(awaySav.shadowRoot).join("\n")));
  check("collapsed card still has no away toggle",
    !/data-away-toggle/.test(collect(build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { sw: true })).shadowRoot).join("\n")));
  const awayPerson = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { resolved: true }));
  awayPerson._onCardClick({});
  check("person-away while the switch is off shows a status line",
    /data-away-status/.test(collect(awayPerson.shadowRoot).join("\n")));

  // Ticking the box must expand the return-time field in this render, not
  // wait for a later plan-sensor hass update. The switch entity is still
  // "off" in hass -- that is the live bug: set_away is called and the
  // signature ignores the switch, so the picker never appears.
  const tick = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)));
  const tickCalls = [];
  tick._hass.callService = async (domain, service, data) => {
    tickCalls.push({ domain, service, data });
  };
  tick._onCardClick({});
  const tickBox = tick.shadowRoot.querySelector(".away-strip input");
  check("the plan page has a tick box to bind", tickBox != null);
  if (tickBox) {
    tickBox.checked = true;
    tickBox.dispatchEvent({ type: "change", stopPropagation() {} });
  }
  check("ticking Away shows the return-time field before hass flips the switch",
    /data-away-return/.test(collect(tick.shadowRoot).join("\n")));
  check("and the tick calls set_away with active true",
    tickCalls.length === 1
    && tickCalls[0].domain === "heatpump_optimizer"
    && tickCalls[0].service === "set_away"
    && tickCalls[0].data.active === true,
    JSON.stringify(tickCalls));

  // A hass update of the switch alone -- no plan sensor moved -- must also
  // redraw. Otherwise a phone that toggled the entity leaves this card stale.
  const late = build(withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)));
  late._onCardClick({});
  check("(setup) return field absent before the switch entity turns on",
    !/data-away-return/.test(collect(late.shadowRoot).join("\n")));
  late.hass = { states: withAway(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { sw: true }) };
  check("a hass update of the away switch reveals the return-time field",
    /data-away-return/.test(collect(late.shadowRoot).join("\n")));
}

// ---------------------------------------------------------------------------
// #558 C2 / C3 — legend chips, the hot-water envelope, the savings table
// ---------------------------------------------------------------------------
// Colours are composited the way a browser does it: paint alpha multiplied by
// element opacity, in non-linear sRGB 8-bit space. Compositing in linear light
// moves every number below and is not what is drawn.
const sRGB = (h) => {
  const n = parseInt(h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
const relLum = (c) => {
  const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
};
const contrast = (a, b) => {
  const la = relLum(a), lb = relLum(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
};
const over = (fg, bg, alpha) =>
  fg.map((v, i) => Math.round(alpha * v + (1 - alpha) * bg[i]));
// A constant the card has not defined yet reads as NaN rather than aborting
// the run: a failing test has to fail, not stop the file.
const cardNumber = (name) => {
  try { return Number(vm.runInContext(name, ctx)); } catch (e) { return NaN; }
};
// The two themes a stock install can be in. The surface everything here is
// drawn on is the `ha-card`, so `--card-background-color` is the background
// and `--primary-text-color` is the text that sits on it.
const STOCK_THEMES = {
  light: { card: sRGB("#ffffff"), text: sRGB("#212121") },
  dark: { card: sRGB("#1c1c1c"), text: sRGB("#e1e1e1") },
};

// --- C2: the legend chips are toggles, and say so --------------------------
{
  const chipsIn = (card) => {
    const dump = collect(card.shadowRoot).join("\n");
    const from = dump.indexOf('class="legend"');
    const legend = from === -1 ? "" : dump.slice(from);
    return [...legend.matchAll(/<button[^>]*class="chip[^"]*"[^>]*>/g)].map((m) => ({
      tag: m[0],
      key: (/data-key="([^"]+)"/.exec(m[0]) || [])[1],
      off: /class="chip off/.test(m[0]),
      pressed: (/aria-pressed="(true|false)"/.exec(m[0]) || [])[1],
      describedBy: (/aria-describedby="([^"]+)"/.exec(m[0]) || [])[1],
    }));
  };
  const chipEl = (card, key) =>
    [...card.shadowRoot.querySelectorAll(".chip")].find(
      (e) => e.getAttribute("data-key") === key
    );

  const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { title: "c2-legend" });
  c.legend.hidden = { solar: true };
  c._sig = null;
  c._render();
  // The chips are the expanded dialog's alone (R10-CARD-COLLAPSE).
  c.dialog.open();
  const chips = chipsIn(c);

  check("every legend chip publishes its toggle state as aria-pressed",
    chips.length > 1 && chips.every((x) => x.pressed !== undefined),
    `${chips.filter((x) => x.pressed === undefined).length} of ${chips.length} carry none`);
  // A constant would pass the check above on every chip. This is the control
  // that says the attribute is the state and not decoration: the fixture has
  // one series hidden and the rest shown, so both values must appear.
  check("aria-pressed is the state, not a constant",
    chips.some((x) => x.off) && chips.some((x) => !x.off) &&
      chips.every((x) => x.pressed === (x.off ? "false" : "true")),
    chips.map((x) => `${x.key}:${x.off ? "off" : "on"}=${x.pressed}`).join(" "));

  // A behaviour, not markup. The click goes through the listener the card
  // wired up itself, and the attribute is read back off the re-rendered
  // legend. A chip that renders the attribute once and never updates it
  // would pass a markup check and fail this one.
  const pressedOf = (key) => (chipsIn(c).find((x) => x.key === key) || {}).pressed;
  const wasPressed = pressedOf("price");
  const priceEl = chipEl(c, "price");
  priceEl.dispatchEvent({ type: "click", currentTarget: priceEl, stopPropagation() {} });
  const nowPressed = pressedOf("price");
  check("clicking a chip flips its aria-pressed",
    wasPressed === "true" && nowPressed === "false", `${wasPressed} -> ${nowPressed}`);
  const priceEl2 = chipEl(c, "price");
  priceEl2.dispatchEvent({ type: "click", currentTarget: priceEl2, stopPropagation() {} });
  check("and clicking it again flips it back", pressedOf("price") === "true");

  // The note. `title=` renders only on hover, so a keyboard user never sees
  // it and a touch user has no hover at all to give. It has to be text.
  const noteText = vm.runInContext(`L("series.dhw_band_note")`, ctx)
    .replace(/&nbsp;/g, " ");
  const notes = [...c.shadowRoot.querySelectorAll(".legend-note")];
  const noteFor = notes.find((n) => (n.textContent || "").includes(noteText.slice(0, 30)));
  check("the hot-water band's note is rendered as text, not only as a hover title",
    !!noteFor, `${notes.length} .legend-note element(s) rendered`);
  const dhwChip = chips.find((x) => x.key === "dhw_temp");
  check("and the chip it belongs to names it as its description",
    !!noteFor && !!dhwChip && dhwChip.describedBy === noteFor.getAttribute("id"),
    `chip aria-describedby=${dhwChip && dhwChip.describedBy}, ` +
    `note id=${noteFor && noteFor.getAttribute("id")}`);

  // The dialog used to render a SECOND legend beside the inline one, in the
  // same shadow root, so an id minted per series was minted twice. Duplicate
  // ids make aria-describedby ambiguous. The folded card now renders no
  // legend at all (R10-CARD-COLLAPSE), so the dialog's is the one copy: the
  // ids stay unique and each chip still points at its own note.
  {
    const two = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { title: "c2-legend-two" });
    two.legend.hidden = {};
    two._sig = null;
    two.dialog.open();
    const d = collect(two.shadowRoot).join("\n");
    const copies = d.split('class="legend"').slice(1);
    check("the expanded card renders exactly one legend, the dialog's",
      copies.length === 1 && d.indexOf('class="legend"') > d.indexOf("<dialog"),
      `${copies.length} legend container(s)`);
    const ids = [...d.matchAll(/<p class="legend-note" id="([^"]+)"/g)].map((m) => m[1]);
    check("every note id in the shadow root is unique",
      ids.length === 1 && new Set(ids).size === ids.length, ids.join(", "));
    check("and each chip describes the note in its own copy of the legend",
      copies.every((copy) => {
        const id = (/<p class="legend-note" id="([^"]+)"/.exec(copy) || [])[1];
        const by = (/aria-describedby="([^"]+)"/.exec(copy) || [])[1];
        return !!id && id === by;
      }),
      copies.map((copy) =>
        `${(/aria-describedby="([^"]+)"/.exec(copy) || [])[1]} -> ` +
        `${(/<p class="legend-note" id="([^"]+)"/.exec(copy) || [])[1]}`).join(" | "));
  }

  // Null control. Strip the band's two fields and the note has nothing to
  // explain: no note element, and no chip pointing at one that is not there.
  const noBand = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const dhwSt = noBand[DEFAULT_DHW];
  noBand[DEFAULT_DHW] = { ...dhwSt, attributes: { ...dhwSt.attributes,
    forecast: dhwSt.attributes.forecast.map((p) => {
      const q = { ...p }; delete q.dhw_temp_lo; delete q.dhw_temp_hi; return q;
    }) } };
  const plain = build(noBand, { title: "c2-legend-noband" });
  plain.legend.hidden = {};
  plain._sig = null;
  plain._render();
  plain.dialog.open();
  check("a card with no expected-error band renders no note",
    plain.shadowRoot.querySelectorAll(".legend-note").length === 0);
  check("and no chip claims a description that is not there",
    chipsIn(plain).every((x) => x.describedBy === undefined),
    chipsIn(plain).map((x) => `${x.key}=${x.describedBy}`).join(" "));
  check("the null control really did remove the band",
    !/stroke-dasharray="3 3"/.test(collect(plain.shadowRoot).join("\n")),
    "otherwise the two checks above are testing the same card as the two before");
}

// --- C2: the hot-water expected-error band is one region, not two lines ----
// Two dashed edges leave the reader to join them by eye, and a reader who does
// not read them as a pair reads them as two more predicted temperatures --
// exactly the misreading `band` exists in SERIES_DEFS to stop.
{
  const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { title: "c2-band" });
  c.legend.hidden = {};
  c._sig = null;
  c._render();
  const dump = collect(c.shadowRoot).join("\n");
  const paths = [...dump.matchAll(/<path class="series[^"]*" data-key="dhw_temp"[^>]*\/>/g)]
    .map((m) => m[0]);
  const env = paths.filter((p) => /class="series band"/.test(p));
  const edges = paths.filter((p) => /stroke-dasharray/.test(p));
  const curve = paths.filter((p) => !/stroke-dasharray/.test(p) && !/class="series band"/.test(p));

  check("the hot-water band is drawn as a filled envelope",
    env.length >= 1,
    `${paths.length} dhw_temp path(s): ${edges.length} dashed, ${env.length} filled`);
  check("the envelope is a closed region", env.every((p) => /Z"/.test(p)));
  check("its two edges still delimit it", edges.length === 2);
  check("and the tank's own curve is still drawn", curve.length === 1);
  check("the envelope is pointer-inert, like every other filled series body",
    env.every((p) => p.includes('pointer-events="none"')));

  // Geometry, not markup: the envelope has to span the two edges. Every
  // coordinate in a path's `d` comes in x,y pairs after its command letter,
  // for M, L and C alike.
  const ysOf = (p) => {
    const d = (/ d="([^"]+)"/.exec(p) || [])[1] || "";
    const n = d.replace(/[A-Za-z]/g, " ").trim().split(/\s+/).filter(Boolean).map(Number);
    return n.filter((_, i) => i % 2 === 1);
  };
  const envY = env.flatMap(ysOf);
  const edgeY = edges.flatMap(ysOf);
  check("the envelope spans exactly the two edges it fills between",
    envY.length > 0 && edgeY.length > 0 &&
      Math.abs(Math.min(...envY) - Math.min(...edgeY)) < 0.01 &&
      Math.abs(Math.max(...envY) - Math.max(...edgeY)) < 0.01,
    `envelope y ${Math.min(...envY).toFixed(2)}..${Math.max(...envY).toFixed(2)}, ` +
    `edges y ${Math.min(...edgeY).toFixed(2)}..${Math.max(...edgeY).toFixed(2)}`);

  // The fill's weight, both ways, from the card's own constant. Two bounds
  // rather than one: a fill nobody can see is not an envelope, and a fill
  // heavier than the line it surrounds hides what it explains. Both bounds
  // are measured quantities -- no threshold is chosen here except the 1.3:1
  // perceptibility floor this suite already applies to a graphic that is not
  // required to read the chart.
  const alpha = cardNumber("BAND_FILL_OPACITY");
  const tankDef = vm.runInContext("SERIES_DEFS", ctx).find((d) => d.key === "dhw_temp");
  // Each theme's own tank colour (R9-UI-4's palette, `colorDark`).
  const tankOf = (theme) => sRGB(theme === "dark" ? tankDef.colorDark || tankDef.color : tankDef.color);
  for (const [theme, th] of Object.entries(STOCK_THEMES)) {
    const dhwColor = tankOf(theme);
    const band = over(dhwColor, th.card, alpha);
    const seen = contrast(band, th.card);
    const line = contrast(dhwColor, th.card);
    check(`the envelope's fill is perceptible on a ${theme} card`,
      seen >= 1.3, `${seen.toFixed(3)}:1 at fill-opacity ${alpha}`);
    check(`the envelope stays quieter than the curve it surrounds on a ${theme} card`,
      seen < line, `fill ${seen.toFixed(3)}:1 vs curve ${line.toFixed(3)}:1`);
  }
  // The curve at 3:1 against its own band, too. The band is a tint of the
  // very colour it surrounds, so the two demands pull opposite ways: the
  // band must be seen, and must not wash the curve out. On #558's palette a
  // light card had no opacity that met both; on the palette of record
  // (R9-UI-4, DESIGN.md section 4 at 7bca8ab36b) both themes have a window. Swept over
  // every fill-opacity in 0.001 steps rather than argued from an interval,
  // and the shipped value must sit inside each theme's window.
  for (const [theme, th] of Object.entries(STOCK_THEMES)) {
    const dhwColor = tankOf(theme);
    let both = 0;
    for (let i = 0; i <= 1000; i++) {
      const band = over(dhwColor, th.card, i / 1000);
      if (contrast(band, th.card) >= 1.3 && contrast(dhwColor, band) >= 3) both++;
    }
    const shipped = over(dhwColor, th.card, alpha);
    check(`the shipped envelope leaves the curve at 3:1 against it on a ${theme} card`,
      contrast(dhwColor, shipped) >= 3,
      `${contrast(dhwColor, shipped).toFixed(3)}:1 at fill-opacity ${alpha}; ${both} of 1001 steps satisfy both`);
  }
}

// --- C3: the savings table reads as a numeric table ------------------------
{
  const savStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const months = [
    { month: "2025-11", baseline_sek: 1840.5, actual_sek: 1502.25, savings_sek: 338.25, savings_pct: 18 },
    { month: "2025-12", baseline_sek: 2410, actual_sek: 2265.5, savings_sek: 144.5, savings_pct: 6 },
    { month: "2026-01", baseline_sek: 980.75, actual_sek: 1002, savings_sek: -21.25, savings_pct: -2 },
    { month: "2026-02", baseline_sek: 800, actual_sek: 700, savings_sek: 100, savings_pct: 12, estimated: true },
  ];
  const withMonths = (rows) => {
    const st = { ...savStates };
    st["sensor.heat_pump_optimizer_monthly_savings"] = {
      state: String(rows.length), attributes: { savings_months: rows },
    };
    return st;
  };
  // Cells are read off the parsed DOM the card built, not by stripping tags
  // out of its serialisation. A `.replace(/<[^>]*>/g, "")` is the shape of an
  // HTML sanitiser and is flagged as one (CodeQL js/incomplete-multi-character
  // -sanitization), which is fair: it is the wrong tool even here, where all
  // that was wanted is the text a reader sees.
  const tableOf = (rows, title) => {
    const c = build(withMonths(rows), { title });
    c.dialog.open();
    c.dialog.page = "savings";
    c._sig = null;
    c._render();
    const dump = collect(c.shadowRoot).join("\n");
    const at = dump.indexOf('class="savings-table');
    const cellsOf = (tag) =>
      [...c.shadowRoot.querySelectorAll(tag)].map((el) => ({
        cls: el.getAttribute("class") || "",
        text: (el.textContent || "").replace(/\u00a0/g, " ").trim(),
        el,
      }));
    return {
      dump, table: at === -1 ? "" : dump.slice(at),
      cells: cellsOf("td"), heads: cellsOf("th"),
    };
  };

  // R10-HOTFIX-SAV-ESTIMATE: an old-basis month states no saving, and says why.
  {
    const held = tableOf([
      { month: "2026-09", baseline_sek: 1779.92, actual_sek: 344.81, savings_sek: null, savings_pct: null, old_basis: true },
    ], "old-basis-savings");
    const text = held.cells.map((c) => c.text);
    check("an old-basis month draws both columns, a dash for saving and percent, and the note",
      text[1] === "1779.92" && text[2] === "344.81" && text[3] === "—" && text[4] === "—"
        && text[0].includes("old basis"),
      JSON.stringify(text));
  }

  const { dump, table, cells, heads } = tableOf(months, "c3-savings");
  // "Numeric" by position, not by a regex over the rendered text: the month
  // column reads as digits too ("2025-11") and must NOT be right-aligned.
  const COLS = 5;
  const numeric = cells.filter((_, i) => i % COLS !== 0);
  const monthCells = cells.filter((_, i) => i % COLS === 0);

  check("the savings table renders one row per month",
    cells.length === months.length * COLS, `${cells.length} cells`);
  const css = dump.slice(0, dump.indexOf("</style>") + 8);
  check("every numeric cell is marked as a numeric column",
    numeric.length > 0 && numeric.every((x) => x.cls.split(/\s+/).includes("num")),
    `${numeric.filter((x) => !x.cls.split(/\s+/).includes("num")).length} of ${numeric.length} are not`);
  // The control on the check above: marking every cell would pass it and
  // wreck the one column that is a label, not a quantity.
  check("and the month column is not",
    monthCells.every((x) => !x.cls.split(/\s+/).includes("num")));
  check("the numeric headers are marked the same way",
    heads.length === COLS && heads.slice(1).every((x) => x.cls.split(/\s+/).includes("num")) &&
      !heads[0].cls.split(/\s+/).includes("num"),
    heads.map((x) => `${x.text}${x.cls.split(/\s+/).includes("num") ? "[num]" : ""}`).join(" | "));
  // The mark is only worth having if the stylesheet acts on it. Read the
  // rule, not the class: a class nothing styles is not an alignment.
  check("and the stylesheet right-aligns them, so the columns can be read down",
    /\.savings-table[^{]*\.num[^{]*\{[^}]*text-align:\s*right/.test(css),
    (/\.savings-table[^{]*\.num[^{]*\{[^}]*\}/.exec(css) || ["no .num rule at all"])[0]);

  // Tabular figures, scoped to this table's own rule. The card already
  // declares them for two what-if elements, so a check for the property
  // "anywhere in the CSS" would return confirming evidence for a table that
  // has none.
  const rule = /\.savings-table[^{]*\{([^}]*)\}/.exec(css);
  check("the savings table asks for tabular figures",
    !!rule && /font-variant-numeric:\s*tabular-nums/.test(rule[1]),
    rule ? rule[0].replace(/\s+/g, " ") : "no .savings-table rule at all");

  // Twelve repetitions of the currency inside the cells is noise the header
  // can carry once, and it is what stops right alignment from lining the
  // decimal points up.
  check("the currency is named in the column head, not in every cell",
    heads.filter((h) => /\(.+\)/.test(h.text)).length === 3 &&
      !cells.some((x, i) => i % COLS !== 0 && /[A-Za-z]{2,}/.test(x.text)),
    `heads: ${heads.map((h) => h.text).join(" | ")}; ` +
    `first money cell: "${cells[1].text}"`);
  const money = cells.filter((_, i) => i % COLS >= 1 && i % COLS <= 3).map((x) => x.text);
  check("so every money figure carries the same number of decimals",
    money.every((t) => /^-?\d+\.\d\d$/.test(t)), money.join(" | "));

  // In-cell magnitude. The number says how much; the bar says how much
  // compared with the other months, which is the question a savings table is
  // read to answer and which twelve free-standing numbers cannot answer.
  const bars = [...table.matchAll(/<span class="sv-mag([^"]*)"[^>]*style="width:([\d.]+)%"/g)]
    .map((m) => ({ neg: /\bneg\b/.test(m[1]), width: Number(m[2]) }));
  check("every month's savings carries an in-cell magnitude bar",
    bars.length === months.length, `${bars.length} bars for ${months.length} months`);
  const byMagnitude = months.map((m) => Math.abs(m.savings_sek));
  const biggest = Math.max(...byMagnitude);
  check("the bar is proportional to the figure it sits behind",
    bars.length === months.length &&
      bars.every((b, i) => Math.abs(b.width - (byMagnitude[i] / biggest) * 100) < 0.51),
    bars.map((b, i) => `${b.width}% vs ${((byMagnitude[i] / biggest) * 100).toFixed(1)}%`).join(", "));
  check("a month that cost money is marked by more than its minus sign",
    bars.filter((b) => b.neg).length === 1 &&
      bars[months.findIndex((m) => m.savings_sek < 0)].neg,
    bars.map((b) => (b.neg ? "neg" : "pos")).join(","));

  // Null controls for the bar. A run of equal figures must not manufacture a
  // ranking, and an all-zero table must not divide by zero and paint
  // full-width bars for nothing saved.
  const flat = tableOf(
    [0, 1, 2].map((i) => ({ month: `2026-0${i + 3}`, baseline_sek: 10, actual_sek: 5, savings_sek: 5, savings_pct: 50 })),
    "c3-savings-flat");
  const flatBars = [...flat.table.matchAll(/class="sv-mag[^"]*"[^>]*style="width:([\d.]+)%"/g)]
    .map((m) => Number(m[1]));
  check("equal savings draw equal bars", flatBars.length === 3 &&
    flatBars.every((w) => w === flatBars[0]), flatBars.join(","));
  const zero = tableOf(
    [0, 1].map((i) => ({ month: `2026-1${i}`, baseline_sek: 10, actual_sek: 10, savings_sek: 0, savings_pct: 0 })),
    "c3-savings-zero");
  const zeroBars = [...zero.table.matchAll(/class="sv-mag[^"]*"[^>]*style="width:([\d.]+)%"/g)]
    .map((m) => Number(m[1]));
  check("a month that saved nothing draws no bar",
    zeroBars.length === 2 && zeroBars.every((w) => w === 0), zeroBars.join(","));

  // The bar is painted behind the figure, so it is the figure's background.
  // The number must still be text at 4.5:1, and the bar itself must be
  // visible at the perceptibility floor -- both in both themes.
  const barAlpha = cardNumber("SV_MAG_ALPHA");
  for (const [theme, th] of Object.entries(STOCK_THEMES)) {
    // `currentColor` on the cell is --primary-text-color, so the bar is the
    // text colour laid over the card at that opacity.
    const bar = over(th.text, th.card, barAlpha);
    check(`the savings figure still clears 4.5:1 over its own bar on a ${theme} card`,
      contrast(th.text, bar) >= 4.5, `${contrast(th.text, bar).toFixed(3)}:1`);
    check(`and the bar itself is perceptible on a ${theme} card`,
      contrast(bar, th.card) >= 1.3, `${contrast(bar, th.card).toFixed(3)}:1 at opacity ${barAlpha}`);
  }

  // #2492, the owner's acceptance: the tab equals ledger.savings_months cell
  // for cell. The sensor's own published attributes, from a ledger settled
  // through the production path (tests/plan_view.py), are what the card is
  // handed; each cell is read back against the ledger's row.
  const sav = plan.savings || { attributes: { savings_months: [] }, ledger_rows: [] };
  const live = { ...savStates, "sensor.heat_pump_optimizer_monthly_savings": {
    state: String(sav.attributes.savings_months.length), attributes: sav.attributes } };
  const ledgerCard = build(live, { title: "c3-savings-ledger" });
  ledgerCard.dialog.open();
  ledgerCard.dialog.page = "savings";
  ledgerCard._sig = null;
  ledgerCard._render();
  const ledgerCells = [...ledgerCard.shadowRoot.querySelectorAll("td")]
    .map((el) => (el.textContent || "").replace(/\u00a0/g, " ").trim());
  const fmt = (n) => (Number.isFinite(n) ? n.toFixed(2) : "—");
  const expected = sav.ledger_rows.flatMap((r) => [r.month, fmt(r.baseline_sek), fmt(r.actual_sek),
    fmt(r.savings_sek), Number.isFinite(r.savings_pct) ? `${r.savings_pct.toFixed(0)}%` : "—"]);
  const got = ledgerCells.map((t, i) => (i % COLS === 0 ? t.split(" ")[0] : t));
  check("#2492: the Savings tab's every cell is ledger.savings_months's, from the sensor's payload",
    sav.ledger_rows.length >= 2 && got.length === expected.length && got.every((t, i) => t === expected[i]),
    `tab ${got.join(" | ")} ledger ${expected.join(" | ")}`);
  check("#2492: and each row's cells are one basis: baseline less actual is the saving shown",
    sav.ledger_rows.every((r) => fmt(r.baseline_sek - r.actual_sek) === fmt(r.savings_sek)),
    JSON.stringify(sav.ledger_rows));
}

// --- D4-03 (#1456): one screen, one quantity, one currency -----------------
//
// The headline savings item names the unit the plan SENSOR declares, and says
// so in its own comment -- "nothing here converts, so a card-config
// `currency:` must not relabel it". The savings table named every column from
// `plan.currency()`, whose chain puts `config.currency` ahead of that same
// declared unit, so one screen could print "300.25 SEK" above a table headed
// "Baseline (EUR)". Nothing converts anywhere: the table relabels the
// sensor's own figures. The checks read the RENDERED heads and the RENDERED
// headline, never the config that produced them.
{
  const savStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const months = [
    { month: "2026-01", baseline_sek: 1200.5, actual_sek: 900.25,
      savings_sek: 300.25, savings_pct: 25 },
  ];
  // Both savings surfaces of one install, as production publishes them. The
  // two sensors carry the same currency (the coordinator's), and this harness
  // gives them the same token too, so "the screen agrees with itself" is a
  // property of the resolution and not of the fixture.
  const surface = (unit, config) => {
    const st = { ...savStates };
    st["sensor.heat_pump_optimizer_monthly_savings"] = {
      state: "300.25",
      attributes: unit
        ? { unit_of_measurement: unit, savings_months: months }
        : { savings_months: months } };
    st["sensor.heat_pump_optimizer_predicted_savings"] = {
      state: "300.25",
      attributes: unit ? { unit_of_measurement: unit } : {} };
    st["sensor.heat_pump_optimizer_savings_percentage"] = {
      state: "25", attributes: {} };
    const c = build(st, { show_stats: true, ...config });
    c.dialog.open();
    c.dialog.page = "savings";
    c._sig = null;
    c._render();
    const root = c.shadowRoot;
    const headline = [...root.querySelectorAll(".hl-stat")]
      .map((e) => e.textContent.replace(/\s+/g, " ").trim())
      .find((t) => /saving/i.test(t)) || "";
    return {
      // The token each surface names: the trailing one of the headline
      // figure, the parenthesised one on a column head.
      headlineUnit: (headline.match(/\d[\d.,]*\s+([A-Za-z]{2,5})\b/) || [])[1] || "",
      units: [...root.querySelectorAll(".savings-table thead th")]
        .map((th) => th.textContent.trim())
        .map((t) => (t.match(/\(([^)]+)\)/) || [])[1] || ""),
      headline,
    };
  };

  const own = surface("SEK", { currency: "EUR" });
  check("a card currency does not relabel the savings table's figures",
    own.units.length === 5 && own.units[0] === "" &&
      own.units.slice(1, 4).length === 3 &&
      own.units.slice(1, 4).every((u) => u === "SEK"),
    `units ${JSON.stringify(own.units)}`);
  check("so one screen names one currency, as the headline already did",
    own.headlineUnit === "SEK" && own.units.slice(1, 4).every((u) => u === own.headlineUnit),
    `headline "${own.headline}" names ${own.headlineUnit}`);

  // The control: a savings sensor that declares no unit still falls back to
  // the resolved currency, so the fix cannot pass by having frozen the token
  // at whatever the sensor happened to say.
  const blind = surface(null, { currency: "EUR" });
  check("a savings sensor that declares no unit still takes the card's currency",
    blind.headlineUnit === "EUR" && blind.units.slice(1, 4).every((u) => u === "EUR"),
    `headline names ${blind.headlineUnit}; units ${JSON.stringify(blind.units)}`);
}

// --- The rig answers with the rows a real install sends ---------------------
// Bug 7 shipped because the recorder stub answered in a shape the card's
// author chose (v6.6.12 root cause, class P11). The keys every row carries are
// pinned to a real answer (HA_HISTORY_ROW_KEYS), so a card that reads a key
// only some rows carry fails here, not on an install.
{
  const ids = [HISTORY_IDS[0]];
  const t0 = FROZEN - 6 * 3600000;
  const entries = { [ids[0]]: [0, 1, 2].map((k) => ({
    t: t0 + k * 600000, state: String(20 + k), attributes: { k } })) };
  const q = (lean) => `history/period/${new Date(t0 - 1).toISOString()}?` +
    `filter_entity_id=${ids[0]}&end_time=${new Date(FROZEN).toISOString()}` +
    (lean ? "&minimal_response&no_attributes" : "&significant_changes_only=0");
  const keys = (row) => Object.keys(row).sort();
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const lean = (await historyApi(entries).callApi("GET", q(true)))[0];
  const full = (await historyApi(entries).callApi("GET", q(false)))[0];
  check("the history rig's rows carry the keys a real install's rows carry",
    lean.length === 3 && same(keys(lean[0]), HA_HISTORY_ROW_KEYS.leanFirst)
      && lean.slice(1).every((r) => same(keys(r), HA_HISTORY_ROW_KEYS.leanRest))
      && full.every((r) => same(keys(r), HA_HISTORY_ROW_KEYS.full)),
    JSON.stringify({ lean: lean.map(keys), full: full.map(keys) }));
}

// --- The history pan (owner request, part of #201) ---------------------------
// The plan chart pans BACK through Home Assistant's recorded history, up to
// 48 h. Left of "now" the measured temperatures, the spot price, the
// irradiance and the pump's own action record replace the plan's
// forward-looking series, fetched lazily from hass.callApi in 12 h windows.
// Every check here drives the production collaborator (card.histSource)
// against the recorder stub from the shared rig (historyApi/historyFixture),
// so a card that fetches the wrong ids, the wrong window, or a needlessly
// fat response fails rather than passes vacuously.
{
  const fieldPointsOf = fn("fieldPoints");
  const mkHistoryCard = (entries, opts) => {
    const api = historyApi(entries, opts);
    const states = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
    const c = build(states, {});
    c.hass = { states, callApi: api.callApi };
    return { c, api };
  };
  const windowOf = (card) => {
    const b = card._buildSeries();
    return { start: b.windowStart, end: b.windowEnd };
  };
  const seriesOf = (card, key) => card._series.find((s) => s.key === key);

  // Untouched, the card asks nothing of the recorder: history is loaded by
  // the pan, never by the render.
  const idle = mkHistoryCard(historyFixture(FROZEN));
  check("an untouched card never asks Home Assistant for history",
    idle.api.calls.length === 0, `${idle.api.calls.length} call(s)`);

  // Panning back before now loads the entered chunks; the measured samples
  // ride the plan's OWN series (one price, one outdoor, one house
  // temperature, one solar trace). Left of the seam they are the actuals,
  // right of it the forecast, and the "now" rule is the seam.
  //
  // "Left of now" is asked as left of the FORECAST'S OWN FIRST STEP, not
  // merely left of the frozen clock. The payload a solve publishes starts
  // at the solve, so its first steps predate now. A check keyed on
  // t < now alone is satisfied by those stale steps with no history loaded
  // at all; the mutation that deletes the fetch wiring proved it.
  const beforeForecast = Date.parse(plan.space_plan.forecast[0].t) - 1;
  const live = windowOf(idle.c);
  idle.c.view.panBy(-10 * HOUR);
  await flushHistory();
  const panned = windowOf(idle.c);
  check("panning back before now moves the window into the past",
    panned.start < FROZEN - 9 * HOUR, `${(panned.start - FROZEN) / HOUR} h`);
  const house = seriesOf(idle.c, "house_temp");
  const roomPts = fieldPointsOf(house, "room");
  check("the measured indoor temperature renders left of now",
    roomPts.some((p) => p.t <= beforeForecast && p.v >= 20 && p.v <= 22),
    `${roomPts.filter((p) => p.t <= beforeForecast).length} past point(s)`);
  check("the recorded past and the forecast never double-book a timestamp",
    roomPts.every((p, i) => i === 0 || roomPts[i - 1].t !== p.t));
  const outPts = fieldPointsOf(seriesOf(idle.c, "outdoor"), "outdoor");
  check("the measured outdoor temperature renders left of now",
    outPts.some((p) => p.t <= beforeForecast));
  const pricePts = fieldPointsOf(seriesOf(idle.c, "price"), "price");
  check("the measured spot price renders left of now",
    pricePts.some((p) => p.t <= beforeForecast));
  const solarPts = fieldPointsOf(seriesOf(idle.c, "solar"), "ghi");
  check("the measured irradiance renders left of now",
    solarPts.some((p) => p.t <= beforeForecast));

  // An unavailable sample is a hole (the trace breaks), never a zero. The
  // fixture plants it 24 h back, so it is asked about from the deep window.
  const segsOf = (s, field) => s.lines.filter((l) => l.field === field).length;

  // The action record draws the past's slot bars: the pump's commanded
  // power, from the heat_pump_action sensor's own history, on the plan's
  // own slot series (bug 7); the actioned series is its mode band.
  const actioned = seriesOf(idle.c, "actioned");
  check("the pump's own action record renders as past slot bars",
    !!actioned && actioned.hasData &&
      fieldPointsOf(seriesOf(idle.c, "space_slots"), "space_power")
        .some((p) => p.t <= beforeForecast && p.v > 0));
  const actionDump = expandedDump(idle.c);
  check("the actioned series has a legend chip",
    /data-key="actioned"/.test(actionDump));
  check("the legend offers exactly one chip per series",
    (actionDump.match(/class="chip/g) || []).length === 10);

  // Laziness: only the chunks the visible window entered are fetched, one
  // call pair each (the lean numeric set; the attribute-carrying action).
  check("history loads lazily, one call pair per 12 h chunk entered",
    idle.api.calls.length > 0 && idle.api.calls.length <= 4,
    idle.api.calls.join(" | "));
  const numericCall = idle.api.calls.find((p) => p.includes("no_attributes"));
  const actionCall = idle.api.calls.find((p) => p.includes("_heat_pump_action"));
  check("the numeric history call is lean (minimal_response, no attributes)",
    !!numericCall && numericCall.includes("minimal_response"));
  check("the action call carries the attributes its power lives in",
    !!actionCall && !actionCall.includes("no_attributes"));
  check("the entity ids are the optimizer's own actual sensors",
    !!numericCall &&
      numericCall.includes(HISTORY_IDS.indoor) &&
      numericCall.includes(HISTORY_IDS.outdoor) &&
      numericCall.includes(HISTORY_IDS.price) &&
      numericCall.includes(HISTORY_IDS.solar));

  // The clamp: 48 hours back, no further, however hard the pan.
  idle.c.view.panBy(-500 * HOUR);
  await flushHistory();
  const deep = windowOf(idle.c);
  check("panning back stops at 48 hours before now",
    deep.start >= FROZEN - 48 * HOUR - 1 && deep.start <= FROZEN - 47 * HOUR,
    `${(deep.start - FROZEN) / HOUR} h`);
  // The fixture plants its unavailable sample 24 h back, on the deep
  // window's right edge, so slide forward to center it before asking.
  idle.c.view.panBy(20 * HOUR);
  await flushHistory();
  const deepHouse = seriesOf(idle.c, "house_temp");
  check("an unavailable stretch breaks the measured trace rather than zeroing it",
    segsOf(deepHouse, "room") >= 2, `${segsOf(deepHouse, "room")} segment(s)`);

  // Panning forward past the plan is unchanged by history: the right-hand
  // clamp stays the plan's end.
  idle.c.view.panBy(500 * HOUR);
  await flushHistory();
  const fwd = windowOf(idle.c);
  check("panning forward still stops at the end of the plan",
    fwd.end <= live.end + 1, `${fwd.end} > ${live.end}`);

  // Reset is the snap back to the live edge.
  idle.c.view.reset();
  check("reset snaps the view back to the live window",
    windowOf(idle.c).start === live.start);

  // Null control: a hass without callApi (an old frontend, a stripped-down
  // host) keeps the forward-only pan, exactly as before the feature.
  const plain = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), {});
  plain.view.panBy(-10 * HOUR);
  check("a hass without callApi keeps the forward-only pan",
    windowOf(plain).start >= FROZEN - 1);

  // Null controls for the fetch itself: the recorder off (every entity
  // answers empty) and the API refusing both degrade to a notice over the
  // live view, snap the window back to now, and never throw.
  for (const [label, opts, entries] of [
    ["recorder off", {}, {}],
    ["api refused", { fail: true }, historyFixture(FROZEN)],
  ]) {
    const bad = mkHistoryCard(entries, opts);
    bad.c.view.panBy(-10 * HOUR);
    let threw = null;
    try { await flushHistory(); } catch (e) { threw = e; }
    const badDump = collect(bad.c.shadowRoot).join("\n");
    check(`history ${label} degrades to a notice, never an error`,
      !threw && /hist-note/.test(badDump) &&
        badDump.toLowerCase().includes("history"),
      threw ? String(threw) : "no notice rendered");
    check(`history ${label} snaps the view back to the live edge`,
      windowOf(bad.c).start >= FROZEN - 1);
  }

  // Renamed devices: the actual sensors are derived from the RESOLVED plan
  // sensor's own prefix, so a renamed install asks for its own sensors.
  const villaStates = withActuals(
    {
      ...mkStates("sensor.villa_space_heating_plan", "sensor.villa_dhw_heating_plan", true),
      [SOLAR_ID.replace("heat_pump_optimizer", "villa")]: {
        state: "110", attributes: { forecast: solarForecast, plan_kind: "solar" } },
    },
    { prefix: "villa" });
  delete villaStates[SOLAR_ID];
  const villaEntries = historyFixture(FROZEN);
  const remap = (ids) => {
    const out = {};
    for (const [k, id] of Object.entries(ids)) {
      out[id.replace("heat_pump_optimizer", "villa")] = villaEntries[id];
    }
    return out;
  };
  const villaApi = historyApi(remap(HISTORY_IDS));
  const villa = build(villaStates, {});
  villa.hass = { states: villaStates, callApi: villaApi.callApi };
  villa.view.panBy(-10 * HOUR);
  await flushHistory();
  check("a renamed install derives its own actual sensors from the plan prefix",
    villaApi.calls.length > 0 &&
      villaApi.calls.every((p) => !p.includes("heat_pump_optimizer_indoor")) &&
      villaApi.calls.some((p) => p.includes("sensor.villa_indoor_temperature_optimizer")),
    villaApi.calls.join(" | "));
}

// --- The history pan vs the REAL recorder (owner bug round on #1286) ---------
// Two owner-reported defects survived the synthetic fixture, both because
// the fixture was too kind: a fixed 30-minute grid for every entity, and
// an action entity that always carried power_kw. The recorder writes a
// state only when state OR attributes CHANGE, stamps carry microseconds
// and the local offset, and installs exist with no power attribute at
// all. Every check below drives realisticHistory/haStamp shapes.
{
  const fieldPointsOf = fn("fieldPoints");
  const mkCard = (entries, opts, states) => {
    const api = historyApi(entries, opts);
    const st = states || withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
    const c = build(st, {});
    c.hass = { states: st, callApi: api.callApi };
    return { c, api };
  };

  // ---- defect 1: the drawn trace ran BACKWARD through time ---------------
  // A uniform Catmull-Rom control point sits outside its segment whenever
  // a narrow gap neighbours a wide one -- exactly what a stable overnight
  // stretch followed by dense heating writes -- and the bezier then loops
  // back in x. Sampled straight out of the rendered path markup, not out
  // of the points, because the artifact lives BETWEEN the points.
  const samplePathX = (d) => {
    const xs = [];
    let cur = null;
    const num = "[-\\d.eE]+";
    const lineRe = new RegExp(`[ML] (${num})`, "g");
    const cubRe = new RegExp(`C (${num}) (${num}) (${num}) (${num}) (${num}) (${num})`, "g");
    let m;
    while ((m = lineRe.exec(d))) { cur = Number(m[1]); xs.push(cur); }
    while ((m = cubRe.exec(d))) {
      const [c1x, , c2x, , x2] = m.slice(1).map(Number);
      for (let s = 0; s <= 1; s += 0.02) {
        const u = 1 - s;
        xs.push(u * u * u * cur + 3 * u * u * s * c1x + 3 * u * s * s * c2x + s * s * s * x2);
      }
      cur = x2;
    }
    return xs;
  };
  // Monotonicity is PER DRAWN PATH: a holed trace is several paths, each
  // starting at its own M, and joining them would count every new segment
  // as a step "back" to its own first x.
  const backwardSteps = (ds) => ds.reduce((n, d) => {
    const xs = samplePathX(d);
    for (let i = 1; i < xs.length; i++) if (xs[i] < xs[i - 1] - 1e-9) n++;
    return n;
  }, 0);
  const pathsOf = (card, key) => {
    const dump = collect(card.shadowRoot).join("\n");
    // The dump is the raw innerHTML strings, so the attributes carry real
    // quotes; a holed trace is several paths with the same data-key, and
    // every one of them is the drawn path.
    const re = new RegExp(`data-key="${key}"[^>]*\\sd="([^"]+)`, "g");
    return [...dump.matchAll(re)].map((m) => m[1]);
  };
  {
    const { c } = mkCard(realisticHistory(FROZEN));
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const ds = pathsOf(c, "house_temp");
    // Since bug 7 the measured past draws as held steps (L only), so the
    // path asked about need not be a curve -- it must have segments.
    check("the realistic fixture produces a path worth asking about",
      ds.some((d) => /[LC] /.test(d)), `${ds.length} path(s)`);
    const back = backwardSteps(ds);
    check("the drawn temperature path never runs backward in time",
      back === 0, `${back} sampled x steps went back`);
  }

  // ---- defect 2: actioned slots from STATE history alone -----------------
  // The owner's correction: executed slots cannot be inferred from power;
  // the entity's state IS the commanded mode. An install with no power
  // attribute at all must still render slots, with power_kw only an
  // optional overlay when it exists.
  {
    const { c } = mkCard(realisticHistory(FROZEN, { power: false }));
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const runs = c.histSource.actionRuns ? c.histSource.actionRuns() : [];
    check("mode runs forward-fill between the state changes",
      runs.length > 3 &&
        runs.every((r, i) => i === 0 || runs[i - 1].end <= r.start + 1) &&
        runs.every((r) => r.end > r.start),
      runs.map((r) => `${r.mode}@${Math.round((r.start - FROZEN) / HOUR)}h`).join(" "));
    const dump = collect(c.shadowRoot).join("\n");
    check("actioned slots render from state history alone, no power attribute",
      /class="actioned-band"/.test(dump), "no band rects in the dump");
{
  const esc = panelEscapes(c);
  check("every series, band, wash and grid rule stays inside its own panel (actioned slots, R9-UI-4)",
    esc.panels === 3 && esc.measured > 0 && esc.out.length === 0,
    `${esc.measured} mark(s) measured in ${esc.panels} panel(s); ${esc.out.slice(0, 4).join("; ")}`);
}
    const act = c._series.find((s) => s.key === "actioned");
    check("the actioned chip reads as having data without power",
      act && act.hasData === true);
    // Null control for the past slot bars: with no power attribute there
    // is no height to draw, and none is invented -- not even a zero, which
    // on an otherwise empty power axis sits mid-plot.
    const kw = ["space_slots", "dhw_slots"].flatMap((k) =>
      fieldPointsOf(c._series.find((s) => s.key === k), k === "dhw_slots" ? "dhw_power" : "space_power"))
      .filter((p) => p.t < Date.parse(plan.space_plan.forecast[0].t));
    check("without a power attribute no past slot bar is drawn",
      kw.length === 0, `${kw.length} pts`);
  }
  {
    // The power arm: with power_kw present the past slot bars ride the band.
    const { c } = mkCard(realisticHistory(FROZEN, { power: true }));
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const pts = ["space_slots", "dhw_slots"].flatMap((k) =>
      fieldPointsOf(c._series.find((s) => s.key === k), k === "dhw_slots" ? "dhw_power" : "space_power"));
    check("power_kw, where the attribute exists, draws the past slot bars",
      pts.some((p) => p.t <= Date.parse(plan.space_plan.forecast[0].t) && p.v > 0),
      `${pts.length} pts`);
    const dump = collect(c.shadowRoot).join("\n");
    check("and the mode band draws beside it",
      /class="actioned-band"/.test(dump));
  }

  // The tooltip names the mode the pump was in at the hovered moment --
  // the state-first reading -- and only inside the recorded past.
  {
    const { c } = mkCard(realisticHistory(FROZEN, { power: false }));
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    c._onCardClick({});
    const runs = c.histSource.actionRuns ? c.histSource.actionRuns() : [];
    // The hover target must be asserted INSIDE the plot before it is
    // hovered. `_onPointerMove` bails left of plotL, and the payload's
    // forecast stamps carry no offset. So the frozen clock (and with it
    // the first runs' place in the window) shifts with the host's TZ
    // (round 1: green in CET, red on CI's UTC, the same tree). Selecting
    // a run whose midpoint is in-window, and saying so, keeps the check
    // about the tooltip rather than about the clock.
    const plot = c._plot;
    const midOf = (r) => (r.start + r.end) / 2;
    const hoverable = runs.filter((r) =>
      r.mode !== "off" && r.mode !== "idle" &&
      midOf(r) >= plot.windowStart && midOf(r) <= plot.windowEnd);
    check("an active run's midpoint sits inside the plot to hover",
      hoverable.length > 0,
      `${runs.length} run(s), window ${new Date(plot.windowStart).toISOString()}..${new Date(plot.windowEnd).toISOString()}`);
    const active = hoverable[0];
    if (!active) {
      check("the tooltip names the actioned mode under the crosshair",
        false, "no in-window active run to hover");
    } else {
      c._onPointerMove({ currentTarget: svgOf(c), clientX: plot.scaleX(midOf(active)) });
      const tt = collect(c.shadowRoot).join("\n");
      check("the tooltip names the actioned mode under the crosshair",
        /Actioned/.test(tt) && tt.includes(active.mode), active.mode);
      c._onPointerLeave({ currentTarget: null });
    }
  }

  // ---- chunk joins and boundary duplicates --------------------------------
  {
    // end_time served inclusive: the boundary state arrives in BOTH
    // neighbouring chunks. Points must stay unique in time.
    const { c, api } = mkCard(realisticHistory(FROZEN), { inclusiveEnd: true });
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const roomPts = fieldPointsOf(c._series.find((s) => s.key === "house_temp"), "room");
    const ts = roomPts.map((p) => p.t);
    check("an inclusive chunk boundary does not double-book a timestamp",
      new Set(ts).size === ts.length, `${ts.length - new Set(ts).size} dup(s)`);
    check("the boundary state was in fact served twice",
      api.calls.length >= 4, api.calls.join(" | ").slice(0, 120));
    const runs = c.histSource.actionRuns ? c.histSource.actionRuns() : [];
    const joined = runs.filter((r, i) => i > 0 && runs[i - 1].mode === r.mode).length;
    check("a run split across a chunk boundary merges into one",
      joined === 0, `${joined} adjacent equal-mode run(s)`);
    check("the joined trace still never runs backward",
      backwardSteps(pathsOf(c, "outdoor")) === 0);
  }

  // ---- entity resolution against foreign same-suffix sensors --------------
  {
    // A foreign sensor that merely shares the suffix must not be picked up
    // by the fallback scan: it would render someone else's history as the
    // pump's own record. The scan validates against the live state's
    // shape (device_class/options/unit), which our sensors publish.
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st["sensor.boiler_heat_pump_action"] = { state: "on", attributes: {} };
    const entries = realisticHistory(FROZEN, { power: false });
    const foreign = entries[HISTORY_IDS.action];
    delete entries[HISTORY_IDS.action];
    const api = historyApi({ ...entries, "sensor.boiler_heat_pump_action": foreign });
    const c = build(st, {});
    c.hass = { states: st, callApi: api.callApi };
    c.view.panBy(-10 * HOUR);
    await flushHistory();
    check("a foreign sensor sharing the suffix is not asked for history",
      api.calls.every((p) => !p.includes("sensor.boiler_")),
      api.calls.join(" | ").slice(0, 160));
    const dump = collect(c.shadowRoot).join("\n");
    check("and no foreign band is drawn as the pump's own record",
      !/class="actioned-band"/.test(dump));
  }

  // ---- the stale seam: the live edge's chunk must refresh -----------------
  {
    // The fixture is built through six hours past the frozen clock, so
    // rows EXIST right of the first fetch's live edge -- they are what a
    // stale chunk refuses to go back for. The first pan loads the chunk
    // containing FROZEN through FROZEN. The clock then moves on, and the
    // stretch between the old live edge and the chunk's end is a hole
    // that no NEW chunk index ever covers (indices only extend forward).
    // Only refetching the stale chunk fills it.
    //
    // The clock is this block's own, six hours into a chunk of the UTC-epoch
    // grid the chunks and the fixture's write rhythm both run on. FROZEN is
    // a naive plan time read in the host's zone, so it lands anywhere on that
    // grid: under America/New_York it sat an hour short of the chunk's end,
    // in a silent hour, and the stretch held nothing to refetch. Under UTC
    // the two clocks are the same instant.
    const CH = 12 * HOUR;
    const seamNow = Math.floor(FROZEN / CH) * CH + 6 * HOUR;
    ctx.Date = frozenDateClass(RealDate, seamNow);
    try {
      const { c } = mkCard(realisticHistory(seamNow + 6 * HOUR));
      c.view.panBy(-10 * HOUR);
      await flushHistory();
      const b = (Math.floor(seamNow / CH) + 1) * CH; // the chunk's own end
      const before = ((c.histSource.log || {}).room || [])
        .filter((p) => p.t > seamNow && p.t < b).length;
      c.histSource.ensure(seamNow - HOUR, seamNow + 13 * HOUR);
      await flushHistory();
      const after = ((c.histSource.log || {}).room || [])
        .filter((p) => p.t > seamNow && p.t < b).length;
      check("a stale live-edge chunk is fetched again, filling the seam hole",
        before === 0 && after > 0, `${before} -> ${after} points in the seam stretch`);
    } finally { ctx.Date = FrozenDate; }
  }

  // ---- carry-in (#1643, F6.2): pin what #1643's own mutation run left
  // surviving -- ghi's step mean, overlays()'s chunk ordering, the step
  // mean's denominator, and the exact askedThrough threshold. ------------
  {
    const stepValue = fn("stepValue");

    // Irradiance (like power) is a STEP MEAN: the value stepValue returns
    // is weighted by how long each reading held, not a plain average of
    // the readings seen. Two samples split 80/20 through the step must
    // read close to the longer one. A simple (v0+v1)/2, or a
    // held-at-the-middle read (which is what a non-mean field does),
    // would both get it wrong (50 and 0 respectively, against the true 20).
    const weighted = stepValue(
      [{ t: 0, v: 0 }, { t: 80, v: 100 }], 0, 100, true);
    check("a step mean is duration-weighted, not a plain average of samples",
      Math.abs(weighted - 20) < 1e-9, `got ${weighted}`);

    // The null-stretch denominator: a hole must not dilute the mean over
    // the step's full width. Known from 0-50 at 100, a hole (null) from
    // 50-100. The mean of the KNOWN stretch is 100, not 50 (100 * 50 /
    // 100), which is what dividing by the step width instead of the
    // known span would read as.
    const partial = stepValue(
      [{ t: 0, v: 100 }, { t: 50, v: null }], 0, 100, true);
    check("a hole shrinks the step mean's denominator, not its numerator",
      Math.abs(partial - 100) < 1e-9, `got ${partial}`);

    // overlays() iterating `covered`: it is a Set, and this repopulates it
    // out of numeric order -- exactly what panning further into the past
    // AFTER an earlier, shallower pan does (the later-fetched chunk is the
    // OLDER, lower-numbered one). Without `[...covered].sort(...)`, a Set
    // replays insertion order, and the overlay would emit the newer chunk
    // before the older one it was inserted after.
    const { c } = mkCard(realisticHistory(FROZEN));
    const CHUNK = 12 * HOUR;
    const older = Math.floor(FROZEN / CHUNK) - 5;
    const newer = older + 1;
    c.histSource.covered = new Set();
    c.histSource.covered.add(newer);
    c.histSource.covered.add(older);
    c.histSource.loadedAny = true;
    c.histSource.version = 1;
    c.histSource.fetchedThrough = (newer + 1) * CHUNK;
    c.histSource.log = {
      ghi: [
        { t: older * CHUNK, v: 10 },
        { t: newer * CHUNK, v: 20 },
      ],
    };
    const times = c.histSource.overlays().solar.map((p) => Date.parse(p.t));
    check("overlays() emits every covered chunk in time order, not insertion order",
      times.length > 1 && times.every((t, i) => i === 0 || times[i - 1] <= t),
      times.slice(0, 4).join(","));

    // askedThrough: the exact threshold `ensure` refetches the live-edge
    // chunk at. A gap just short of one plan step must NOT be read as
    // stale -- only a gap of a full step or more.
    const c2 = mkCard(realisticHistory(FROZEN)).c;
    c2.histSource.ensure(FROZEN - HOUR, FROZEN);
    await flushHistory();
    const step = 15 * 60000; // PLAN_STEP_MS
    const askedBefore = c2.histSource.askedThrough;
    const chunkIdx = Math.floor((askedBefore - 1) / CHUNK);
    c2.histSource.ensure(FROZEN - HOUR, askedBefore + step - 1);
    check("a live-edge gap under one plan step is not read as stale",
      c2.histSource.chunks.get(chunkIdx) === "loaded",
      `chunk ${chunkIdx}: ${c2.histSource.chunks.get(chunkIdx)}`);
    c2.histSource.ensure(FROZEN - HOUR, askedBefore + step);
    check("a live-edge gap of a full plan step is read as stale and refetched",
      c2.histSource.chunks.get(chunkIdx) !== "loaded",
      `chunk ${chunkIdx}: ${c2.histSource.chunks.get(chunkIdx)}`);
  }

  // ---- bug 7: the history view against HA's own /history/period answer ----
  // The owner: "not correct historical data", temperature trends that
  // "swing erratically", "heating slots still not shown". Every check below
  // reads what the card DREW against the fixture rows it was served, under
  // the rig's HA-faithful stub (empty lists dropped, significant changes
  // only unless the query opts out).
  const pastOf = (card, key, field) =>
    fieldPointsOf(card._series.find((s) => s.key === key), field);
  // What the recorder says the sensor held at t: the last row at or before
  // it. The past is drawn on the plan's step grid, so a drawn point is
  // asked about the value HELD at its step, not about a row at its stamp.
  const heldAt = (rows, t) => {
    let v;
    for (const r of rows) { if (r.t <= t) v = Number(r.state); else break; }
    return v;
  };
  {
    // RC1: HA leaves an entity with no rows in the window out of its list,
    // so a positional reading hands every later entity's rows to the one
    // before it -- the indoor trace drew the outdoor sensor.
    const e = realisticHistory(FROZEN);
    e[HISTORY_IDS.indoor] = [];
    const { c } = mkCard(e);
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const room = pastOf(c, "house_temp", "room");
    check("an indoor sensor with no recorded rows draws no measured indoor trace",
      room.length === 0, `${room.length} point(s), first ${room.slice(0, 3).map((p) => p.v)}`);
    for (const [key, field, id] of [
      ["outdoor", "outdoor", HISTORY_IDS.outdoor],
      ["price", "price", HISTORY_IDS.price],
    ]) {
      const pts = pastOf(c, key, field)
        .filter((p) => p.t < Date.parse(plan.space_plan.forecast[0].t));
      // Held at the step's middle: a row a minute into the step is that
      // step's value.
      const wrong = pts.filter((p) => heldAt(e[id], p.t + 7.5 * 60000) !== p.v);
      check(`the ${key} trace carries its own sensor's rows when another entity is dropped`,
        pts.length > 0 && wrong.length === 0, `${wrong.length}/${pts.length} point(s) not the sensor's own`);
    }
  }
  // RC2 and RC3 (the action record draws the past slots, every recorded
  // power_kw row counted, the attribute-only ones included) and RC4b's held
  // steps were pinned here per recorder row. The past is on the plan's step
  // grid since tvofi's 2026-09-26 request, so the block "The recorded past
  // looks like the plan" below pins them per step instead. Each step's
  // power is the time-weighted mean over EVERY row, which a query dropping
  // the attribute-only rows fails. And the temperatures draw the plan's
  // curve.
  {
    // RC4b: a temperature axis fitted to the data alone spreads a 0.1 K
    // flicker over the whole plot height. The axis keeps a 2 K minimum
    // span around the data.
    const e = realisticHistory(FROZEN);
    e[HISTORY_IDS.indoor] = e[HISTORY_IDS.indoor].map((r, i) => ({ ...r, state: i % 2 ? "21.1" : "21.0" }));
    const { c } = mkCard(e);
    c.legend.hidden = { outdoor: true, dhw_temp: true };
    c.view.panBy(-40 * HOUR);
    await flushHistory();
    const ax = c._plot.axes.temp;
    const room = pastOf(c, "house_temp", "room");
    check("a flat measured temperature keeps a temperature axis of at least 2 K",
      !!ax && room.length > 0 && ax.max - ax.min >= 2 - 1e-9 &&
        room.every((p) => p.v > ax.min && p.v < ax.max),
      ax ? `${ax.min}..${ax.max}` : "no temp axis");
  }
  {
    // K4 (fix-review on #1622, then re-review on #1624 at d2c658b2). The
    // first pin here ("some C segment right of now") still passed when
    // only `pts.slice(0, held + 1)` was stepped as `steppedLine(pts)` (the
    // WHOLE line), because `smoothLine(pts.slice(held))` is still appended
    // after it and still emits C commands. What that mutant actually
    // breaks is where the appended curve starts: back at pts[held].x,
    // behind the x `steppedLine(pts)` already walked forward to -- the x
    // coordinates of the drawn path run backward. Pin THAT instead: no
    // drawn house_temp path's sampled x may go backward, under the same
    // -10 h pan that keeps the live edge and the forecast past it on
    // screen.
    const { c } = mkCard(realisticHistory(FROZEN));
    c.view.panBy(-10 * HOUR);
    await flushHistory();
    const xsOf = (d) => [...d.matchAll(
      /[ML] ([-\d.]+) [-\d.]+|C [-\d.]+ [-\d.]+ [-\d.]+ [-\d.]+ ([-\d.]+) [-\d.]+/g
    )].map((m) => Number(m[1] ?? m[2]));
    const backtracking = pathsOf(c, "house_temp").filter((d) =>
      xsOf(d).some((x, i, a) => i > 0 && x < a[i - 1] - 0.01));
    check("no drawn house_temp path's x coordinates run backward under the held/forecast seam",
      backtracking.length === 0, `${backtracking.length} path(s) with backtracking x`);
  }
  {
    // K7 (fix-review on #1622, absorb's own comment: "an unavailable row is
    // still the hole that ends a bar"). Splice an unavailable stretch of
    // three plan steps after a heating row and check the drawn slot bar
    // breaks there -- no single line's points straddle the hole. (On the
    // step grid a hole is a step unavailable throughout; a blip inside one
    // step is pinned by the block below.)
    const e0 = realisticHistory(FROZEN);
    const { c: probe } = mkCard(e0);
    probe.view.panBy(-40 * HOUR);
    await flushHistory();
    const w0 = probe._plot.windowStart, w1 = probe._plot.windowEnd;
    const actionRows = e0[HISTORY_IDS.action];
    let pair = null;
    for (let i = 0; i < actionRows.length - 1; i++) {
      const r1 = actionRows[i], r2 = actionRows[i + 1];
      if (
        r1.state === r2.state && r1.state !== "off" && r1.state !== "hot_water" &&
        r1.t >= w0 && r2.t <= w1
      ) {
        pair = [r1, r2];
        break;
      }
    }
    if (!pair) {
      check("an unavailable action row ends the space slot bar, no bar spans across it",
        false, "no adjacent same-mode heating pair found in the panned window");
    } else {
      const [r1, r2] = pair;
      const gapT = Math.round((r1.t + r2.t) / 2);
      const backT = gapT + 3 * 15 * 60000;
      const e = realisticHistory(FROZEN);
      const rows = e[HISTORY_IDS.action].filter((r) => r.t <= gapT || r.t >= backT);
      rows.push({ t: gapT, stamp: haStamp(gapT), state: "unavailable" },
        { ...r2, t: backT, stamp: haStamp(backT) });
      rows.sort((a, b) => a.t - b.t);
      e[HISTORY_IDS.action] = rows;
      const { c } = mkCard(e);
      c.view.panBy(-40 * HOUR);
      await flushHistory();
      const lines = (c._series.find((s) => s.key === "space_slots").lines || [])
        .filter((l) => l.field === "space_power");
      const mid = (gapT + backT) / 2;
      const spans = lines.some(
        (l) => l.points.some((p) => p.t < mid) && l.points.some((p) => p.t > mid)
      );
      check("an unavailable action row ends the space slot bar, no bar spans across it",
        lines.length > 0 && !spans,
        `${lines.length} line(s); spans=${spans}`);
    }
  }
}

// --- The recorded past looks like the plan (tvofi, 2026-09-26) --------------
// "The goal should be that the history should look as similar to the future
// plan as possible." Three causes made it look different, each pinned here
// against the rig's recorder stub:
//   - the price was never asked for on an install older than #1227, whose
//     price sensor kept its pre-rename registry id;
//   - a recorder state is written only on CHANGE, so a stable stretch left
//     hours between samples, and the sample holding the value into the
//     window's left edge was cut as out-of-window: traces started late;
//   - the tank temperature and the lower floor had no past at all.
// The fix puts every recorded field on the plan's own step grid. A value
// holds until the next recorded state (the recorder's semantics). Power is
// the step's time-weighted mean (the energy a plan bar means), and a step
// is a hole only when the entity was unavailable for the whole of it.
{
  const fieldPointsOf = fn("fieldPoints");
  const STEP = Date.parse(plan.space_plan.forecast[1].t) - Date.parse(plan.space_plan.forecast[0].t);
  const firstFc = Date.parse(plan.space_plan.forecast[0].t);
  // The default install has both probes, so its space plan models two
  // zones: the recorded past fills only the fields the plan carries
  // (pastOfPlan), and a lower floor beside a single-zone plan is not drawn.
  const twoZone = (st) => ({ ...st, [DEFAULT_SPACE]: { ...st[DEFAULT_SPACE], attributes: {
    ...st[DEFAULT_SPACE].attributes,
    forecast: plan.space_plan.forecast.map((p) => ({ ...p, upper: p.room + 0.2, lower: p.room - 0.4 })) } } });
  const mk = (entries, states) => {
    const api = historyApi(entries);
    const st = states || twoZone(withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true }));
    const c = build(st, {});
    c.hass = { states: st, callApi: api.callApi };
    return { c, api };
  };
  const past = (c, key, field) =>
    fieldPointsOf(c._series.find((s) => s.key === key), field).filter((p) => p.t < firstFc);
  // What the recorder says the value was at t: the last row at or before t.
  // A drawn point is asked about the step's middle (stepValue).
  const heldAt = (rows, t) => {
    let v;
    for (const r of rows) { if (r.t <= t) v = r.state; else break; }
    return v === undefined || v === "unavailable" ? undefined : Number(v);
  };
  const deep = async (entries, states, hours = -40) => {
    const m = mk(entries, states);
    m.c.view.panBy(hours * HOUR);
    await flushHistory();
    return m;
  };

  {
    // Root cause 1: the legacy price id. A pre-#1227 install.
    const LEGACY = "sensor.heat_pump_optimizer_current_electricity_price";
    const e = realisticHistory(FROZEN);
    const st = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
    st[LEGACY] = st[HISTORY_IDS.price];
    delete st[HISTORY_IDS.price];
    e[LEGACY] = e[HISTORY_IDS.price];
    delete e[HISTORY_IDS.price];
    const { c, api } = await deep(e, st);
    check("a pre-#1227 install's price sensor is asked for under its legacy id",
      api.calls.some((p) => p.includes(LEGACY)), api.calls.join(" | ").slice(0, 200));
    const pts = past(c, "price", "price");
    check("and its recorded price draws the past half of the price series",
      pts.length > 0 && pts.every((p) => p.v === heldAt(e[LEGACY], p.t + STEP / 2)),
      `${pts.length} past price point(s)`);
    // Null control: with no price sensor under either id, no price is drawn
    // in the past -- nothing is invented to fill the series.
    delete st[LEGACY];
    const none = await deep(e, st);
    check("with no price sensor under either id, no past price is drawn",
      past(none.c, "price", "price").length === 0);
  }

  const e = realisticHistory(FROZEN);
  const { c, api } = await deep(e);
  const w0 = c._plot.windowStart;
  const series = [
    ["house_temp", "room", HISTORY_IDS.indoor],
    ["house_temp", "lower", HISTORY_IDS.lower],
    ["outdoor", "outdoor", HISTORY_IDS.outdoor],
    ["price", "price", HISTORY_IDS.price],
    ["solar", "ghi", HISTORY_IDS.solar],
    ["dhw_temp", "dhw_temp", HISTORY_IDS.tank],
    ["space_slots", "space_power", null],
  ];
  {
    // Root cause 2: gaps. Every past series starts at the window's left
    // edge and never skips a plan step -- the fixture has no unavailable
    // row, so any skipped step is a gap the card made.
    const bad = [];
    for (const [key, field] of series) {
      const pts = past(c, key, field);
      const gaps = pts.slice(1).map((p, i) => p.t - pts[i].t);
      const lead = pts.length ? pts[0].t - w0 : Infinity;
      if (lead > STEP || gaps.some((g) => g > STEP)) {
        bad.push(`${field}: lead ${(lead / HOUR).toFixed(2)} h, widest ${
          (Math.max(0, ...gaps) / HOUR).toFixed(2)} h`);
      }
    }
    check("every recorded past series spans the window with no gap wider than a plan step",
      bad.length === 0, bad.join("; "));
    const off = series.flatMap(([key, field]) =>
      past(c, key, field).filter((p) => p.t % STEP !== 0).map(() => field));
    check("the recorded past sits on the plan's own step grid",
      off.length === 0, `${off.length} point(s) off the grid: ${[...new Set(off)].join(",")}`);
  }
  {
    // Root cause 3: no past for the tank or the lower floor; and the upper
    // zone IS the indoor thermometer (UpperFloorTempSensor), so its past
    // is the room's.
    check("the tank and lower-floor probes are asked for when the install has them",
      api.calls.some((p) => p.includes(HISTORY_IDS.tank)) &&
        api.calls.some((p) => p.includes(HISTORY_IDS.lower)));
    const wrong = [];
    for (const [key, field, id] of series) {
      if (!id || field === "ghi") continue; // irradiance is a step mean, like power
      const pts = past(c, key, field);
      const miss = pts.filter((p) => p.v !== heldAt(e[id], p.t + STEP / 2));
      if (!pts.length || miss.length) wrong.push(`${field}: ${miss.length}/${pts.length}`);
    }
    check("each past point is the value its own sensor held at that step",
      wrong.length === 0, wrong.join("; "));
    const probeless = await deep(e);
    const plain = await deep(e, withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)));
    check("without the probes neither is asked for, and no past tank trace is drawn",
      plain.api.calls.every((p) => !p.includes(HISTORY_IDS.tank) && !p.includes(HISTORY_IDS.lower)) &&
        past(plain.c, "dhw_temp", "dhw_temp").length === 0 &&
        past(probeless.c, "dhw_temp", "dhw_temp").length > 0);
  }
  {
    // The past is drawn in the forecast's own style: the temperatures as
    // the same smooth curve, not as held steps.
    const dump = collect(c.shadowRoot).join("\n");
    const ds = [...dump.matchAll(/data-key="house_temp"[^>]*\sd="([^"]+)/g)].map((m) => m[1]);
    check("the recorded temperatures are drawn with the forecast's smooth curve",
      ds.length > 0 && ds.every((d) => /C /.test(d)), `${ds.length} path(s)`);
  }
  // A step's power is the time-weighted mean of what the action rows held
  // across it: the energy a plan bar means, and every row counts (the
  // attribute-only rows included, bug 7's RC2).
  const meanOver = (rows, t, share) => {
    let area = 0, span = 0;
    for (let i = 0; i < rows.length; i++) {
      const a = Math.max(rows[i].t, t);
      const b = Math.min(i + 1 < rows.length ? rows[i + 1].t : Infinity, t + STEP);
      if (b <= a) continue;
      const v = share(rows[i]);
      if (v === null) continue;
      area += v * (b - a); span += b - a;
    }
    return span ? area / span : null;
  };
  const heating = (r) => !["off", "idle", "unknown", "unavailable"].includes(r.state);
  const kwOf = (r) => (r.attributes || {}).power_kw;
  {
    const rows = e[HISTORY_IDS.action];
    const miss = [];
    for (const [field, share] of [
      ["space_power", (r) => (heating(r) && r.state !== "hot_water" ? kwOf(r) : 0)],
      ["dhw_power", (r) => (r.state === "hot_water" ? kwOf(r) : 0)],
    ]) {
      const key = field === "dhw_power" ? "dhw_slots" : "space_slots";
      for (const p of past(c, key, field)) {
        const want = meanOver(rows, p.t, share);
        if (want === null || Math.abs(p.v - want) > 1e-9) miss.push(`${field}@${p.t}`);
      }
    }
    check("each past slot step is the time-weighted mean of the recorded power",
      past(c, "space_slots", "space_power").some((p) => p.v > 0) &&
        past(c, "dhw_slots", "dhw_power").some((p) => p.v > 0) && miss.length === 0,
      `${miss.length} step(s) off: ${miss.slice(0, 3).join(", ")}`);
  }
  {
    // A hole is a step the entity was unavailable for throughout; a blip
    // inside one step is not (every HA restart writes one).
    const eh = realisticHistory(FROZEN);
    const k = eh[HISTORY_IDS.outdoor].findIndex((r) => r.t > FROZEN - 30 * HOUR);
    const long = eh[HISTORY_IDS.outdoor][k].t + 1000;
    const back = long + 3 * STEP;
    const blipT = back + 60000;
    const rows = eh[HISTORY_IDS.outdoor].filter((r) => r.t < long || r.t > blipT + 60000);
    rows.push({ t: long, state: "unavailable" }, { t: back, state: "-1.0" },
      { t: blipT, state: "unavailable" }, { t: blipT + 60000, state: "-1.2" });
    rows.sort((a, b) => a.t - b.t);
    eh[HISTORY_IDS.outdoor] = rows;
    const h = await deep(eh);
    const lines = h.c._series.find((x) => x.key === "outdoor").lines.filter((l) => l.field === "outdoor");
    const spans = (t) => lines.some((l) => l.points.some((p) => p.t < t) && l.points.some((p) => p.t > t));
    check("an outage spanning whole steps breaks the past trace, a one-minute blip does not",
      !spans(long + 1.5 * STEP) && spans(blipT), `${lines.length} line(s)`);
  }
  {
    // tvofi's live screenshots (2026-09-26): the past drew kW 0-30 and
    // 10-25 degC with no price axis while the plan beside it drew kW 0-10,
    // 0-80 degC and a price axis. Panned into the past, the axes span the
    // live window's plan as well, so the past reads on the plan's scales.
    const live = mk(e);
    live.c._buildSeries();
    live.c._onCardClick({});
    const la = live.c._plot.axes;
    const pa = c._plot.axes;
    const short = ["temp", "power", "price"].filter((k) =>
      !la[k] || !pa[k] || pa[k].min > la[k].min || pa[k].max < la[k].max);
    check("panned into the past, the axes span the live plan's scales",
      short.length === 0,
      short.map((k) => `${k}: past ${JSON.stringify(pa[k])} live ${JSON.stringify(la[k])}`).join("; "));
    // Null control: an unpanned card carries no second scale source, so the
    // plan's own view is scaled exactly as before.
    check("and an unpanned card keeps the scales the plan alone gives it",
      live.c._buildSeries().scaleWith === undefined &&
        c._buildSeries().scaleWith !== undefined);
  }
  {
    // The lanes: the plan's slots are solid blocks in the Hot water and
    // Heating lanes; the past drew an empty grey wash. It now draws what
    // the pump ran there, from the recorded mode runs, and only left of
    // the editable window.
    const { c: lc } = await deep(realisticHistory(FROZEN, { power: false }), undefined, -20);
    lc._onCardClick({});
    const dump = collect(lc.shadowRoot).join("\n");
    const rects = [...dump.matchAll(/class="slot-past"[^>]*x="([-\d.]+)"[^>]*width="([-\d.]+)"[^>]*fill="([^"]+)"/g)]
      .map((m) => ({ x2: Number(m[1]) + Number(m[2]), color: m[3] }));
    const defs = vm.runInContext("SERIES_DEFS", ctx);
    const sp = vm.runInContext("seriesPaint", ctx);
    const dhwFill = sp(defs.find((d) => d.key === "dhw_slots"));
    const spaceFill = sp(defs.find((d) => d.key === "space_slots"));
    const nowX = lc._plot.scaleX(FROZEN);
    check("the lanes draw the recorded runs, hot water red and heating blue, left of now",
      rects.some((r) => r.color === dhwFill) && rects.some((r) => r.color === spaceFill) &&
        rects.every((r) => r.x2 <= nowX + 0.5),
      `${rects.length} past slot(s), rightmost ${Math.max(...rects.map((r) => r.x2)).toFixed(1)} vs now ${nowX.toFixed(1)}`);
    const plainDump = collect(build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), {}).shadowRoot).join("\n");
    check("and a card with no recorded history draws none",
      !/slot-past/.test(plainDump));
  }
  {
    // The live edge refreshes: a card left open keeps its past up to now,
    // rather than holding a stale value across the seam for up to 12 h.
    const er = realisticHistory(FROZEN + 6 * HOUR);
    const { c: rc, api: ra } = mk(er);
    rc.view.panBy(-10 * HOUR);
    await flushHistory();
    const before = ra.calls.length;
    rc.histSource.ensure(FROZEN - HOUR, FROZEN + 30 * 60000);
    await flushHistory();
    check("the live-edge chunk is fetched again once the clock has moved a plan step",
      ra.calls.length > before, `${before} -> ${ra.calls.length} call(s)`);
  }
  {
    // D12 pass 3, P3-G4: an install without hot water publishes no DHW plan,
    // while its action sensor carries power_kw on every row. Panned into the
    // past, the chart draws no DHW slot step and no past hover names "DHW
    // heating": the recorded past rides only a plan the install publishes.
    // The same history on the DHW install is the null control.
    const VIEW_W = fn("VIEW_W");
    const rect = { width: 900, height: 420, left: 0, top: 0 };
    const pastTips = (c) => {
      const tips = [];
      for (let t = FROZEN - 10 * HOUR + STEP; t < firstFc; t += STEP) {
        c._onPointerMove({ clientX: (c._plot.scaleX(t + 1) / VIEW_W) * rect.width,
          currentTarget: { getBoundingClientRect: () => rect } });
        const tt = c.shadowRoot.querySelector(".tooltip");
        if (tt && !tt.hidden && tt._html) tips.push(tt._html);
      }
      return tips;
    };
    const noDhw = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
    delete noDhw[DEFAULT_DHW];
    const { c: nc } = await deep(realisticHistory(FROZEN), noDhw, -10);
    const { c: dc } = await deep(realisticHistory(FROZEN), undefined, -10);
    const ncTips = pastTips(nc);
    const dcTips = pastTips(dc);
    check("D12 P3-G4: a no-DHW install's recorded past draws no DHW slot step",
      past(nc, "dhw_slots", "dhw_power").length === 0 &&
        past(nc, "space_slots", "space_power").length > 0 &&
        past(dc, "dhw_slots", "dhw_power").length > 0,
      `no-DHW ${past(nc, "dhw_slots", "dhw_power").length}, DHW ${past(dc, "dhw_slots", "dhw_power").length} past DHW step(s)`);
    check("D12 P3-G4: and no past hover on it names DHW heating, as the DHW install's does",
      ncTips.length > 0 && ncTips.every((h) => !/DHW heating/.test(h)) &&
        dcTips.some((h) => /DHW heating/.test(h)),
      `${ncTips.filter((h) => /DHW heating/.test(h)).length}/${ncTips.length} no-DHW tip(s) name it, ` +
        `${dcTips.filter((h) => /DHW heating/.test(h)).length}/${dcTips.length} DHW`);
  }
  {
    // The same rule for the zones: a single-zone plan (no upper or lower in
    // its forecast) beside a configured lower-floor probe draws no past
    // lower-floor trace; the two-zone plan with the same history does.
    const one = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true });
    const { c: oc } = await deep(realisticHistory(FROZEN), one, -10);
    const { c: tc } = await deep(realisticHistory(FROZEN), undefined, -10);
    const lowerPast = (c) => past(c, "house_temp", "lower").length;
    check("D12 P3-G4: a single-zone plan's recorded past draws no lower-floor trace, a two-zone plan's does",
      lowerPast(oc) === 0 && past(oc, "house_temp", "room").length > 0 && lowerPast(tc) > 0,
      `single-zone ${lowerPast(oc)}, two-zone ${lowerPast(tc)} past lower point(s)`);
  }
  {
    // And for the irradiance: a solar sensor publishing no horizon draws no
    // recorded irradiance; the same history beside its horizon does.
    const dark = twoZone(withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: true }));
    dark[SOLAR_ID] = { ...dark[SOLAR_ID], attributes: { ...dark[SOLAR_ID].attributes, forecast: [] } };
    const { c: sc } = await deep(realisticHistory(FROZEN), dark, -10);
    const { c: lc } = await deep(realisticHistory(FROZEN), undefined, -10);
    check("D12 P3-G4: a solar sensor with no published horizon draws no recorded irradiance",
      past(sc, "solar", "ghi").length === 0 && past(lc, "solar", "ghi").length > 0,
      `no horizon ${past(sc, "solar", "ghi").length}, horizon ${past(lc, "solar", "ghi").length} past point(s)`);
  }
  {
    // D12 pass 3, P3-G5, the combination matrix: DHW {present, absent} x tank
    // probe {mapped, absent} x a foreign sensor.vp_dhw_temperature {absent,
    // present} x view {live, panned 10 h into the recorded past}. The tank
    // reading is this install's own probe or none; a foreign value is never
    // read, asked for or drawn; the past DHW channels follow the DHW plan.
    // A probe mapped on an install without hot water is the user-enabled
    // sensor DHWEntityMixin keeps unavailable.
    const FOREIGN = "sensor.vp_dhw_temperature";
    const temp = { device_class: "temperature", unit_of_measurement: "°C" };
    const pts = (c, key) => {
      const s = (c._series || []).find((x) => x.key === key);
      return s ? s.lines.flatMap((l) => l.points) : [];
    };
    for (const dhw of [true, false]) {
      for (const probe of [true, false]) {
        for (const foreign of [false, true]) {
          const label = `DHW ${dhw ? "present" : "absent"}, probe ${probe ? "mapped" : "absent"}, foreign ${foreign ? "present" : "absent"}`;
          const st = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), { probes: probe });
          if (probe && !dhw) st[HISTORY_IDS.tank] = { state: "unavailable", attributes: temp };
          if (foreign) st[FOREIGN] = { state: "48.5", attributes: temp };
          if (!dhw) delete st[DEFAULT_DHW];
          const want = dhw && probe ? 49.5 : null;
          const live = build(st, {});
          const read = live.plan.statNumber("_dhw_temperature");
          const liveForeign = pts(live, "dhw_temp").some((p) => p.v === 48.5);
          check(`D12 P3-G5 matrix (${label}), live: the tank reading is ${want}, no foreign value drawn`,
            read === want && !liveForeign, `read ${read}, foreign drawn ${liveForeign}`);
          const e = realisticHistory(FROZEN);
          if (foreign) e[FOREIGN] = e[HISTORY_IDS.tank].map((r) => ({ ...r, state: "48.5" }));
          const { c, api } = await deep(e, st, -10);
          const asked = api.calls.some((p) => p.includes(FOREIGN));
          const pastTank = past(c, "dhw_temp", "dhw_temp");
          const pastDhw = past(c, "dhw_slots", "dhw_power").length;
          const ok = !asked && !pastTank.some((p) => p.v === 48.5) &&
            (pastTank.length > 0) === (dhw && probe) && (pastDhw > 0) === dhw;
          check(`D12 P3-G5 matrix (${label}), history: own tank past only, DHW slots only with DHW`,
            ok, `foreign asked ${asked}, past tank ${pastTank.length}, past DHW slots ${pastDhw}`);
        }
      }
    }
  }
}

// --- D12 pass 3, P3-G5: a sensor created only with an optional part ---------
// is read through the derivation from this card's own plan sensor, never by
// a suffix scan (DERIVE_ONLY_SUFFIXES); the tank probe's combination matrix
// is in the recorded-past block above.
{
  // The hot-water and mixing-valve advisors exist only with their part: an
  // install without it does not read another entry's advisor as its own,
  // and one with it reads its own beside that other entry's.
  for (const [sfx, kind] of [["_dhw_setpoint_advisor", "dhw"], ["_valve_target_recommendation", "valve"]]) {
    const other = { [`sensor.second_optimizer${sfx}`]: { state: "50", attributes: {} } };
    const own = { [`sensor.heat_pump_optimizer${sfx}`]: { state: "52", attributes: {} } };
    const without = build({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...other }, {}).plan;
    const withOwn = build({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...other, ...own }, {}).plan;
    check(`D12 P3-G5: the ${kind} advisor is this install's own or none`,
      without.statEntity(sfx) === null && (withOwn.statEntity(sfx) || {}).state === "52",
      `without: ${JSON.stringify(without.statEntity(sfx))}, with: ${(withOwn.statEntity(sfx) || {}).state}`);
  }
  // The other headline suffixes keep the hand-rename scan: a renamed
  // narrative sensor is still found (the scan is refused for DERIVE_ONLY_SUFFIXES).
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st["sensor.renamed_plan_narrative"] = { state: "fine", attributes: {} };
  check("D12 P3-G5: a hand-renamed headline sensor is still found by the suffix scan",
    (build(st, {}).plan.statEntity("_plan_narrative") || {}).state === "fine");
}

// --- D12 pass-3 carry D4: the plan step in progress stays in the window ------
// The default window used to open AT now, and buildSeries drops every point
// before the window's start, so the step that began before now vanished from
// the chart the moment now passed its start. The window opens at the start of
// the published step containing now; a clock on a step boundary is unchanged.
{
  const defaultWindow = fn("defaultWindow");
  const fc = plan.space_plan.forecast;
  const t3 = Date.parse(fc[3].t);
  const STEP_MS = Date.parse(fc[1].t) - Date.parse(fc[0].t);
  const rows = [];
  for (const off of [0, 1, 7, 14]) {
    const w = defaultWindow(fc, [], 24, t3 + off * 60000);
    rows.push(`${off}min:${w.start === t3}`);
  }
  check("carry D4: the window opens at the start of the step containing now",
    rows.every((r) => r.endsWith("true")), rows.join(" "));
  const atBoundary = defaultWindow(fc, [], 24, t3 + STEP_MS);
  check("carry D4: on the next step boundary it opens at now (null control)",
    atBoundary.start === t3 + STEP_MS, `${atBoundary.start - t3}`);
  const after = Date.parse(fc[fc.length - 1].t) + 2 * STEP_MS;
  check("carry D4: a clock past every published step keeps the full-extent fallback",
    defaultWindow(fc, [], 24, after).start === Date.parse(fc[0].t));
  const savedDate = ctx.Date;
  try {
    ctx.Date = frozenDateClass(RealDate, FROZEN + 7 * 60000);
    const c = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), {});
    const drawn = (c._series || []).some((s) => s.hasData &&
      (s.lines || []).some((l) => l.points.some((q) => q.t === FROZEN)));
    check("carry D4: seven minutes into a step, the card still draws that step",
      drawn && c._plot.windowStart === FROZEN, `windowStart-FROZEN ${c._plot.windowStart - FROZEN}`);
  } finally { ctx.Date = savedDate; }
}

// --- The host stays small ---------------------------------------------------
// The decomposition (#136) left the element with the Lovelace contract, the
// render cycle and its compositions, and nothing else. A ratchet, not a
// target: the ceiling may be lowered, never raised, and a feature that needs
// a new member on the element should ask whether it belongs to a
// collaborator instead.
{
  const HOST_MEMBER_CEILING = 26;
  const members = Object.getOwnPropertyNames(Card.prototype)
    .filter((n) => n !== "constructor");
  check(`the card element defines at most ${HOST_MEMBER_CEILING} members of its own (${members.length})`,
    members.length <= HOST_MEMBER_CEILING, members.join(", "));
}

// --- The markup gate's claim file is stamped for this release ---------------
// tests/card_drift.mjs compares this tree's card against GOLDEN_REF and runs
// only when that ref resolves; this check runs always, so a claim list left
// over from an earlier release fails a strict local run too -- the
// tests/entities.py precedent for tests/golden/claimed_drift.txt.
{
  const version = fs.readFileSync("VERSION", "utf8").trim();
  const { declared } = parseClaims(fs.readFileSync(CLAIM_FILE, "utf8"));
  const err = claimVersionError(declared, version);
  check(`the card markup gate's claim file is stamped for v${version}`, !err, err || "");
}

// --- Whose claim is it? the judgement card_drift.mjs gates its two claim ----
// failures on. Ported from tests/env_drift.py's `stale_claims_judged`, which
// #658 added there and card_drift.mjs never received. On the tree that merged
// #735's six card claims, `env_drift.py --claims-only` printed
// "claims hygiene: ok" while card_drift.mjs failed the same branch with one
// INHERITED CLAIMS and six STALE CLAIMs. Two gates reading one file must not
// answer differently about it, so these assert the SIBLING's rule -- the union
// over both claim files -- and not a card-shaped approximation of it.
{
  check("a docs-only three-dot moves nothing a claim excuses",
    movesClaimable(["docs/HANDOVER.md", "README.md", ".github/workflows/tests.yml"]) === false);
  check("the card source moves something a claim excuses",
    movesClaimable(["docs/HANDOVER.md", CLAIMED_CARD_PATH]) === true);
  check("justifiesCardClaim names the card and nothing beside it",
    justifiesCardClaim(CLAIMED_CARD_PATH) === true
    && justifiesCardClaim(CLAIMED_CARD_PATH + ".map") === false
    && justifiesCardClaim("custom_components/heatpump_optimizer/www/other.js") === false);
  // The union, deliberately: env_drift.py runs `inherited_claims_error`
  // against the CARD claim file gated on this same predicate, so a branch
  // touching only integration Python is judged for its card claims there.
  // Narrowing it here would re-open the disagreement the other way round.
  check("integration Python moves something a claim excuses (the union)",
    justifiesSolverClaim("custom_components/heatpump_optimizer/coordinator.py") === true
    && movesClaimable(["custom_components/heatpump_optimizer/coordinator.py"]) === true);
  check("a capture source moves something a claim excuses",
    CAPTURE_SOURCES.every((p) => justifiesSolverClaim(p) === true)
    && movesClaimable(["tests/golden.py"]) === true);
  check("a non-Python file under the integration does not, on its own",
    justifiesSolverClaim("custom_components/heatpump_optimizer/manifest.json") === false);
  check("a test script that is not a capture source does not",
    justifiesSolverClaim("tests/card.mjs") === false
    && movesClaimable(["tests/card.mjs", "tests/card_drift.mjs"]) === false);

  // three_dot_files' three commands, in order, and the uncommitted work the
  // third and second add. A stub runner records what it was asked.
  {
    const asked = [];
    const stub = (...a) => {
      asked.push(a.join(" "));
      if (a[0] === "diff" && a[a.length - 1] === "REF...HEAD") return "dev/changed.md\n";
      if (a[0] === "diff" && a[a.length - 1] === "HEAD") return " \ndev/changed.md\n";
      return "notes.txt\n";
    };
    const files = threeDotFiles(stub, "REF");
    // The sibling's commands are READ from tests/env_drift.py, so the two
    // copies cannot drift apart again (#2406: the Python twin gained
    // --no-renames and this pin went on asserting the old command).
    const pySrc = fs.readFileSync("tests/env_drift.py", "utf8");
    const pyFn = pySrc.slice(pySrc.indexOf("def three_dot_files("));
    const pyBody = pyFn.slice(0, pyFn.indexOf("\n    ):"));
    const sibling = [...pyBody.matchAll(/^\s*\[("git",[^\]]*)\],\s*$/gm)]
      .map((m) => JSON.parse(`[${m[1].replace(/f"\{ref\}/g, '"REF')}]`).slice(1).join(" "));
    check("threeDotFiles runs the sibling's three commands in order",
      sibling.length === 3
      && asked.length === 3 && asked.every((c, i) => c === sibling[i])
      && sibling.slice(0, 2).every((c) => c.includes("--no-renames")),
      `${asked.join(" | ")} vs env_drift: ${sibling.join(" | ")}`);
    check("threeDotFiles de-duplicates, drops blanks and sorts",
      files.join(",") === "dev/changed.md,notes.txt", files.join(","));
    check("an untracked card makes the three-dot claimable",
      claimsAreThisBranchs((...a) =>
        a[0] === "ls-files" ? CLAIMED_CARD_PATH + "\n" : "", "REF") === true);
    check("a docs-only three-dot is NOT this branch's claim to judge",
      claimsAreThisBranchs(() => "docs/HANDOVER.md\n", "REF") === false);
    // Per file kind, never per branch (#747). A solver diff can move a card
    // STATE through the payload, but the card claim LIST is not the solver
    // branch's to rewrite. `env_drift.py`'s claim_kinds refuses the rewrite,
    // so judging the list here demands the one action the other gate vetoes
    // (#948 sat one CI round in that deadlock).
    check("a solver-only three-dot is NOT this branch's CARD list to judge",
      claimsAreThisBranchs(
        () => "custom_components/heatpump_optimizer/optimizer.py\n",
        "REF", justifiesCardClaim) === false);
    check("a card diff IS this branch's card list to judge",
      claimsAreThisBranchs(() => CLAIMED_CARD_PATH + "\n", "REF",
        justifiesCardClaim) === true);
  }

  // Fail closed. A git command that did not answer must judge. A guard that
  // silences everything is worse than the bug it fixes, and reading stdout
  // without the exit status returns the same empty list for a failure as for
  // an unchanged tree.
  check("an unanswerable three-dot judges (fail closed)",
    claimsAreThisBranchs(() => { throw new Error("exit 128: no merge base"); }, "REF") === true);
}

// --- The #1266 collapse: every line a state has, not just the last -----------
//
// parseClaims keyed its map on the state name, so two bare claim lines for
// ONE state collapsed to the last. A branch that added a fresh claim beside
// the baseline's own line then parsed exactly equal to the baseline's single
// entry (the added claim was invisible). And card_drift.mjs's INHERITED
// CLAIMS fired on the branch's own list, while the Python gate, multi-valued
// since #1255 (parse_claim_map -> name -> every line's reason), answered
// "not inherited" on the same file. Two gates reading one file must not
// answer differently about it. The map carries every line's reason now, in
// file order, so equality is same names AND same lines, count included.
// And a claim file with one line per state parses to one reason per state,
// the shape every existing list already has.
{
  const ONE = "# claims-for: 6.6.6\n#\n\nplan_inline  # the baseline's reason\n";
  const TWO =
    "# claims-for: 6.6.6\n#\n\n" +
    "plan_inline  # this branch's fresh claim\n" +
    "plan_inline  # the baseline's reason\n";
  const one = parseClaims(ONE), two = parseClaims(TWO);
  const shape = (m) => JSON.stringify([...m]);
  check("parseClaims carries every line a state has, not just the last",
    shape(two.claims)
      === '[["plan_inline",["this branch\'s fresh claim","the baseline\'s reason"]]]',
    shape(two.claims));
  check("a claim file with one line per state parses to one reason per state",
    shape(one.claims) === '[["plan_inline",["the baseline\'s reason"]]]',
    shape(one.claims));
  check("an exact copy of the baseline's list still parses its equal",
    shape(parseClaims(ONE).claims) === shape(one.claims));
  // The comparison card_drift.mjs gates INHERITED CLAIMS on, pinned here
  // the way `claimsAreThisBranchs` is above. An added line beside an
  // inherited one is a rewrite, not an inheritance. An exact copy is still
  // the inherited list it always was, so the autofix that empties one
  // (env_drift.py's drop_inherited_claim_lines, multi-valued since #1255)
  // still sees it and still leaves a rewritten list alone.
  check("a claim added beside an inherited line is not an inherited list",
    sameClaimMap(two.claims, one.claims) === false,
    `two lines for one state parsed equal to the baseline's single entry: ${shape(two.claims)}`);
  check("an exact copy of a multi-line list still is the inherited list",
    sameClaimMap(parseClaims(TWO).claims, two.claims) === true
    && sameClaimMap(parseClaims(TWO).claims, parseClaims(
      "# claims-for: 6.6.6\nplan_inline  # this branch's fresh claim\n"
      + "plan_inline  # the baseline's reason\n").claims) === true);
  check("a different reason on the same line is not an inherited list either",
    sameClaimMap(parseClaims(
      "# claims-for: 6.6.6\nplan_inline  # a third reason\n").claims, one.claims) === false);
  check("empty lists claim nothing and are never an inheritance",
    sameClaimMap(parseClaims("# claims-for: 6.6.6\n").claims,
      one.claims) === false);
}

// R9-F10.8, the card lane: a claim file byte-identical to the fork point's
// is the no-claim state, and only lines the branch wrote may excuse a moved
// state. Before this, a solver branch that merged a card-claiming main was
// refused INHERITED CLAIMS, and once dropped or not, every line in the
// tree's file excused drift by name (#213's hole, card side).
{
  const MAIN = "# claims-for: 6.7.12\naway_toggle  # F6.4: another lane's claim\n";
  const carried = judgeCardClaims({ treeText: MAIN, baseText: MAIN, ours: true, refName: "REF" });
  check("a card claim file the branch never edited is not refused",
    carried.fails === 0 && carried.notes.length === 0,
    `fails=${carried.fails} notes=${JSON.stringify(carried.notes)}`);
  check("a carried card claim line excuses no moved state",
    carried.excusing.size === 0,
    `excusing=${JSON.stringify([...carried.excusing])}`);
  const authored = judgeCardClaims({
    treeText: MAIN + "dhw_card  # this lane moves it\n", baseText: MAIN,
    ours: true, refName: "REF" });
  check("a card claim line the branch wrote excuses its moved state",
    authored.fails === 0 && JSON.stringify([...authored.excusing])
      === '[["dhw_card",["this lane moves it"]]]',
    `fails=${authored.fails} excusing=${JSON.stringify([...authored.excusing])}`);
  const edited = judgeCardClaims({
    treeText: MAIN + "# a note this lane wrote\n", baseText: MAIN,
    ours: true, refName: "REF" });
  check("an edited card file that kept the baseline's list is still inherited",
    edited.fails === 1 && edited.notes[0].startsWith("INHERITED CLAIMS")
      && edited.excusing.size === 0,
    `fails=${edited.fails} notes=${JSON.stringify(edited.notes)}`);
  const foreign = judgeCardClaims({
    treeText: MAIN + "# a note this lane wrote\n", baseText: MAIN,
    ours: false, refName: "REF" });
  check("a branch that cannot move the card is reported, not judged",
    foreign.fails === 0 && foreign.notes[0].startsWith("NOT THIS BRANCH'S LIST"),
    `fails=${foreign.fails} notes=${JSON.stringify(foreign.notes)}`);
}

// --- #1495: the space-blocked de-emphasis and the measured "now" reading ---
// The plan sensor publishes `space_blocked` when the pump's mode cannot
// deliver space heat; the card then dims the promised house/upper/lower
// traces and labels them, instead of charting a promise the pump is not
// executing. The unblocked stock card (Scenario 1's `dump`) is the control.
const blockedStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
blockedStates[DEFAULT_SPACE].attributes.space_blocked = true;
const blockedCard = build(blockedStates);
const blockedDump = collect(blockedCard.shadowRoot).join("\n");
check("a space-blocked plan shows the no-space-heating banner",
  /No space heating in the pump&#39;s current mode|No space heating in the pump's current mode/.test(blockedDump));
check("a space-blocked plan dims the promised house traces",
  /<g opacity="0\.35">/.test(blockedDump));
check("an unblocked plan shows no no-space-heating banner and no dimming",
  !/No space heating in the pump/.test(dump) && !/<g opacity="0\.35">/.test(dump));

// The measured "now" temperature is read from the indoor sensor the same
// derivation the history pan uses; a live reading renders the corner label,
// an absent one renders nothing.
const nowStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
nowStates["sensor.heat_pump_optimizer_indoor_temperature_optimizer"] = {
  state: "16.8", attributes: { device_class: "temperature", unit_of_measurement: "°C" } };
// Also half-publishes the horizon (D4-s1-05 / P9-rca3, below): the "now"
// label, the now-temp reading and the estimated-prices label all draw in
// the same card, which is exactly what put them on one shared row.
nowStates[DEFAULT_SPACE].attributes.forecast =
  plan.space_plan.forecast.map((p, i) => ({ ...p, price_known: i < 40 }));
const nowCard = build(nowStates);
const nowDump = collect(nowCard.shadowRoot).join("\n");
check("a live indoor reading shows the corner now temperature, without a second 'now'",
  /text="16\.8 °C"|>16\.8 °C</.test(nowDump) && !/now 16\.8/.test(nowDump));
check("the default live view draws exactly one 'now' for the current moment",
  (nowDump.match(/class="now-label"/g) || []).length === 1
    && !/now [\d.]+ °C/.test(nowDump));
check("without an indoor reading the corner now label is absent",
  !/now-temp/.test(dump));

// --- D4-s1-05 / P9-rca3: the "now" label, the now-temp reading, and the ---
// estimated-prices label used to share one baseline (`plotT + font`). So
// the default live view (whose window opens AT "now") printed the "now"
// label directly over the measured-now reading anchored at the plot's own
// left edge. A card comment claimed the estimated-prices label "lives at a
// different x .. whenever both happen to be visible together", which the
// RCA grid found false at a second x. Each now gets its own row, so no pair
// can collide regardless of x.
{
  const yOf = (re) => { const m = nowDump.match(re); return m ? +m[1] : null; };
  const yNow = yOf(/<text class="now-label"[^>]*\sy="([\d.]+)"/);
  const yTemp = yOf(/<text class="now-temp"[^>]*\sy="([\d.]+)"/);
  const yEst = yOf(/<text class="estimated-label"[^>]*\sy="([\d.]+)"/);
  check("the 'now' label, the now-temp reading and the estimated-prices label all render",
    yNow !== null && yTemp !== null && yEst !== null,
    `now=${yNow} temp=${yTemp} est=${yEst}`);
  if (yNow !== null && yTemp !== null && yEst !== null) {
    check("no two of the three top-strip labels share a row (D4-s1-05, P9-rca3)",
      yNow !== yTemp && yNow !== yEst && yTemp !== yEst,
      `now=${yNow} temp=${yTemp} est=${yEst}`);
  }
}

// --- D4-s1-01 / P9-rca1 / D4-s3-04: one colour per status role ------------
// Error, success and warning text reads the card's status tokens
// (--hpo-crit, --hpo-ok, --hpo-warn). The pills, the setup diagram's invalid
// pipe and the what-if result use the same colour for that role, so a role
// is one colour on a page (D4-s3-04). The tokens' literals are picked in JS
// by `hass.themes.darkMode` (tokenDeclarations). They are never picked by a
// `prefers-color-scheme` media query (the OS setting, which HA's own dark
// mode can disagree with), nor by the theme's own `--error-color` etc.
// HA's stock dark theme sets `--error-color` to #db4437, 3.97:1 on #1c1c1c.
// A filled error control under white text reads --hpo-crit-fill, whose one
// literal clears 4.5:1 for white in both themes.
{
  const hex = (h) => {
    const n = parseInt(h.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => {
    const la = lum(a), lb = lum(b);
    return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
  };
  const TOKENS = fn("CARD_TOKENS");
  const card = { light: hex("#ffffff"), dark: hex("#1c1c1c") };
  for (const theme of ["light", "dark"]) {
    for (const name of ["--hpo-crit", "--hpo-ok", "--hpo-warn"]) {
      const c = hex(TOKENS[name][theme]);
      check(`${name} (${theme}) clears WCAG AA's 4.5:1 on the ${theme} card`,
        ratio(c, card[theme]) >= 4.5, `${TOKENS[name][theme]} measures ${ratio(c, card[theme]).toFixed(2)}:1`);
    }
    const fillLit = (TOKENS["--hpo-crit-fill"] || {})[theme];
    const fill = fillLit ? hex(fillLit) : null;
    check(`--hpo-crit-fill (${theme}) carries white text at 4.5:1`,
      !!fill && ratio(fill, card.light) >= 4.5, fill ? `${fillLit} measures ${ratio(fill, card.light).toFixed(2)}:1` : "no --hpo-crit-fill token");
  }
  check("no prefers-color-scheme media query is left keying these colours to the OS",
    !/@media\s*\(\s*prefers-color-scheme/.test(cardSrc));
  const cardStyleBlockFn = fn("cardStyleBlock");
  const lightCss = cardStyleBlockFn(false);
  const darkCss = cardStyleBlockFn(true);
  // The second palette D4-s3-04 measured: the six status literals and the
  // theme's own status variables. ACCENT_READABLE is the accent role's.
  const SECOND = ["#ca4c46", "#24845d", "#a16900", "#e0574d", "#1fad6b", "#ad7e1f"];
  for (const [theme, css] of [["light", lightCss], ["dark", darkCss]]) {
    // A token's own fallback literal is the role's colour, not a second one.
    const rules = css.replace(/:host \{[^}]*\}/, "").replace(/var\(--hpo-[\w-]+, #[0-9a-f]{6}\)/gi, "var()");
    const stray = SECOND.filter((h) => rules.toLowerCase().includes(h))
      .concat((rules.match(/var\(--(warning|error|success)-color[^)]*\)/g) || []));
    check(`cardStyleBlock (${theme}) paints status text from the status tokens alone`,
      stray.length === 0 &&
        /\.dearer \{\s*color: var\(--hpo-crit, #[0-9a-f]{6}\);/.test(css) &&
        /\.cheaper \{\s*color: var\(--hpo-ok, #[0-9a-f]{6}\);/.test(css) &&
        /\.wi-warn \{\s*color: var\(--hpo-warn, #[0-9a-f]{6}\);/.test(css),
      stray.join(", ") || (rules.match(/\.dearer \{[\s\S]{0,60}/) || [""])[0]);
  }

  // End-to-end: hass.themes.darkMode -- not the OS scheme -- decides which
  // literal the role token resolves to, and a toggle re-renders without any
  // other state changing.
  const critOf = (dump) => ((dump.match(/:host \{[^}]*?--hpo-crit: ([^;]+);/) || [])[1] || "").trim();
  const dmCard = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  dmCard.hass = { states: dmCard._hass.states, themes: { darkMode: true } };
  const dmDump = collect(dmCard.shadowRoot).join("\n");
  check("hass.themes.darkMode=true resolves the error role to its dark literal end to end",
    critOf(dmDump) === TOKENS["--hpo-crit"].dark, critOf(dmDump));
  dmCard.hass = { states: dmCard._hass.states, themes: { darkMode: false } };
  const dmDump2 = collect(dmCard.shadowRoot).join("\n");
  check("toggling hass.themes.darkMode back to false re-renders the light literal",
    critOf(dmDump2) === TOKENS["--hpo-crit"].light, critOf(dmDump2));
}

{
  // P9 (round-9 review M2): slotHitExtents grows narrow slots towards the
  // 24 px target floor, then splits any still-contested edge. Without that
  // last split two neighbours' hit rects overlap, and a tap on the overlap
  // opens the wrong slot. The browser grid's states never produce such a
  // crowd, so the invariant is pinned here: within one lane no two targets
  // overlap, and every target still covers its own ink.
  const slotHitExtents = fn("slotHitExtents");
  const crowds = {
    boxed_in: [[100, 103], [113, 116], [126, 129]],
    pair_close: [[100, 103], [108, 111]],
    shared_steps_like: [[50, 54], [60, 64], [70, 74], [80, 84], [90, 94]],
  };
  for (const [name, spans] of Object.entries(crowds)) {
    const drawn = spans.map(([x1, x2]) => ({ x1, x2, shown: true }));
    const hits = slotHitExtents(drawn, 0, 400, 24, () => true);
    const covers = hits.every((h, i) => h.left <= drawn[i].x1 + 1e-9 && h.right >= drawn[i].x2 - 1e-9);
    const disjoint = hits.every((h, i) => i + 1 >= hits.length || h.right <= hits[i + 1].left + 1e-9);
    check(`slotHitExtents ${name}: every hit target covers its own ink`, covers);
    check(`slotHitExtents ${name}: no two hit targets in the lane overlap`, disjoint);
  }
}

{
  // R11-REINTAKE-card-slot-floor (D4-criteria F1): a slot whose space between
  // its neighbours' inks is under the floor shares one target with a free
  // neighbour instead of covering foreign ink. Membership is pinned, not only
  // bounds: which slots share is what a press then offers.
  const slotHitGroups = fn("slotHitGroups");
  const ids = (gs) => JSON.stringify(gs.map((g) => g.members));
  const audit = (name, spans, plotL, plotR, minTarget, locked, want) => {
    const drawn = spans.map(([x1, x2]) => ({ x1, x2, shown: true }));
    const free = (d) => !locked.includes(drawn.indexOf(d));
    const gs = slotHitGroups(drawn, plotL, plotR, minTarget, free);
    check(`slotHitGroups ${name}: members ${want}`, ids(gs) === want, ids(gs));
    const seen = gs.flatMap((g) => g.members).sort((a, b) => a - b);
    check(`slotHitGroups ${name}: every shown run is in exactly one target`,
      JSON.stringify(seen) === JSON.stringify(drawn.map((d, i) => i)), JSON.stringify(seen));
    const foreign = gs.filter((g) => drawn.some((d, i) => !g.members.includes(i) &&
      g.left < d.x2 - 1e-9 && g.right > d.x1 + 1e-9));
    check(`slotHitGroups ${name}: no target covers a non-member's ink`, foreign.length === 0, ids(foreign));
    const own = gs.every((g) => g.members.every((i) => g.left <= drawn[i].x1 + 1e-9 && g.right >= drawn[i].x2 - 1e-9));
    check(`slotHitGroups ${name}: every target covers each member's ink`, own);
    return gs;
  };
  // BLOCKED.md's shared_steps dhw lane at 375 px under a coarse pointer
  // (handoff-wip ff2ba28d): 321 px across 900 units, a 44.5 px floor, inks
  // A-E; C sat at 41.04 px between B's and D's inks.
  const px = 321 / 900, floor = 44.5 / px;
  const geo375 = [[102.52, 110.77], [374.88, 399.64], [440.91, 449.16], [515.19, 589.47], [639.0, 672.01]];
  const atFloor = (gs, lockedIdx = []) => gs.filter((g) => !g.members.some((m) => lockedIdx.includes(m)))
    .every((g) => g.right - g.left >= floor - 1e-6);
  const g375 = audit("375 coarse", geo375, 77.76, 870.1, floor, [], "[[0],[1,2],[3],[4]]");
  check("slotHitGroups 375 coarse: every target reaches the 44.5 px floor", atFloor(g375),
    g375.map((g) => ((g.right - g.left) * px).toFixed(2)).join(" "));
  // The mirror (x -> 900 - x): the pair is C,D in its own left-to-right
  // order, and float residue after a merge must not merge B into it.
  const mirror = geo375.map(([a, b]) => [900 - b, 900 - a]).reverse();
  const gm = audit("375 coarse mirrored", mirror, 900 - 870.1, 900 - 77.76, floor, [], "[[0],[1],[2,3],[4]]");
  check("slotHitGroups 375 coarse mirrored: every target reaches the floor", atFloor(gm),
    gm.map((g) => ((g.right - g.left) * px).toFixed(2)).join(" "));
  // The P9 crowds above, at the fine floor (24 px + slack in units of 1 px).
  const boxed = [[100, 103], [113, 116], [126, 129]];
  audit("boxed_in", boxed, 0, 400, 24.5, [], "[[0,1],[2]]");
  audit("pair_close", [[100, 103], [108, 111]], 0, 400, 24.5, [], "[[0],[1]]");
  audit("shared_steps_like", [[50, 54], [60, 64], [70, 74], [80, 84], [90, 94]], 0, 400, 24.5, [], "[[0,1,2,3],[4]]");
  // A locked run never joins: its free neighbour merges to the free side.
  audit("boxed_in, run 0 locked", boxed, 0, 400, 24.5, [0], "[[0],[1,2]]");
  // Between two locked runs no merge is possible: the residual is reported
  // at its real width, not grown over locked ink.
  const res = audit("boxed_in, runs 0 and 2 locked", boxed, 0, 400, 24.5, [0, 2], "[[0],[1],[2]]");
  check("slotHitGroups boxed in by locked runs: the residual target stays at 23 units",
    Math.abs(res[1].right - res[1].left - 23) < 1e-9, String(res[1].right - res[1].left));
  // D12 rows: an empty lane (DHW absent) has no targets; a read-only chart
  // (what_if off) grows nothing and shares nothing.
  check("slotHitGroups: an empty lane has no targets", slotHitGroups([], 0, 400, 24.5, () => true).length === 0);
  check("slotHitGroups: a lane with nothing editable shares no target",
    ids(slotHitGroups(boxed.map(([x1, x2]) => ({ x1, x2, shown: true })), 0, 400, 24.5, () => false)) === "[[0],[1],[2]]");
  const targetMembers = fn("targetMembers");
  check("targetMembers: a shared target's members, a slot's own index, a lane's null",
    JSON.stringify([targetMembers({ index: "3", members: "3 4" }), targetMembers({ index: "2" }),
      targetMembers({ channel: "dhw" })]) === "[[3,4],[2],null]");
}

{
  // R9-UI-3 (#1791 D1, D2b): the header's status pill, the four stat tiles,
  // and the --hpo- token layer the card's colours now resolve through.
  const INDOOR_ID = "sensor.heat_pump_optimizer_indoor_temperature_optimizer";
  const LAST_ID = "sensor.heat_pump_optimizer_last_optimization";
  const NEXT_ID = "sensor.heat_pump_optimizer_next_optimization";
  const iso = (ms) => new Date(ms).toISOString();
  const withPlan = (states, kind, patch) => {
    const id = kind === "space" ? DEFAULT_SPACE : DEFAULT_DHW;
    const st = states[id];
    states[id] = { ...st, ...patch, attributes: { ...st.attributes, ...(patch.attributes || {}) } };
    return states;
  };
  const idle = () => withPlan(withPlan(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
    "space", { attributes: { active_now: false } }), "dhw", { attributes: { active_now: false } });
  const pillOf = (card) => {
    const m = collect(card.shadowRoot).join("\n").match(/<span class="status-pill tone-(\w+)" data-status="(\w+)"[^>]*>([^<]*)</);
    return m ? { tone: m[1], key: m[2], text: m[3] } : null;
  };
  const dumpOf = (card) => collect(card.shadowRoot).join("\n");

  // Pill states, in the precedence order statusPill documents.
  const pIdle = pillOf(build(idle()));
  check("UI-3 pill: no step heating now reads idle",
    !!pIdle && pIdle.key === "idle" && pIdle.tone === "idle" && pIdle.text === "Idle", JSON.stringify(pIdle));
  const pHeat = pillOf(build(withPlan(idle(), "dhw", { attributes: { active_now: true } })));
  check("UI-3 pill: a plan step active now reads heating",
    !!pHeat && pHeat.key === "heating" && pHeat.tone === "ok", JSON.stringify(pHeat));
  const staleStates = { ...idle(), [LAST_ID]: { state: iso(FROZEN - 4 * 3600e3), attributes: {} } };
  const pStale = pillOf(build(staleStates));
  check("UI-3 pill: a plan last solved 4 h ago, past max(3 x 30 min, 90 min), reads stale",
    !!pStale && pStale.key === "stale" && pStale.tone === "warn", JSON.stringify(pStale));
  // A 20 min solve interval puts three intervals at 60 min, under the floor:
  // 80 min old is inside the 90 min floor and must not read stale.
  const freshStates = { ...idle(), [LAST_ID]: { state: iso(FROZEN - 80 * 60e3), attributes: {} },
    [NEXT_ID]: { state: iso(FROZEN + 10 * 60e3), last_changed: iso(FROZEN - 10 * 60e3), attributes: {} } };
  const pFresh = pillOf(build(freshStates));
  check("UI-3 pill: a plan solved 80 min ago is inside the 90 min floor, not stale",
    !!pFresh && pFresh.key === "idle", JSON.stringify(pFresh));
  // A 120 min solve interval, read off next_optimization, lifts the limit
  // to 360 min, so the same 4 h age is no longer stale.
  const slowStates = { ...staleStates, [NEXT_ID]: { state: iso(FROZEN + 60 * 60e3),
    last_changed: iso(FROZEN - 60 * 60e3), attributes: {} } };
  const pSlow = pillOf(build(slowStates));
  check("UI-3 pill: the stale limit scales with the published solve interval",
    !!pSlow && pSlow.key === "idle", JSON.stringify(pSlow));
  const halfStates = withPlan(idle(), "space", { state: "no plan" });
  const pHalf = pillOf(build(halfStates));
  check("UI-3 pill: one plan sensor still planning is not fallback",
    !!pHalf && pHalf.key === "idle", JSON.stringify(pHalf));
  const fbStates = withPlan(withPlan(staleStates, "space", { state: "no plan" }), "dhw", { state: "no plan" });
  const pFb = pillOf(build(fbStates));
  check("UI-3 pill: no plan on either sensor reads fallback, ahead of stale",
    !!pFb && pFb.key === "fallback" && pFb.tone === "crit", JSON.stringify(pFb));
  const until = new Date(FROZEN + 2 * 3600e3);
  const manStates = withPlan(fbStates, "space",
    { attributes: { manual_override: { active: true, expires_at: until.toISOString() } } });
  const pMan = pillOf(build(manStates));
  check("UI-3 pill: a manual plan reads 'Manual plan until', ahead of everything else",
    !!pMan && pMan.key === "manual" && pMan.tone === "accent" && /^Manual plan until /.test(pMan.text),
    JSON.stringify(pMan));
  const noPlan = build({ [SOLAR_ID]: mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)[SOLAR_ID] });
  check("UI-3 pill: no plan sensor at all draws no pill", pillOf(noPlan) === null);

  // R11-OWNER-CARD-EXTERNAL-HEAT: the heating pill names what heats, and
  // external heat outranks it. Each case's null is a neighbouring case: the
  // other kind inactive, neither active (idle), the sensor off, the switch on.
  const heatOf = (space, dhw) => withPlan(withPlan(idle(), "space", { attributes: { active_now: space } }),
    "dhw", { attributes: { active_now: dhw } });
  for (const [s, d, want] of [[true, false, "Heating space"], [false, true, "Heating DHW"],
    [true, true, "Heating space+DHW"], [false, false, "Idle"]]) {
    const p = pillOf(build(heatOf(s, d)));
    check(`OWNER-EXTHEAT pill: space ${s ? "on" : "off"}, DHW ${d ? "on" : "off"} reads '${want}'`,
      !!p && p.text === want && p.key === (s || d ? "heating" : "idle") && p.tone === (s || d ? "ok" : "idle"),
      JSON.stringify(p));
  }
  // R11-OWNER-STATUS-PILL parity. plan_view.py's rows are a real coordinator
  // republished between solves: a step advance, a boost, a hot-water step and
  // the fixed comfort mode. Each row carries the climate's hvac_action beside
  // the two plan sensors' active_now. The card's pill reads heating exactly
  // where the climate does; its null is the rows where both read idle.
  const pillRows = plan.status_pill || [];
  check("OWNER-STATUS-PILL parity: the payload carries heating and idle rows",
    pillRows.some((r) => r.hvac_action === "heating") && pillRows.some((r) => r.hvac_action === "idle"),
    JSON.stringify(pillRows));
  for (const row of pillRows) {
    const p = pillOf(build(heatOf(row.space, row.dhw)));
    const want = row.hvac_action === "heating" ? "heating" : "idle";
    check(`OWNER-STATUS-PILL parity: ${row.case}: the pill reads '${want}' as the climate does`,
      !!p && p.key === want, JSON.stringify({ row, p }));
  }
  const EXT_ID = "binary_sensor.heat_pump_optimizer_external_heat_source";
  const withExt = (states, state, attributes = {}) => ({ ...states, [EXT_ID]: { state, attributes } });
  const pExt = pillOf(build(withExt(heatOf(true, false), "on", { suppressing_electric_dhw: true })));
  check("OWNER-EXTHEAT pill: the external heat sensor on reads 'External heat detected', ahead of heating",
    !!pExt && pExt.key === "external_heat" && pExt.text === "External heat detected", JSON.stringify(pExt));
  const extTitle = (dumpOf(build(withExt(idle(), "on"))).match(/data-status="external_heat" title="([^"]*)"/) || [])[1];
  check("OWNER-EXTHEAT pill: its title says planned heating is held back",
    /Planned heating is held back/.test(extTitle || ""), String(extTitle));
  const pExtOff = pillOf(build(withExt(heatOf(false, true), "off")));
  check("OWNER-EXTHEAT pill: the sensor off leaves the pill on heating",
    !!pExtOff && pExtOff.key === "heating" && pExtOff.text === "Heating DHW", JSON.stringify(pExtOff));
  const pExtOffIdle = pillOf(build(withExt(idle(), "off")));
  check("OWNER-EXTHEAT pill: the sensor off leaves the pill on idle",
    !!pExtOffIdle && pExtOffIdle.key === "idle", JSON.stringify(pExtOffIdle));
  const pIgnored = pillOf(build(withExt(heatOf(true, false), "on", { block_ignored: true })));
  check("OWNER-EXTHEAT pill: the sensor on with block_ignored true falls through to the heating the plan earns",
    !!pIgnored && pIgnored.key === "heating" && pIgnored.text === "Heating space", JSON.stringify(pIgnored));
  const pNotIgnored = pillOf(build(withExt(heatOf(true, false), "on", { block_ignored: false })));
  check("OWNER-EXTHEAT pill: block_ignored false still reads external heat",
    !!pNotIgnored && pNotIgnored.key === "external_heat", JSON.stringify(pNotIgnored));
  // withPlan writes in place, so staleStates now carries the manual override
  // set above; the stale case is rebuilt from idle().
  const pExtStale = pillOf(build(withExt({ ...heatOf(true, false),
    [LAST_ID]: { state: iso(FROZEN - 4 * 3600e3), attributes: {} } }, "on")));
  check("OWNER-EXTHEAT pill: a stale plan outranks external heat",
    !!pExtStale && pExtStale.key === "stale", JSON.stringify(pExtStale));
  // The sensor is read off the plan sensor's own device prefix, the way the
  // input problem sensor is: another device's sensor does not light this pill.
  const pForeign = pillOf(build({ ...heatOf(false, false),
    "binary_sensor.other_house_external_heat_source": { state: "on", attributes: {} } }));
  check("OWNER-EXTHEAT pill: an external heat sensor of another device prefix is not read",
    !!pForeign && pForeign.key === "idle", JSON.stringify(pForeign));
  const flipCard = build(heatOf(true, false));
  const flipBefore = pillOf(flipCard);
  flipCard.hass = { states: withExt(flipCard._hass.states, "on") };
  const flipAfter = pillOf(flipCard);
  check("OWNER-EXTHEAT pill: the sensor turning on redraws the pill with nothing else changing",
    !!flipBefore && flipBefore.key === "heating" && !!flipAfter && flipAfter.key === "external_heat",
    `${JSON.stringify(flipBefore)} -> ${JSON.stringify(flipAfter)}`);
  const pillKeys = ["status.external_heat", "status.external_heat_title", "status.heating_space",
    "status.heating_dhw", "status.heating_both"];
  const enText = pillKeys.map((k) => vm.runInContext(`L(${JSON.stringify(k)})`, ctx));
  for (const lang of ["sv", "de"]) {
    let got;
    try {
      vm.runInContext(`setLanguage(${JSON.stringify(lang)})`, ctx);
      got = pillKeys.map((k) => vm.runInContext(`L(${JSON.stringify(k)})`, ctx));
    } finally { vm.runInContext('setLanguage("en")', ctx); }
    check(`OWNER-EXTHEAT pill: ${lang} carries its own text for each new pill string`,
      got.every((t, i) => t && t !== pillKeys[i] && t !== enText[i]), got.join(" | "));
  }

  // The pill follows the clock as well as the sensors: the same states, past
  // the limit, must redraw with nothing in hass changing.
  const clockCard = build(freshStates);
  try {
    ctx.Date = class extends FrozenDate { static now() { return FROZEN + 11 * 60e3; } };
    clockCard.hass = { states: clockCard._hass.states };
    const p = pillOf(clockCard);
    check("UI-3 pill: crossing the stale limit redraws with no sensor changing",
      !!p && p.key === "stale", JSON.stringify(p));
  } finally { ctx.Date = FrozenDate; }

  // D2 fills: the price area at 16% and the solar area at 10%, the other
  // filled series at the card's 18%.
  const fillOf = (d, key) => (d.match(new RegExp(`<path class="series" data-key="${key}"[^>]*fill-opacity="([\\d.]+)"`)) || [])[1];
  const fDump = dumpOf(build(idle()));
  check("UI-3 fills: the price area is drawn at 16% and the solar area at 10%",
    fillOf(fDump, "price") === "0.16" && fillOf(fDump, "solar") === "0.1",
    `price ${fillOf(fDump, "price")}, solar ${fillOf(fDump, "solar")}`);

  // Tiles: price now, planned heating, plan cost, indoor temperature.
  const tileStates = { ...idle(), [INDOOR_ID]: { state: "20.9", last_updated: iso(FROZEN - 60e3),
    attributes: { unit_of_measurement: "°C", device_class: "temperature" } } };
  const tc = build(tileStates);
  const tDump = dumpOf(tc);
  const tileKeys = [...tDump.matchAll(/data-tile="(\w+)"/g)].map((m) => m[1]);
  check("UI-3 tiles: price now, planned heating, plan cost and indoor, in that order",
    tileKeys.join(",") === "price,energy,cost,indoor", tileKeys.join(","));
  const indoorTile = (d) => (d.match(/data-tile="indoor"[\s\S]*?<span class="tile-n">([^<]*)</) || [])[1];
  check("UI-3 tiles: the indoor tile shows the sensor's value", indoorTile(tDump) === "20.9", indoorTile(tDump));
  const sumOf = (a) => [DEFAULT_SPACE, DEFAULT_DHW].reduce((s, id) => s + tileStates[id].attributes[a], 0);
  const tileN = (d, k) => (d.match(new RegExp(`data-tile="${k}"[\\s\\S]*?<span class="tile-n">([^<]*)<`)) || [])[1];
  check("UI-3 tiles: planned heating sums both plans' kWh",
    tileN(tDump, "energy") === sumOf("total_energy_kwh").toFixed(1), tileN(tDump, "energy"));
  check("UI-3 tiles: plan cost sums both plans' cost",
    tileN(tDump, "cost") === sumOf("total_cost").toFixed(2), tileN(tDump, "cost"));
  tc.hass = { states: { ...tileStates, [INDOOR_ID]: { ...tileStates[INDOOR_ID],
    state: "21.4", last_updated: iso(FROZEN) } } };
  check("UI-3 tiles: an indoor sensor change alone re-renders the indoor tile",
    indoorTile(dumpOf(tc)) === "21.4", indoorTile(dumpOf(tc)));
  check("UI-3 tiles: show_stats: false draws no tile row",
    !/class="tiles"/.test(dumpOf(build(tileStates, { show_stats: false }))));
  // tvofi 2026-10-01 (macOS Safari): four columns keyed to the viewport
  // squeezed a narrow dashboard column until a price unit broke mid-word.
  // The tile and headline rows are two across at every width, with no media
  // rule widening them, and wrap between words.
  const gridOf = (d, sel) => (d.match(new RegExp(`\\${sel} \\{[^}]*grid-template-columns: ([^;]+);`)) || [])[1];
  check("tiles: the tile and headline rows are two across outside any media rule",
    gridOf(tDump, ".tiles") === "repeat(2, minmax(0, 1fr))" &&
    gridOf(tDump, ".hl-stats") === "repeat(2, minmax(0, 1fr))" &&
    !/\.(tiles|hl-stats)\b[^{]*\{[^}]*repeat\(4/.test(tDump) &&
    !/\.(tile-v|hl-value) \{[^}]*overflow-wrap: anywhere/.test(tDump),
    `${gridOf(tDump, ".tiles")} / ${gridOf(tDump, ".hl-stats")}`);
  // The expanded dialog's Plan page opens with the same tiles and headline.
  tc._onCardClick({}); tc.dialog.page = "plan"; tc._render();
  const dlgDump = (dumpOf(tc).match(/<dialog[\s\S]*$/) || [""])[0];
  const dlgTiles = [...dlgDump.matchAll(/data-tile="(\w+)"/g)].map((m) => m[1]).join(",");
  check("tiles: the expanded Plan page shows the four tiles above its chart",
    dlgTiles === "price,energy,cost,indoor" &&
    dlgDump.indexOf('class="tiles"') < dlgDump.indexOf('class="chartwrap'), dlgTiles);

  // Tokens: every var(--hpo-*) the card uses is declared, one var() level
  // deep with a literal fallback, and dark mode resolves to the dark literal.
  const tokensOf = (dump) => {
    const host = (dump.match(/:host \{([^}]*)\}/) || [])[1] || "";
    return Object.fromEntries([...host.matchAll(/(--hpo-[\w-]+):\s*([^;]+);/g)].map((m) => [m[1], m[2].trim()]));
  };
  const lit = (v) => (v.match(/#[0-9a-f]{6}\b/i) || [])[0];
  const lum = (hex) => {
    const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
      .map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4));
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const PAIRS = [["--hpo-text", "--hpo-surface"], ["--hpo-text-2", "--hpo-surface"],
    ["--hpo-ink", "--hpo-surface-2"], ["--hpo-ink-2", "--hpo-surface-2"], ["--hpo-accent", "--hpo-surface-2"],
    ["--hpo-ok", "--hpo-ok-bg"], ["--hpo-warn", "--hpo-warn-bg"], ["--hpo-crit", "--hpo-crit-bg"]];
  const lightCard = build(tileStates);
  const darkCard = build(tileStates);
  darkCard.hass = { states: darkCard._hass.states, themes: { darkMode: true } };
  const themes = { light: dumpOf(lightCard), dark: dumpOf(darkCard) };
  for (const [theme, dump] of Object.entries(themes)) {
    const tok = tokensOf(dump);
    const used = new Set([...dump.matchAll(/var\((--hpo-[\w-]+)/g)].map((m) => m[1]));
    const undeclared = [...used].filter((t) => !(t in tok));
    check(`UI-3 tokens (${theme}): every var(--hpo-*) the card uses is declared on :host`,
      Object.keys(tok).length >= 15 && undeclared.length === 0,
      `${Object.keys(tok).length} declared; undeclared: ${undeclared.join(", ")}`);
    const deep = Object.entries(tok).filter(([, v]) => /--hpo-/.test(v) || (/var\(/.test(v) && !lit(v)) || (v.match(/var\(/g) || []).length > 1);
    check(`UI-3 tokens (${theme}): each token is one var() level deep with a literal fallback`,
      deep.length === 0, deep.map(([k, v]) => `${k}: ${v}`).join("; "));
    const low = PAIRS.map(([f, b]) => [f, b, tok[f] && tok[b] ? ratio(lit(tok[f]), lit(tok[b])) : 0])
      .filter(([, , r]) => r < 4.5);
    check(`UI-3 tokens (${theme}): pill, tile and text pairs clear 4.5:1 on the literals`,
      low.length === 0, low.map(([f, b, r]) => `${f} on ${b} ${r.toFixed(2)}`).join("; "));
  }
  const lt = tokensOf(themes.light), dt = tokensOf(themes.dark);
  check("UI-3 tokens: dark mode resolves the surface to the dark literal",
    lit(lt["--hpo-surface"] || "") === "#ffffff" && lit(dt["--hpo-surface"] || "") === "#1c1c1c",
    `${lt["--hpo-surface"]} / ${dt["--hpo-surface"]}`);
  const lightFallbacks = [...themes.dark.matchAll(/var\(--hpo-(?:text|surface), (#[0-9a-f]{6})\)/gi)]
    .map((m) => m[1].toLowerCase()).filter((h) => h === "#212121" || h === "#ffffff");
  check("UI-3 tokens: no use site in dark mode keeps a light text or surface fallback",
    lightFallbacks.length === 0, lightFallbacks.join(", "));
}

// --- Scenario: the Health tab (R9-UX-3) -------------------------------------
//
// Inputs come from the Input Problem binary sensor, the plan's age from the last and
// next optimization sensors, the sensors still waiting for evidence from
// their own unavailable state (HA hides their attributes). A first-plan
// checklist comes from what the card can read, and there is a header pill.
{
  const PFX = "sensor.heat_pump_optimizer";
  const BIN = "binary_sensor.heat_pump_optimizer_input_problem";
  const iso = (ms) => new Date(ms).toISOString();
  const healthStates = () => {
    const s = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    s[DEFAULT_SPACE].attributes.setup_topology = {
      two_zone: false, dhw: true, valve_mode: "manual", buffer: { volume_l: 750, is_store: true, max_temp: 70 },
      wood: { present: false, volume_l: 500 }, edges: [],
      slots: [
        { key: "indoor_temp_entity", label: "Indoor temperature", place: "upper_zone", entity: "sensor.indoor", domains: ["sensor"] },
        { key: "heat_pump_switch_entity", label: "Heat pump switch", place: "heat_pump", entity: "switch.hp", domains: ["switch"] },
        { key: "heat_pump_power_entity", label: "Power meter", place: "heat_pump", entity: null, domains: ["sensor"] },
      ],
    };
    s[BIN] = { state: "on", last_updated: "t1", attributes: {
      problems: [{ input: "outdoor_temp_entity", entity_id: "sensor.outdoor", problem: "stale",
        age_minutes: 130, max_age_minutes: 60 }],
      problem_messages: ["sensor.outdoor: stale (last report 130 min)"],
      input_ages_minutes: { indoor_temp_entity: 3, outdoor_temp_entity: 130, dhw_temp_entity: 4 } } };
    s[`${PFX}_last_optimization`] = { state: iso(FROZEN - 12 * 60e3), last_changed: iso(FROZEN - 12 * 60e3), attributes: {} };
    s[`${PFX}_next_optimization`] = { state: iso(FROZEN + 18 * 60e3), last_changed: iso(FROZEN - 12 * 60e3), attributes: {} };
    s[`${PFX}_optimization_status`] = { state: "optimal", last_updated: "t1", attributes: {
      solve_time_ms: 1400, prices_available: 96, weather_forecast_available: 48 } };
    s[`${PFX}_plan_monthly_savings`] = { state: "unavailable", attributes: {} };
    s[`${PFX}_learning_observed_cop`] = { state: "unavailable", attributes: {} };
    s[`${PFX}_prediction_accuracy`] = { state: "0.3", last_updated: "t1", attributes: { waiting_for: null } };
    // The score stays `unknown` with its attributes while it waits (#2258).
    s[`${PFX}_plan_optimization_score`] = { state: "unknown", last_updated: "t1", attributes: {
      waiting_for: "first_scored_day", overall: null,
      reasons: { machine: "cop_watch_learning", operation: "no_scored_day", overall: "first_scored_day" } } };
    return s;
  };
  const mkHealth = (states, lang) => {
    const calls = [];
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states, ...(lang ? { language: lang } : {}), callService: async (...a) => { calls.push(a); } };
    c._onCardClick({});
    c.dialog.page = "health";
    c._render();
    return { c, calls, html: () => collect(c.shadowRoot).join("\n") };
  };
  const pageOf = (h) => h.slice(h.indexOf('health-page"'));
  const { c, calls, html } = mkHealth(healthStates());
  const h = html();
  const page = pageOf(h);
  check("the dialog has a Health tab after Advisor",
    /data-page="advisor"[\s\S]*data-page="health"/.test(h));
  check("the Health page renders", /health-page"/.test(h) && /Inputs/.test(page));
  const stale = page.match(/<div class="health-row"[^>]*data-health-input="outdoor_temp_entity"[\s\S]*?<\/div>\s*<\/div>/);
  check("a stale input says what is wrong with its age and its limit",
    !!stale && /Stale/.test(stale[0]) && /2 h 10 min/.test(stale[0]) && /limit 1 h/.test(stale[0]),
    stale && stale[0]);
  const fresh = page.match(/data-health-input="indoor_temp_entity"[\s\S]*?<\/div>\s*<\/div>/);
  check("a healthy input shows Fresh with its age",
    !!fresh && /Fresh/.test(fresh[0]) && /3 min ago/.test(fresh[0]), fresh && fresh[0]);
  check("no 'plan uses X instead' text is invented (the fallback is not published)",
    !/instead/i.test(page.slice(0, page.indexOf("health-learning"))));
  check("the plan block shows solved-ago, next solve, steps and solve time",
    /Solved 12 min ago/.test(page) && /Next solve in 18 min/.test(page) && /1\.4 s/.test(page)
    && /\d+ steps/.test(page), page.slice(page.indexOf("health-plan"), page.indexOf("health-plan") + 600));
  const pill = h.match(/<span data-health-pill="(\w+)" class="status-pill tone-(\w+)"[^>]*>([^<]*)</);
  check("the header pill reads 1 input problem (warn)",
    !!pill && pill[2] === "warn" && pill[3] === "1 input problem", JSON.stringify(pill));
  const two = healthStates();
  two[BIN].attributes.problems.push({ input: "dhw_temp_entity", entity_id: "sensor.tank",
    problem: "unavailable", age_minutes: null, max_age_minutes: 60 });
  const pill2 = mkHealth(two).html().match(/data-health-pill="(\w+)" class="status-pill tone-(\w+)"[^>]*>([^<]*)</);
  check("two failing inputs read 2 input problems", !!pill2 && pill2[3] === "2 input problems", JSON.stringify(pill2));
  // R10-HOTFIX-CARD-HEALTH-TEXT: the pill counts every problem kind, so it
  // names none. One unavailable input and nothing stale: a pill reading
  // "stale" over a page with no Stale row is the contradiction the owner
  // reported, in every shipped language.
  const unav = healthStates();
  unav[BIN].attributes.problems = [{ input: "dhw_temp_entity", entity_id: "sensor.tank",
    problem: "unavailable", age_minutes: null, max_age_minutes: 60 }];
  const unavPills = ["en", "sv", "de"].map((lang) => {
    const uh = mkHealth(unav, lang).html();
    const p = uh.match(/data-health-pill="\w+" class="status-pill tone-(\w+)"[^>]*>([^<]*)</);
    const staleWord = fn("STRINGS")[lang]["health.stale"];
    return { lang, tone: p && p[1], text: p && p[2], staleWord,
      staleRow: (pageOf(uh).match(new RegExp(`>${staleWord}<`, "g")) || []).length };
  });
  check("one unavailable input: the pill counts it and does not call it stale (en, sv, de)",
    unavPills.every((u) => u.tone === "warn" && /^1\b/.test(u.text || "") && u.staleRow === 0 &&
      !(u.text || "").toLowerCase().includes(u.staleWord.toLowerCase().slice(0, 5))),
    JSON.stringify(unavPills));
  check("an unavailable input says so in words",
    /Unavailable/.test(pageOf(mkHealth(two).html())));
  const ok = healthStates();
  ok[BIN] = { state: "off", last_updated: "t1", attributes: { problems: [],
    input_ages_minutes: { indoor_temp_entity: 3 } } };
  const okHtml = mkHealth(ok).html();
  const pillOk = okHtml.match(/data-health-pill="(\w+)" class="status-pill tone-(\w+)"[^>]*>([^<]*)</);
  check("with no problems the pill reads All inputs fresh (ok)",
    !!pillOk && pillOk[2] === "ok" && pillOk[3] === "All inputs fresh", JSON.stringify(pillOk));
  const noBin = healthStates();
  delete noBin[BIN];
  const nbHtml = mkHealth(noBin).html();
  check("without the Input Problem sensor there is no health pill and no input rows",
    !/data-health-pill/.test(nbHtml) && !/data-health-input/.test(nbHtml));

  check("still learning lists unavailable waiting sensors with a reason in words",
    /Savings this month/.test(page) && /first month with a booked saving/i.test(page)
    && /Heat pump COP/.test(page) && /power meter/i.test(page)
    && /Optimization score/.test(page));
  check("a sensor that has evidence is not listed as learning",
    !/Prediction accuracy/.test(page.slice(page.indexOf("health-learning"), page.indexOf("health-support"))));
  // R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE: the savings sensor stays available
  // with closed months' rows while the open saving waits; the row names why.
  for (const [code, re] of [["fuel_unpriced", /fuel has no price/], ["old_basis", /earlier saving reference/],
    ["below_meter_floor", /under half the metered energy/], ["open_month_coverage", /a day of this month/]]) {
    const st = healthStates();
    st[`${PFX}_plan_monthly_savings`] = { state: "unknown", last_updated: "t1",
      attributes: { waiting_for: code, savings_months: [{ month: "2026-11", estimated: false, savings_sek: 50 }] } };
    const learning = pageOf(mkHealth(st).html());
    check(`the savings learning row names its wait reason (${code})`,
      re.test(learning) && !/first month with a booked saving/i.test(learning), learning.slice(0, 400));
  }
  const allDone = healthStates();
  for (const k of ["plan_monthly_savings", "learning_observed_cop", "plan_optimization_score"]) {
    allDone[`${PFX}_${k}`] = { state: "1", last_updated: "t1", attributes: {} };
  }
  check("when nothing is waiting the learning block is absent",
    !/health-learning/.test(mkHealth(allDone).html()));

  const done = (key) => new RegExp(`data-check="${key}" data-done="(true|false)"`).exec(page);
  check("the checklist marks price, weather, indoor and heat pump control done from what the card reads",
    ["price", "weather", "indoor", "control"].every((k) => (done(k) || [])[1] === "true"),
    ["price", "weather", "indoor", "control"].map((k) => `${k}=${(done(k) || [])[1]}`).join(" "));
  check("a missing power meter is recommended with an Assign action; insight sensors have a Show action",
    (done("power") || [])[1] === "false" && /data-act="assign" data-key="heat_pump_power_entity"/.test(page)
    && /data-check="insight"[\s\S]*?data-act="show_entities"/.test(page));
  check("the insight-sensor row carries no invented count", !/\d+ insight sensors/.test(page));
  const noPrice = healthStates();
  noPrice[`${PFX}_optimization_status`].attributes.prices_available = 0;
  check("the price step is not done without prices",
    /data-check="price" data-done="false"/.test(pageOf(mkHealth(noPrice).html())));
  check("the diagnostics link goes to the integration page",
    /data-act="diagnostics"/.test(page) && /Something looks wrong\?/.test(page));
  const dg = mkHealth(healthStates());
  const hist = [];
  ctx.history = { ...NAV.history, pushState: (_a, _b, path) => hist.push(path) };
  const btn = dg.c.shadowRoot.querySelector('[data-act="diagnostics"]');
  try {
    if (btn) await Promise.all((btn._listeners.click || []).map((f) => f({ stopPropagation() {}, detail: 1 })));
  } finally { ctx.history = NAV.history; }
  check("pressing it with no entry to fetch for opens /config/integrations/integration/heatpump_optimizer",
    hist.includes("/config/integrations/integration/heatpump_optimizer"), JSON.stringify(hist));
  const pw = mkHealth(healthStates());
  const assignBtn = pw.c.shadowRoot.querySelector('[data-check="power"] [data-act="assign"]');
  if (assignBtn) await Promise.all((assignBtn._listeners.click || []).map((f) => f({ stopPropagation() {}, detail: 1 })));
  check("Assign on the power meter opens the Setup picker for that slot",
    pw.c.dialog.page === "setup" && pw.c.setup.pickerKey === "heat_pump_power_entity",
    `${pw.c.dialog.page} ${pw.c.setup.pickerKey}`);
  // P08 (carry 5): and draws it -- a press that only set the state would leave
  // the Health page on screen until something else re-rendered.
  check("Assign redraws the dialog on the Setup page",
    /setup-page/.test(pw.html()) && !/health-page"/.test(pw.html()));
  {
    // #4043 review: the checklist's Assign is the same deep link into the
    // picker, so a non-admin sees the step without its button.
    const npw = mkHealth(healthStates());
    npw.c.hass = { ...npw.c.hass, user: { is_admin: false } };
    npw.c._render();
    check("admin gate: non-admin health checklist keeps the power step but no Assign",
      /data-check="power" data-done="false"/.test(npw.html())
      && !npw.c.shadowRoot.querySelector('[data-check="power"] [data-act="assign"]'));
  }

  const sig1 = c._signature();
  const s2 = healthStates();
  s2[BIN] = { ...s2[BIN], last_updated: "t2", state: "off", attributes: { problems: [], input_ages_minutes: {} } };
  c.hass = { states: s2, callService: async () => {} };
  check("the render signature follows the Input Problem sensor", c._signature() !== sig1);
  const s3 = healthStates();
  s3[`${PFX}_plan_monthly_savings`] = { state: "5", last_updated: "t3", attributes: {} };
  c.hass = { states: s3, callService: async () => {} };
  check("and the waiting sensors", c._signature() !== sig1 && c._signature() !== undefined);

  // R9-UX-7 (#1795): "What the model has learned", read from the model-status
  // sensor's attributes. A learner with evidence says how much and what it
  // means against the settings' estimate. One without says it is still the
  // estimate. The tank row exists only with a tank, the lower floor only once
  // learned, and the internal-gains strip only with a 24-hour profile.
  const MODEL = `${PFX}_learning_model_status`;
  const modelStates = (over = {}) => {
    const s = healthStates();
    s[MODEL] = { state: "learned", last_updated: "t1", attributes: {
      heat_loss_w_per_k: 142.0,
      heat_loss: { scale: 1.08, samples: 21, learned: true },
      lower_floor: { ratio: 1.0, samples: 0, learned: false },
      solar_aperture: { scale: 1.15, samples: 6, needed: 30 },
      tank_cooling: { rate_c_per_h: 0.9, samples: 30, learned: true },
      cop: { scale: 0.97, samples: 12, alarm: false, watched_buckets: 2 },
      internal_gains_kw: [0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.4, 0.4, 0.3, 0.3, 0.3, 0.3,
        0.3, 0.3, 0.3, 0.3, 0.4, 0.5, 0.6, 0.5, 0.4, 0.3, 0.2, 0.2],
      ...over } };
    // A power meter, so the house's heat loss is observable (R10-UX-HEALTH D).
    s[DEFAULT_SPACE].attributes.setup_topology.slots[2].entity = "sensor.hp_power";
    return s;
  };
  const modelOf = (states, lang) => {
    const p = pageOf(mkHealth(states, lang).html());
    const at = p.indexOf("health-model");
    return at < 0 ? "" : p.slice(at, p.indexOf("health-support", at) < 0 ? undefined : p.indexOf("health-support", at));
  };
  const rowOf = (m, id) => (new RegExp(`data-model-row="${id}"[\\s\\S]*?</div>`).exec(m) || [""])[0];
  const mp = modelOf(modelStates());
  check("UX-7: the Health page has a 'What the model has learned' block from the model status sensor",
    /What the model has learned/.test(mp), mp.slice(0, 300));
  check("UX-7: heat loss shows W/K, its evidence and the comparison with the settings' estimate",
    /142 W\/K/.test(rowOf(mp, "heat_loss")) && /21 samples/.test(rowOf(mp, "heat_loss"))
    && /8 % faster than the settings estimated/.test(rowOf(mp, "heat_loss")), rowOf(mp, "heat_loss"));
  check("UX-7: solar gain still learning says how far along, against the learner's own need",
    /6 of about 30 samples/.test(rowOf(mp, "solar")), rowOf(mp, "solar"));
  check("UX-7: tank cooling and heat pump efficiency have their rows",
    /0\.9 °C per hour/.test(rowOf(mp, "tank")) && /Normal/.test(rowOf(mp, "cop"))
    && /No sign of degradation/.test(rowOf(mp, "cop")), rowOf(mp, "tank") + rowOf(mp, "cop"));
  check("UX-7: an unlearned lower floor has no row; a learned one does",
    !/data-model-row="lower"/.test(mp)
    && /20 % slower than the settings estimated/.test(rowOf(modelOf(modelStates({
      lower_floor: { ratio: 0.8, samples: 14, learned: true } })), "lower")));
  const strip = (mp.match(/class="gains-bar"/g) || []).length;
  check("UX-7: the internal-gains strip draws 24 hourly bars and names the peak hour",
    strip === 24 && /0\.6 kW around 18:00/.test(rowOf(mp, "gains")), `${strip} bars; ${rowOf(mp, "gains")}`);
  check("UX-7: no tank row without a tank, and no strip without a profile",
    !/data-model-row="tank"/.test(modelOf(modelStates({ tank_cooling: null })))
    && !/gains-bar/.test(modelOf(modelStates({ internal_gains_kw: null }))));
  const fresh7 = modelOf(modelStates({ heat_loss: { scale: 1.0, samples: 0, learned: false } }));
  check("UX-7: a heat loss with no evidence says it is still the settings' estimate",
    /still the settings' estimate/i.test(rowOf(fresh7, "heat_loss")), rowOf(fresh7, "heat_loss"));
  check("UX-7: a COP alarm is said in words, with a warn tone",
    /data-model-row="cop"[^>]*data-tone="warn"/.test(modelOf(modelStates({
      cop: { scale: 0.8, samples: 40, alarm: true, watched_buckets: 3 } }))));
  const noModel = healthStates();
  check("UX-7: without the model status sensor the block is absent",
    !/health-model/.test(pageOf(mkHealth(noModel).html())));
  const un7 = modelStates();
  un7[MODEL] = { state: "unavailable", attributes: {} };
  check("UX-7: and absent while it is unavailable", !/health-model/.test(pageOf(mkHealth(un7).html())));
  check("UX-7: the block speaks Swedish", /Vad modellen har lärt sig/.test(modelOf(modelStates(), "sv-SE")));
  {
    const hm = mkHealth(modelStates());
    const sigA = hm.c._signature();
    const moved = modelStates({ heat_loss_w_per_k: 150.0 });
    moved[MODEL].last_updated = "t9";
    hm.c.hass = { states: moved, callService: async () => {} };
    check("UX-7: the render signature follows the model status sensor", hm.c._signature() !== sigA);
  }

  const sv = mkHealth(healthStates(), "sv-SE").html();
  check("the Health page and pill speak Swedish",
    /Indata/.test(sv) && /1 indataproblem/.test(sv) && /Hälsa/.test(sv) && /Ladda ner diagnostik/.test(sv));
  check("the card never reads a disabled-by-default sensor for the Health page",
    !/_contract_comparison|_dhw_heavy_day|_wood_burn_advisor|_measured_power/.test(
      cardSrc.slice(cardSrc.indexOf("const HEALTH_WAITING"), cardSrc.indexOf("const HEALTH_WAITING") + 600)));

  // A plan older than its limit is stale (warn); a fresh one stays ok.
  const planPill = (states) => {
    const p = pageOf(mkHealth(states).html());
    return /health-plan[\s\S]*?status-pill tone-(\w+)">([^<]*)</.exec(p);
  };
  const oldPlan = healthStates();
  oldPlan[`${PFX}_last_optimization`].state = iso(FROZEN - 5 * 24 * 60 * 60e3);
  const pOld = planPill(oldPlan), pNew = planPill(healthStates());
  check("a plan older than its limit shows a warn Stale pill on the plan row",
    !!pOld && pOld[1] === "warn" && pOld[2] === "Stale", JSON.stringify(pOld));
  check("a fresh plan shows an ok Fresh pill on the plan row",
    !!pNew && pNew[1] === "ok" && pNew[2] === "Fresh", JSON.stringify(pNew));

  const hasPower = healthStates();
  hasPower[DEFAULT_SPACE].attributes.setup_topology.slots[2].entity = "sensor.hp_power";
  const pwPage = pageOf(mkHealth(hasPower).html());
  check("an assigned power meter shows the power step done, with no Assign action",
    (new RegExp('data-check="power" data-done="(true|false)"').exec(pwPage) || [])[1] === "true"
    && !/data-act="assign"/.test(pwPage));

  // Unavailable or unknown Input Problem sensor: attributes are untrustworthy.
  for (const state of ["unavailable", "unknown"]) {
    const g = healthStates();
    g[BIN] = { state, last_updated: "t1", attributes: { problems: [], input_ages_minutes: { indoor_temp_entity: 3 } } };
    const gh = mkHealth(g).html();
    check(`with the Input Problem sensor ${state} the header pill does not claim All inputs fresh`,
      !/data-health-pill/.test(gh) && !/All inputs fresh/.test(gh));
    check(`with the Input Problem sensor ${state} the inputs block claims no healthy inputs`,
      !/data-health-input/.test(gh) && !/health-h">Inputs/.test(pageOf(gh)));
  }

  // Every problem code the integration publishes has words in both languages.
  // The codes are the keys of inputs.py's PROBLEM_WORDS, the reader's one table of
  // published classes; tests/debug_collect.py's ast census holds that table equal to
  // every class literal inputs.py sets, by assignment or through _set_problem. So a
  // class is enumerated here whichever route sets it (#2873: a regex over one
  // assignment form lost `implausible` when it moved behind _set_problem).
  const inputsPy = fs.readFileSync("custom_components/heatpump_optimizer/inputs.py", "utf8");
  const table = /^PROBLEM_WORDS: dict\[str, str\] = \{\n([\s\S]*?)^\}/m.exec(inputsPy);
  const codes = table ? [...table[1].matchAll(/^\s+"(\w+)":/gm)].map((m) => m[1]) : [];
  const assigned = [...new Set([...inputsPy.matchAll(/(?:reading\.problem = |_set_problem\(reading, )"(\w+)"/g)]
    .map((m) => m[1]))].filter((k) => k !== "not_configured" && !codes.includes(k));
  check("inputs.py publishes problem codes the card can be enumerated against",
    codes.includes("unknown_unit") && codes.includes("stale") && codes.length >= 8 && assigned.length === 0,
    `${codes.join(",")} | set but not in PROBLEM_WORDS: ${assigned.join(",")}`);
  // The render check below cannot see a missing Swedish word: L() falls back to
  // the English table. So each code's own key is read from both tables directly.
  const strings = fn("STRINGS");
  const keyOf = (code) => (code === "stale" ? "health.stale" : `health.p_${code}`);
  for (const lang of Object.keys(strings)) {
    const missing = codes.filter((k) => !(typeof strings[lang][keyOf(k)] === "string" && strings[lang][keyOf(k)].trim()));
    check(`every published problem code has its own words in the card's ${lang} table`,
      missing.length === 0, missing.join(","));
  }
  const wordsFor = (lang, code) => {
    const w = healthStates();
    w[BIN].attributes.problems = [{ input: `in_${code}`, entity_id: "sensor.x", problem: code,
      age_minutes: null, max_age_minutes: null }];
    const m = new RegExp(`data-health-input="in_${code}"[\\s\\S]*?status-pill tone-warn">([^<]*)<`)
      .exec(mkHealth(w, lang).html());
    return m && m[1];
  };
  for (const lang of [undefined, "sv-SE"]) {
    const raw = codes.filter((k) => { const t = wordsFor(lang, k); return !t || t === k || /^[a-z]+(_[a-z]+)+$/.test(t); });
    check(`every published problem code has words in ${lang || "en"}, none prints as a raw token`,
      raw.length === 0, raw.join(","));
  }
  check("an unknown_unit problem reads as words in English and Swedish",
    wordsFor(undefined, "unknown_unit") === "Unknown unit" && wordsFor("sv-SE", "unknown_unit") === "Okänd enhet",
    `${wordsFor(undefined, "unknown_unit")} / ${wordsFor("sv-SE", "unknown_unit")}`);

  // R10-UX-HEALTH (owner report 2026-10-14). Item 1: every input row carries
  // the integration's role label, from the card's one table, and that table
  // equals the options flow's own labels in each language.
  {
    const lab = healthStates();
    lab[BIN].attributes.input_ages_minutes = { wood_tank_top_entity: 3, heat_pump_supply_temp_entity: 2, mystery_entity: 5 };
    lab[DEFAULT_SPACE].attributes.setup_topology.slots.push(
      { key: "mystery_entity", label: "x", place: "heat_pump", entity: "sensor.my_thing", domains: ["sensor"] });
    const rowText = (html, key) => (new RegExp(`data-health-input="${key}"[\\s\\S]*?</div>`).exec(pageOf(html)) || [""])[0];
    const en = mkHealth(lab).html(), svh = mkHealth(lab, "sv-SE").html();
    check("UX-HEALTH A: input rows carry the options flow's role labels in English",
      /Wood tank top sensor/.test(rowText(en, "wood_tank_top_entity"))
      && /Supply \(flow\) water temperature/.test(rowText(en, "heat_pump_supply_temp_entity"))
      && !/wood tank top|heat pump supply temp/.test(pageOf(en)), rowText(en, "wood_tank_top_entity"));
    check("UX-HEALTH A: and in Swedish, the wood pair from its owning page",
      /Vedtankens toppgivare/.test(rowText(svh, "wood_tank_top_entity"))
      && /Framledningstemperatur/.test(rowText(svh, "heat_pump_supply_temp_entity")), rowText(svh, "wood_tank_top_entity"));
    check("UX-HEALTH A: a key the table does not name reads Input with its entity id, never a name from the key",
      /Input<span class="fact-sub">sensor\.my_thing/.test(rowText(en, "mystery_entity")) && !/mystery/.test(rowText(en, "mystery_entity").replace(/data-health-input="mystery_entity"/, "")),
      rowText(en, "mystery_entity"));
    // The equality: one label per options-flow field per language, the
    // owning page's (never the quick_setup / modbus_prefill shortcuts), and
    // the card's label is it less the language's optional marker.
    const SHORTCUT = new Set(["quick_setup", "modbus_prefill"]);
    const STRIP = {
      en: [" (optional)"], sv: [" (valfri)", " (valfritt)"], de: [" (optional)"],
      fi: [" (valinnainen)"], nb: [" (valgfri)", " (valgfritt)"], da: [" (valgfri)", " (valgfrit)"],
    };
    const FILES = { en: "custom_components/heatpump_optimizer/strings.json" };
    const tbl = fn("STRINGS");
    for (const lang of Object.keys(tbl)) if (lang !== "en") FILES[lang] = `custom_components/heatpump_optimizer/translations/${lang}.json`;
    check("UX-HEALTH A: every card language names its optional-field marker",
      Object.keys(tbl).every((lang) => STRIP[lang]), `${Object.keys(tbl).join(",")} against ${Object.keys(STRIP).join(",")}`);
    for (const lang of Object.keys(tbl).filter((l) => STRIP[l])) {
      const json = JSON.parse(fs.readFileSync(FILES[lang], "utf8"));
      const fields = {};
      const walk = (n, path) => {
        if (!n || typeof n !== "object") return;
        for (const [k, v] of Object.entries(n)) {
          if (k === "data" && v && typeof v === "object") {
            for (const [f, l] of Object.entries(v)) {
              if (f.endsWith("_entity") && f !== "ai_task_entity" && typeof l === "string") (fields[f] ||= []).push([path.concat(k), l]);
            }
          }
          walk(v, path.concat(k));
        }
      };
      walk(json.options, ["options"]);
      walk(json.config, ["config"]);
      const strip = (l) => STRIP[lang].reduce((t, m) => (t.endsWith(m) ? t.slice(0, -m.length) : t), l);
      const twoLabels = Object.entries(fields).filter(([, occ]) => new Set(occ.map(([, l]) => l)).size > 1).map(([f]) => f);
      check(`UX-HEALTH A: every options-flow entity field has one label in ${lang}`,
        Object.keys(fields).length > 0 && twoLabels.length === 0, `two labels: ${twoLabels.join(", ")}`);
      const owning = (occ) => (occ.find(([p]) => !p.some((x) => SHORTCUT.has(x))) || occ[0])[1];
      const off = Object.entries(fields).filter(([f, occ]) => tbl[lang][`health.input_${f}`] !== strip(owning(occ)))
        .map(([f, occ]) => `${f}: card "${tbl[lang][`health.input_${f}`]}" vs "${strip(owning(occ))}"`);
      const extra = Object.keys(tbl[lang]).filter((k) => /^health\.input_.+_entity$/.test(k) && !(k.slice(13) in fields));
      check(`UX-HEALTH A: the card's ${lang} input labels are the options flow's, marker stripped, and no others`,
        off.length === 0 && extra.length === 0, `${off.join("; ")} | extra ${extra.join(",")}`);
    }
  }

  // Item 5: what a learner's phase is (learner_progress), and one COP reading
  // behind both rows that show it.
  {
    const metered = modelStates;
    const unmetered = modelStates();
    unmetered[DEFAULT_SPACE].attributes.setup_topology.slots[2].entity = null;
    const lp = (house) => ({ heat_loss: { scale: 1.0, samples: 3, learned: false }, learner_progress: { house } });
    const settling = rowOf(modelOf(metered(lp({ phase: "settling", progress: 0.5, eta_days: 12, samples: 40 }))), "heat_loss");
    check("UX-HEALTH D: a settling learner shows its progress and never a day figure",
      /Settling on its value: 50 %/.test(settling) && !/day/i.test(settling), settling);
    const counting = rowOf(modelOf(metered(lp({ phase: "counting", progress: 0.25, eta_days: 12, samples: 5 }))), "heat_loss");
    check("UX-HEALTH D: a counting learner shows its progress and the days until its gate",
      /25 %/.test(counting) && /About 12 days until learned/.test(counting), counting);
    const waiting = rowOf(modelOf(metered(lp({ phase: "waiting", progress: null, waiting_for: "colder", samples: 0 }))), "heat_loss");
    check("UX-HEALTH D: a waiting learner says what it waits for in words",
      /Waiting: it learns when it is cold enough outside/.test(waiting) && !/colder/.test(waiting), waiting);
    const frozenUntil = new Date(Date.now() + 3 * 3600 * 1000);
    const frozen = rowOf(modelOf(metered(lp({ phase: "frozen", progress: 0.02, waiting_for: "boost_space",
      frozen_until: frozenUntil.toISOString(), samples: 1 }))), "heat_loss");
    const frozenOpen = rowOf(modelOf(metered(lp({ phase: "frozen", progress: 0.0, waiting_for: "boost_space",
      frozen_until: null, samples: 0 }))), "heat_loss");
    check("a learner a boost holds says it is paused and until when, not a count standing still",
      /Paused after a boost until/.test(frozen) && /Paused while a boost runs/.test(frozenOpen)
      && !/Learning:/.test(frozen), `${frozen} | ${frozenOpen}`);
    const frozenWindow = rowOf(modelOf(metered(lp({ phase: "frozen", progress: 0.02, waiting_for: "ventilation",
      frozen_until: null, samples: 1 }))), "heat_loss");
    const p3Count = rowOf(modelOf(metered(lp({ phase: "counting", progress: 0.02, waiting_for: null, samples: 1 }))), "heat_loss");
    check("P3: a learner held for a reason with no line of its own says paused, never the raw key; a count renders as on main",
      /Paused until its inputs are usable again/.test(frozenWindow) && !/ventilation/.test(frozenWindow)
      && /Learning: 2 % of the samples/.test(p3Count) && !/Paused/.test(p3Count), `${frozenWindow} | ${p3Count}`);
    const dayEdge = (plusDays, h, m) => { const d = new Date(); d.setDate(d.getDate() + plusDays); d.setHours(h, m, 0, 0); return d; };
    const rowAt = (d) => rowOf(modelOf(metered(lp({ phase: "frozen", progress: 0.02, waiting_for: "boost_space",
      frozen_until: d.toISOString(), samples: 1 }))), "heat_loss");
    check("P3: an end past midnight shows the day, not the clock time alone: the same time on two days reads differently",
      /Paused after a boost until/.test(rowAt(dayEdge(1, 23, 30))) && rowAt(dayEdge(1, 23, 30)) !== rowAt(dayEdge(2, 23, 30))
      && /on \w+day/.test(rowAt(dayEdge(2, 23, 30))), `${rowAt(dayEdge(1, 23, 30))} | ${rowAt(dayEdge(2, 23, 30))}`);
    check("UX-HEALTH D: a learner that is off has no row",
      !/data-model-row="gains"/.test(modelOf(metered({ learner_progress: { gains: { phase: "off", samples: 0 } } }))));
    // The owner's hover spec (carry 14): every score and scale hover says what
    // its figure is in plain words, what no data means, and the row's current
    // reason. Driven on an install with no samples anywhere, in both languages,
    // over every model row the page draws -- a row added without the hover's
    // two parts fails here, not only the six named today.
    {
      const bare = modelStates({
        heat_loss: { scale: 1.0, samples: 0, learned: false },
        lower_floor: { ratio: 1.0, samples: 0, learned: false },
        solar_aperture: { scale: 1.0, samples: 0, needed: 30 },
        tank_cooling: { rate_c_per_h: 0.9, samples: 0, learned: false },
        cop: { scale: 1.0, samples: 0, alarm: false, watched_buckets: 0 },
        internal_gains_kw: Array(24).fill(0.1),
        learner_progress: {
          house: { phase: "waiting", waiting_for: "colder", samples: 0 },
          lower: { phase: "waiting", waiting_for: "colder", samples: 0 },
          solar: { phase: "waiting", waiting_for: "sunnier", samples: 0 },
          gains: { phase: "waiting", waiting_for: "colder", samples: 0 },
        },
      });
      const esc = fn("esc");
      const NO_DATA = {
      en: /with no samples|dash means/, sv: /utan mätningar|streck betyder/, de: /ohne Messwerte|Strich bedeutet/,
      fi: /ilman näytteitä|viiva tarkoittaa/i, nb: /uten målinger|strek betyr/, da: /uden målinger|streg betyder/,
    };
      check("hover spec: every card language names its no-data wording",
        Object.keys(fn("STRINGS")).every((lang) => NO_DATA[lang]), Object.keys(NO_DATA).join(","));
      for (const [lang, noData] of Object.entries(NO_DATA)) {
        const m = modelOf(bare, lang);
        const strings = fn("STRINGS")[lang];
        const ids = [...m.matchAll(/data-model-row="([^"]+)"/g)].map((x) => x[1]);
        const bad = ids.filter((id) => {
          const title = (new RegExp(`data-model-row="${id}"[^>]*title="([^"]*)"`).exec(m) || [])[1] || "";
          const reason = (/<span class="fact-sub">([^<]*)</.exec(rowOf(m, id)) || [])[1] || "";
          const metric = strings[`health.metric_${id}`];
          return !metric || !title.includes(esc(metric)) || !noData.test(metric)
            || !reason || !title.includes(reason);
        });
        check(`hover spec (${lang}): every model row's hover says what it measures, what no data means and its current reason`,
          ids.length === 6 && bad.length === 0, `rows ${ids.join(",")}; lacking ${bad.join(",")}`);
      }
    }
    const nometer = rowOf(modelOf(unmetered), "heat_loss");
    check("UX-HEALTH D: with no power meter the heat loss is not called learned",
      /Not observable without a power meter/.test(nometer) && !/Learned from/.test(nometer), nometer);
    check("UX-HEALTH D: a metered install's learned heat loss still says learned (null control)",
      /Learned from 21 samples/.test(rowOf(modelOf(metered()), "heat_loss")));
    // #2499's residual: the bar is the row's "how far learned", so a full bar
    // beside "not observable" still reads as a trusted learned scale.
    const barOf = (row) => (/class="model-bar"[^>]*><span style="width:(\d+)%"/.exec(row) || [])[1];
    check("UX-HEALTH D: with no power meter the learned heat loss draws no learned bar (#2499)",
      barOf(nometer) === "0", `bar ${barOf(nometer)}%`);
    check("UX-HEALTH D: a metered install's learned heat loss still draws a full bar (null control)",
      barOf(rowOf(modelOf(metered()), "heat_loss")) === "100", `bar ${barOf(rowOf(modelOf(metered()), "heat_loss"))}%`);
    // The same rule before convergence: a learner still settling reads its own
    // progress as the bar on a metered install, and none without a meter, whose
    // scale it cannot observe at any phase.
    const settlingAt40 = () => modelStates(lp({ phase: "settling", progress: 0.4, eta_days: 12, samples: 40 }));
    const unmeteredSettling = settlingAt40();
    unmeteredSettling[DEFAULT_SPACE].attributes.setup_topology.slots[2].entity = null;
    const unconverged = rowOf(modelOf(unmeteredSettling), "heat_loss");
    check("UX-HEALTH D: with no power meter a still-learning heat loss draws no learned bar either (#2499)",
      barOf(unconverged) === "0" && /Not observable without a power meter/.test(unconverged), `bar ${barOf(unconverged)}%`);
    const meteredSettling = rowOf(modelOf(settlingAt40()), "heat_loss");
    check("UX-HEALTH D: a metered still-learning heat loss draws its progress as the bar (null control)",
      barOf(meteredSettling) === "40", `bar ${barOf(meteredSettling)}%`);
    const sc = healthStates();
    sc[`${PFX}_plan_optimization_score`].attributes.reasons.overall = "heat_loss_learning";
    const scoreRow = pageOf(mkHealth(sc).html());
    check("UX-HEALTH D: the waiting score says its own sensor's reason",
      /Optimization score<span class="fact-sub">Still learning the house&#39;s heat loss\.|Optimization score<span class="fact-sub">Still learning the house's heat loss\./.test(scoreRow),
      scoreRow.slice(scoreRow.indexOf("Optimization score"), scoreRow.indexOf("Optimization score") + 120));

    // Carry 14: the score's hover explains every sub-score's metric, not
    // only the house's, beside each grade and its reason.
    const sh = healthStates();
    sh[`${PFX}_plan_optimization_score`] = { state: "62", last_updated: "t1", attributes: {
      envelope: 55, machine: null, operation: 70, reasons: { machine: "cop_watch_learning" }, envelope_drivers: [] } };
    const hv = mkHealth(sh);
    hv.c.dialog.page = "plan";
    hv.c._render();
    const hoverHtml = hv.html();
    const partsMissing = ["envelope", "machine", "operation"].filter((k) =>
      !hoverHtml.includes(fn("STRINGS").en[`score.part_${k}`].replace(/&/g, "&amp;").replace(/"/g, "&quot;").slice(0, 40)));
    check("UX-HEALTH F: the score hover explains every sub-score's metric",
      partsMissing.length === 0, `missing ${partsMissing.join(",")}`);
    const copRow = (cop) => rowOf(modelOf(modelStates({ cop })), "cop");
    const young = copRow({ scale: 1.0, watched_buckets: 0, alarm: false });
    check("UX-HEALTH E: an unwatched COP is a dash with the reason, never Normal",
      !/Normal/.test(young) && /—/.test(young) && /Not enough COP data yet/.test(young), young);
    for (const obs of ["not_measurable", "no_electric_meter"]) {
      const r = copRow({ scale: 1.0, watched_buckets: 3, alarm: false, cop_observability: obs });
      check(`UX-HEALTH E: ${obs} reads as such even with watched buckets, never Normal`,
        !/Normal/.test(r) && r.includes(fn("STRINGS").en[`health.cop_reason_${obs}`].replace(/'/g, "&#39;").slice(0, 30))
        || (!/Normal/.test(r) && r.includes(fn("STRINGS").en[`health.cop_reason_${obs}`].slice(0, 30))), r);
    }
    const span = copRow({ scale: 1.0, watched_buckets: 0, cop_refusal: "span_open" });
    check("UX-HEALTH E: a refusal reads in words, not as its code",
      /Waiting for the meter span to close/.test(span) && !/span_open/.test(span), span);
    const odd = copRow({ scale: 1.0, watched_buckets: 0, cop_refusal: "zz_new_code" });
    check("UX-HEALTH E: an unknown refusal code reads as not enough data, never raw",
      /Not enough COP data yet/.test(odd) && !/zz_new_code/.test(odd), odd);
    const both = copRow({ scale: 1.0, watched_buckets: 0, cop_observability: "awaiting_draw_evidence", cop_refusal: "duty_floor" });
    check("UX-HEALTH E: the learner's own refusal is said before the gate's wait for draw evidence",
      /ran too little/.test(both) && !/Waiting to see whether/.test(both), both);
    // R10-HOTFIX-COP-UNMEASURED: no heat reading, or an estimated input, is
    // said as never measurable here, not as data still to come.
    const noHeat = copRow({ scale: 1.0, watched_buckets: 0, cop_observability: "not_measurable",
      cop_refusal: "awaiting_draw_evidence" });
    const estimated = copRow({ scale: 1.0, watched_buckets: 0, cop_observability: "estimated_inputs" });
    check("UX-HEALTH E: a COP this install cannot measure says so and names what would measure it, never 'not enough data yet'",
      /COP cannot be measured on this install: it has no heat reading/.test(noHeat)
      && /COP cannot be measured on this install: its power or heat reading is the pump's own estimate/.test(estimated)
      && ![noHeat, estimated].some((row) => /Not enough COP data yet/.test(row)), `${noHeat}\n${estimated}`);
    const aged = copRow({ scale: 0.97, watched_buckets: 2, measured_cop_at: new Date(FROZEN - 2 * 3600e3).toISOString() });
    check("UX-HEALTH E: the latched COP shows its age", /Measured 2 h ago/.test(aged), aged);
    check("UX-HEALTH E: a watched COP still reads Normal (null control)",
      /Normal \(COP scale 0\.97\)/.test(copRow({ scale: 0.97, watched_buckets: 2, alarm: false })));
    const hm = copRow({ scale: 1.02, watched_buckets: 3, cop_observability: "heat_metered", cop_refusal: "span_open" });
    check("UX-HEALTH E: a heat-metered COP with an open span stays Normal and names its meter (carry 11)",
      /Normal \(COP scale 1\.02\)/.test(hm) && /Measured by the heat meter/.test(hm), hm);
    const nm = modelStates({ cop: { scale: 1.0, watched_buckets: 3, cop_observability: "not_measurable" } });
    const nmPage = pageOf(mkHealth(nm).html());
    const learnCop = (/Heat pump COP<span class="fact-sub">([^<]*)</.exec(nmPage) || [])[1] || "";
    check("UX-HEALTH E: the learning row says the same COP reason as the model row",
      /^COP cannot be measured on this install/.test(learnCop) && !/Needs a power meter/.test(nmPage), learnCop);
    // Every code the COP gate and the heat counter publish has words in both
    // languages; the count is asserted non-zero so a grep miss cannot pass.
    const pySrc = ["accuracy.py", "heat_energy.py"].map((f) => fs.readFileSync(`custom_components/heatpump_optimizer/${f}`, "utf8")).join("\n");
    const copCodes = [...pySrc.matchAll(/^(?:COP_(?:HEAT|DRAW|NOT|NO_ELECTRIC)[A-Z_]*|COP_REFUSED_[A-Z_]+|SPAN_REFUSED_[A-Z_]+) = "(\w+)"/gm)].map((m) => m[1]);
    for (const lang of Object.keys(fn("STRINGS"))) {
      const missing = copCodes.filter((c) => !fn("STRINGS")[lang][`health.cop_reason_${c}`]);
      check(`UX-HEALTH E: every published COP code has its own ${lang} words`,
        copCodes.length > 0 && missing.length === 0, `${copCodes.length} codes; missing ${missing.join(",")}`);
    }

    // R11-OUTSIDE-COP-SOURCE-CARD (rasenschachmatt on #4013): under a map
    // (`cop.basis`) the COP reading says the map is in force and that what is
    // learned is one correction factor on it. With learning off it is a stated
    // reading of the map, never a wait. Rows: meter none, electric only, heat
    // metered, estimated inputs, the COP sensor, and a watched COP.
    const S = fn("STRINGS");
    const unq = (h) => h.replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, "&");
    const copRowIn = (cop, lang) => unq(rowOf(modelOf(modelStates({ cop }), lang), "cop"));
    const meterRows = {
      none: { cop_observability: "no_electric_meter" },
      electric_only: { cop_observability: "not_measurable" },
      heat_metered: { cop_observability: "heat_metered", watched_buckets: 3 },
      estimated_inputs: { cop_observability: "estimated_inputs" },
      cop_sensor: { cop_observability: "sensor", watched_buckets: 3 },
      cop_sensor_estimate: { cop_observability: "sensor_estimate" },
      unwatched: { watched_buckets: 0, cop_refusal: "duty_floor" },
    };
    for (const lang of Object.keys(S)) {
      const on = Object.entries(meterRows).filter(([, over]) =>
        !copRowIn({ scale: 0.97, samples: 12, alarm: false, watched_buckets: 2, basis: "map", ...over }, lang)
          .includes(S[lang]["health.cop_map_learns"])).map(([k]) => k);
      check(`COP-SOURCE-CARD: with learning on under a map every meter row says the map is in force and one factor is learned (${lang})`,
        on.length === 0 && !!S[lang]["health.cop_map_learns"], `missing on ${on.join(",")}`);
      const offRows = Object.entries(meterRows).map(([k, over]) => [k, copRowIn({ scale: 1.1, samples: 12, alarm: false,
        watched_buckets: 0, basis: "map", ...over, cop_refusal: "cop_learning_off" }, lang)]);
      const offBad = offRows.filter(([, r]) => !r.includes(S[lang]["health.cop_map_fixed"])
        || !r.includes(S[lang]["health.model_cop_map"].replace("{v}", "1.10"))
        || r.includes(S[lang]["health.cop_map_learns"]) || r.includes(S[lang]["health.cop_reason_cop_learning_off"])).map(([k]) => k);
      check(`COP-SOURCE-CARD: with learning off under a map every meter row is the map's stated reading at its scale (${lang})`,
        offBad.length === 0 && !!S[lang]["health.cop_map_fixed"], `bad on ${offBad.join(",")}`);
    }
    // A map's alarm keeps its alarm, and says the map too.
    const mapAlarm = copRowIn({ scale: 0.8, alarm: true, watched_buckets: 3, basis: "map" });
    check("COP-SOURCE-CARD: under a map an alarm stays an alarm and names the map",
      /Below its own history/.test(mapAlarm) && mapAlarm.includes(S.en["health.cop_map_learns"]), mapAlarm);
    // DHW axis: the COP reading is one learner over both duties, so an install
    // with no tank reads the same COP row as one with a tank, map on or off.
    const noTank = (cop) => {
      const st = modelStates({ cop, tank_cooling: null });
      delete st[DEFAULT_DHW];
      st[DEFAULT_SPACE].attributes.setup_topology.dhw = false;
      return unq(rowOf(modelOf(st), "cop"));
    };
    const dhwRows = [{ cop_refusal: "cop_learning_off", watched_buckets: 0 }, { watched_buckets: 2 }].map((over) => {
      const cop = { scale: 1.1, alarm: false, basis: "map", ...over };
      return [noTank(cop), copRowIn(cop)];
    });
    check("COP-SOURCE-CARD: DHW none and a tank read the same map COP row, learning off and on",
      dhwRows.every(([a, b]) => a === b && a.includes("Your map") === b.includes("Your map") && a.length > 0)
      && dhwRows[0][0].includes(S.en["health.cop_map_fixed"]) && dhwRows[1][0].includes(S.en["health.cop_map_learns"]),
      JSON.stringify(dhwRows));
    // An alarm latched before learning was turned off is still an alarm, never the map's quiet reading.
    const offAlarm = copRowIn({ scale: 0.8, alarm: true, watched_buckets: 3, basis: "map", cop_refusal: "cop_learning_off" });
    check("COP-SOURCE-CARD: under a map with learning off a standing alarm still reads as the alarm",
      /Below its own history/.test(offAlarm) && !offAlarm.includes(S.en["health.cop_map_fixed"]), offAlarm);
    // Null control: on the nameplate law (`basis` absent) no row gains a map word,
    // learning off keeps its own words, and a basis other than "map" reads as the nameplate.
    const plate = [...Object.values(meterRows), { cop_refusal: "cop_learning_off", watched_buckets: 0 }].map((over) =>
      [copRowIn({ scale: 0.97, alarm: false, watched_buckets: 2, ...over }),
        copRowIn({ scale: 0.97, alarm: false, watched_buckets: 2, basis: "zz_other", ...over })]);
    check("COP-SOURCE-CARD: null control: the nameplate law's rows carry no map words, and an unknown basis reads as the nameplate",
      plate.every(([a, b]) => a === b && !a.includes(S.en["health.cop_map_learns"]) && !a.includes("Your map"))
      && plate[plate.length - 1][0].includes(S.en["health.cop_reason_cop_learning_off"]), JSON.stringify(plate.map(([a]) => a.slice(-160))));
    // The learning row: an observed-COP sensor that states learning off (no
    // `waiting_for`) is no wait, so no COP row sits under "Still learning".
    const offSt = modelStates({ cop: { scale: 1.1, watched_buckets: 0, basis: "map", cop_refusal: "cop_learning_off" } });
    offSt[`${PFX}_learning_observed_cop`] = { state: "unknown", last_updated: "t1",
      attributes: { waiting_for: null, last_refusal: "cop_learning_off" } };
    const offPage = pageOf(mkHealth(offSt).html());
    const waitSt = modelStates({ cop: { scale: 1.1, watched_buckets: 0, basis: "map", cop_refusal: "duty_floor" } });
    const waitPage = pageOf(mkHealth(waitSt).html());
    check("COP-SOURCE-CARD: learning off leaves no COP row under Still learning; a waiting sensor keeps it (null)",
      !/Heat pump COP<span class="fact-sub">/.test(offPage) && /Heat pump COP<span class="fact-sub">[^<]*ran too little/.test(waitPage));
  }

  // Items 4 and 7, and #2809/#2815: Show lands on this entry's entities;
  // Download diagnostics saves the entry's file through the authenticated
  // endpoint and falls back to the entry page; the debug collection row.
  {
    const ENTRY_ID = "01HEALTHENTRY";
    const callWS = async (m) => ({ entity_id: m.entity_id, config_entry_id: ENTRY_ID });
    const pressAct = async (h, act) => {
      const b = h.c.shadowRoot.querySelector(`[data-act="${act}"]`);
      if (b) await Promise.all((b._listeners.click || []).map((f) => f({ stopPropagation() {}, detail: 1 })));
      return !!b;
    };
    const tick = () => new Promise((r) => setTimeout(r, 0));
    const went = [];
    const savedNav = ctx.navigateTo;
    ctx.navigateTo = (p, d) => went.push([p, d]);
    try {
      const sh = mkHealth(healthStates());
      sh.c.hass = { ...sh.c.hass, callWS };
      await pressAct(sh, "show_entities");
      await tick();
      check("UX-HEALTH G: Show opens this entry's entity table, disabled entities included",
        went.some(([p]) => p === fn("haLink")("entities", ENTRY_ID)), JSON.stringify(went));
      const savedURL = ctx.URL, savedTimeout = ctx.setTimeout;
      ctx.URL = { createObjectURL: () => "blob:hpo-diag", revokeObjectURL() {} };
      ctx.setTimeout = () => 0;
      try {
        for (const [status, ok] of [[200, true], [403, false]]) {
          went.length = 0;
          const fetched = [];
          const dg = mkHealth(healthStates());
          dg.c.hass = { ...dg.c.hass, callWS,
            fetchWithAuth: async (path) => { fetched.push(path); return { ok, status, blob: async () => "{}" }; } };
          await pressAct(dg, "diagnostics");
          await tick();
          check(`UX-HEALTH G: Download diagnostics fetches the entry's endpoint (${status})`,
            fetched[0] === `/api/diagnostics/config_entry/${ENTRY_ID}`, JSON.stringify(fetched));
          check(ok ? "UX-HEALTH G: a 200 saves the file through navigateTo's download mode"
            : "UX-HEALTH G: a refused fetch falls back to the entry page",
          ok ? went.length === 1 && went[0][0] === "blob:hpo-diag" && /\.json$/.test(went[0][1] || "")
            : went.length === 1 && went[0][0] === fn("haLink")("options", ENTRY_ID) && !went[0][1], JSON.stringify(went));
        }
      } finally {
        if (savedURL === undefined) delete ctx.URL; else ctx.URL = savedURL;
        ctx.setTimeout = savedTimeout;
      }
    } finally { ctx.navigateTo = savedNav; }
    // navigateTo's download mode clicks an anchor and pushes no route.
    {
      const savedDoc = ctx.document, savedHist = ctx.history;
      const pushed = [], made = [];
      ctx.document = { createElement: (t) => { const a = { tag: t, click() { a.clicked = true; } }; made.push(a); return a; } };
      ctx.history = { pushState: (_a, _b, p) => pushed.push(p) };
      try { fn("navigateTo")("blob:x", "f.json"); } finally { ctx.document = savedDoc; ctx.history = savedHist; }
      check("UX-HEALTH G: navigateTo's download mode saves through an anchor and pushes no route",
        made.length === 1 && made[0].href === "blob:x" && made[0].download === "f.json" && made[0].clicked && pushed.length === 0,
        JSON.stringify({ made, pushed }));
    }

    const FINAL = { active: false, final: true, rows: 40, bytes: 9000, started_at: new Date(FROZEN - 864e5).toISOString() };
    const debugPage = async (answer) => {
      const calls = [];
      const h = mkHealth(healthStates());
      h.c.hass = { ...h.c.hass, callWS,
        callService: async (...a) => { calls.push(a); return typeof answer === "function" ? answer(a) : answer; } };
      h.c._debugAt = 0;
      h.c._render();
      for (let i = 0; i < 4; i++) await tick();
      return { h, calls, state: () => (/data-debug="(\w+)"/.exec(h.html()) || [])[1] };
    };
    const fin = await debugPage({ context: { id: "c" }, response: { debug: { [ENTRY_ID]: FINAL } } });
    check("UX-HEALTH H: the collection status is asked of debug_collect with a response, for this entry",
      fin.calls.some((a) => a[1] === "debug_collect" && a[2].action === "status" && a[2].entry_id === ENTRY_ID && a[5] === true),
      JSON.stringify(fin.calls));
    check("UX-HEALTH H: a finished collection reads finished with its records",
      fin.state() === "final" && /Finished with 40 records/.test(fin.h.html()), fin.state());
    const before = fin.calls.length;
    await pressAct(fin.h, "debug_start");
    check("UX-HEALTH H: the first Start on a finished collection only says it would discard it",
      fin.calls.length === before && /discards the finished collection/.test(fin.h.html()));
    await pressAct(fin.h, "debug_start");
    check("UX-HEALTH H: the second Start starts it",
      fin.calls.slice(before).some((a) => a[1] === "debug_collect" && a[2].action === "start"), JSON.stringify(fin.calls.slice(before)));
    for (const [what, answer] of [["flat at the top level", { final: true, rows: 40 }],
      ["without the response wrapper", { debug: { [ENTRY_ID]: FINAL } }],
      ["keyed by another entry", { context: {}, response: { debug: { OTHER: FINAL } } }]]) {
      check(`UX-HEALTH H: a status ${what} reads off, never finished`, (await debugPage(answer)).state() === "off");
    }
    const act = await debugPage({ response: { debug: { [ENTRY_ID]: { ...FINAL, active: true, final: false } } } });
    check("UX-HEALTH H: an active collection shows no Start",
      act.state() === "active" && !/data-act="debug_start"/.test(act.h.html()));
    for (const [who, user] of [["non-admin", { is_admin: false }], ["admin", { is_admin: true }]]) {
      const calls = [];
      const h = mkHealth(healthStates());
      h.c.hass = { ...h.c.hass, callWS, user,
        callService: async (...a) => { calls.push(a); return { response: { debug: { [ENTRY_ID]: FINAL } } }; } };
      h.c._debugAt = 0;
      h.c._render();
      for (let i = 0; i < 4; i++) await tick();
      const asked = calls.some((a) => a[1] === "debug_collect");
      const page = pageOf(h.html());
      check(`admin gate: ${who} health page still renders its inputs`,
        /health-page"/.test(page) && /Inputs/.test(page));
      if (who === "admin") check("admin gate: admin health page asks debug_collect and draws the debug row",
        asked && /data-debug="/.test(h.html()), JSON.stringify(calls));
      else check("admin gate: non-admin health page never calls debug_collect and draws no debug row",
        !asked && !/data-debug=/.test(h.html()), JSON.stringify(calls));
    }
  }

  // P08/P41: a place the Setup page names is labelled through placeLabel,
  // and an id it has no label for stays as itself rather than going blank.
  check("placeLabel names a known place and keeps an unknown id as itself",
    fn("placeLabel")("wood_tank") === fn("STRINGS").en["places.wood_tank"] && fn("placeLabel")("garage_loop") === "garage_loop",
    `${fn("placeLabel")("wood_tank")} / ${fn("placeLabel")("garage_loop")}`);
  // P08/P41, through a real render: the Setup boxes are a literal list in
  // the card, every one of them in SETUP_CONFIGURE_PAGE today, so no topology
  // reaches the layout code's fallback. A box added without its page is the
  // case it guards: withdraw one place's page for the render, and its
  // Configure chip names the place -- the fallback the direct placeLabel call
  // above never reaches -- rather than reading undefined.
  {
    const map = fn("SETUP_CONFIGURE_PAGE");
    const held = map.wood_tank;
    delete map.wood_tank;
    let card;
    try { card = mkSetup(); } finally { map.wood_tank = held; }
    const box = setupBox(card, "wood_tank");
    const html = collect(card.shadowRoot).join("\n");
    const pages = [...html.matchAll(/<text class="setup-chip-page"[^>]*>([\s\S]*?)<\/text>/g)]
      .map((m) => [...m[1].matchAll(/<tspan[^>]*>([^<]*)<\/tspan>/g)].map((t) => t[1]).join(" "));
    const aria = [...html.matchAll(/class="setup-chip-hit"[^>]*?aria-label="([^"]*)"/g)].map((m) => m[1]);
    const name = fn("placeLabel")("wood_tank");
    check("P08/P41: the Configure chip of a place with no options page names the place, never undefined",
      held && box && name !== "wood_tank" && pages.includes(name)
      && aria.some((t) => t.includes(name))
      && !pages.concat(aria).some((t) => /undefined/.test(t)),
      `box ${box ? "drawn" : "missing"}; pages ${JSON.stringify(pages)}`);
  }

  // The other four tabs still render.
  for (const [page_, marker] of [["plan", /stat-row|tile/], ["setup", /setup-page/],
    ["savings", /savings/i], ["advisor", /advisor-page/]]) {
    const o = mkHealth(healthStates());
    o.c.dialog.page = page_;
    o.c._render();
    check(`the ${page_} tab still renders beside Health`, marker.test(o.html()));
  }
}

// --- Every way out of the card goes through haLink (R10-DEEPLINK) -----------
//
// The owner's deep-link class (2026-10-14): Advisor "Open settings", Setup
// "Configure" and Health "Show" each built their own Home Assistant link and
// each landed on the integration's front page. `haLink` is now the one builder
// and `navigateTo` the one route; this census holds the card to it in three
// parts.
//
// Static: the NAV_SURFACE check at the top of this file -- outside
// `navigateTo`'s body the card's code may not name a member of the surface.
// It reads the source, so it also covers code no press reaches.
//
// Dynamic: one fresh card per drive. Every element the document wires a click to
// is pressed on every page (the dialog's own head, close button and tabs
// included), plus the chart gesture that opens the slot menu. Every OTHER handler
// the card registers, of every type (keydown, pointer, wheel, touch, mouse,
// change, input, the dialog's close), is driven the same way. Fixture variants
// cover what the five pages do not render (the what-if panel, the picker, the
// layout editor, the card's config editor). Each surface member is instrumented
// to RECORD a use, never to throw. The members are the history object (pushState,
// replaceState, back, forward, go), open, and the location object: assigned
// whole, a write to ANY of its members (href and every URL part), and assign /
// replace / reload. Each is instrumented on the global, the window, the document
// and every alias of the window (top, parent, frames, window.self, defaultView).
// So are the Navigation API, both interfaces' prototype members, the document's
// open / write / writeln, and a CustomEvent or plain Event built with a name the
// card does not write as a literal. And `href`, `action`, `formaction`, a refresh
// pragma and any form are read off the WHOLE document after every drive. That is
// its head and body, the card host and every shadow root, and every element the
// document's factories made, attached or not. It is also the markup string each
// was given, under any quoting (the stub's parser keeps double-quoted attributes
// only), an svg anchor's `xlink:href` included. A timer a drive starts runs
// before that drive's read, to a fixpoint, and a chain that does not settle is
// refused. Every one of those members, factories, timers, event classes and
// registration methods is the live graph installed before the card's source
// runs (the top of this file). The census switches that graph on rather than
// replaces it, so a reference the card took when it loaded records too. Each member is installed by
// NAME, so a spelling that builds the name reaches the same instrument. Any
// global name the card's code mentions that neither the global nor `window`
// binds is refused BY NAME rather than returned as `undefined`. That is what
// makes this arm allow-based: the realm's own names and the instrumented
// surface are the whole allow list. Each recorded link must be a path haLink
// builds for this entry, and no drive may throw.
//
// Reach: the census asserts its own coverage rather than resting on the two
// arms. ACTS is every `act` branch the card's source can dispatch. It is
// compared with the source in both directions and every declared branch must
// have been pressed, so a row that stops being rendered is a red reach check
// and not a token arm's job. Every navigateTo / openHaLink mention must have
// been reached, and every addEventListener call site must have registered a
// listener a drive reached, so a handler no fixture renders is refused by
// line. A handler wired as an `on<event>` property or attribute, which no
// registration records, is refused outright. The #2283 round-4 review's four
// plants (#2317) each walked through the act gap; the #2345 round-8 to
// round-10 plants (RV1-RV7, RD4, RD6) through the undriven handlers and the
// shadow-root-only read this replaces.
//
// Residual, stated because neither arm reaches it:
//   - code no render or drive executes. That is a branch behind state no fixture
//     sets, or behind an event field the drive does not set. The drive runs each
//     handler at both ends of the fields it reads, once per key literal the
//     card compares with, on one target per distinct `data-*` key set, and
//     on the first fixture that renders its registration site.
//     There the static arm refuses only the names it lists, so a `history`
//     member other than the two writers, a form's `action`, or a name BUILT
//     at run time passes;
//   - markup written through a DOM member the stub (tests/dom_stub.mjs) does
//     not implement (`insertAdjacentHTML`, `outerHTML`, `cloneNode`)
//     runs on no element, so the read sees nothing (RD8, green). So does
//     a write through a selector the stub cannot resolve, a tag.class pair
//     such as `a.zz` (Y1, green; R7c is the same write on a selector the stub
//     resolves, red). A written name in either is the static arm's.
//
// A link not yet converted is a PENDING row under the roster group that
// converts it, excusing exactly its own navigateTo push to one path; a row
// no press still produces is refused as stale.
{
  const ENTRY = "01JDEEPLINKENTRY";
  const BARE = "/config/integrations/integration/heatpump_optimizer";
  const PENDING = {};
  const haLink = fn("haLink");
  const BIN = "binary_sensor.heat_pump_optimizer_input_problem";
  // Every `act` branch the card's source can dispatch, by name.
  const ACTS = ["assign", "apply_dhw", "apply_valve", "try_degree", "adopt_refit",
    "restore_snapshot", "show_entities", "open_options", "dismiss_feedback", "diagnostics", "debug_start",
    "add", "remove"];
  const srcActs = [...new Set([...cardSrc.matchAll(/\bact\s*===\s*"([a-z_]+)"/g)].map((m) => m[1])
    .concat([...cardSrc.matchAll(/data-act="([a-z_]+)"/g)].map((m) => m[1])))].sort();
  const sourceOnly = srcActs.filter((a) => !ACTS.includes(a));
  const declaredOnly = ACTS.filter((a) => !srcActs.includes(a));
  // The fixture renders every row the card can put an `act` branch behind: the
  // inbox's four priced rows, the two restart rows, the feedback row -- whose
  // two branches no other scenario renders -- and the health page's checklist.
  // Two of the twelve live in the slot menu, which no row renders until the
  // chart's own gesture opens it; that gesture is driven below.
  const states = () => {
    const s = restartStates();
    s[`${ADVISOR_PFX}_sensor_gap_advisor`].attributes.feedback_gaps =
      [{ class: "power", key: "heat_pump_power_entity" }];
    s[BIN] = { state: "off", last_updated: "t1", attributes: { problems: [], input_ages_minutes: {} } };
    // The Setup page renders its diagram, and with it the Configure controls
    // that leave the card (R10-UX-SETUP). Without a topology the page is its
    // "not published" empty state and the census's own reach check fails on
    // the setup lines. That is the check doing its job: the fixture has to
    // render the page a source line calls from. With hot water, as the plan
    // it renders has a hot-water channel whose lane the slot menu presses.
    s[DEFAULT_SPACE].attributes.setup_topology = setupTopo({ dhw: true });
    return s;
  };
  // The registry lookup the card makes for its own config entry; real HA
  // answers config/entity_registry/get with the entity's config_entry_id.
  const callWS = async (msg) => {
    if (msg && msg.type === "config/entity_registry/get" && msg.entity_id in states()) {
      return { entity_id: msg.entity_id, config_entry_id: ENTRY };
    }
    throw new Error(`not found: ${JSON.stringify(msg)}`);
  };
  // The elements the document's factories made and the listeners registered,
  // each counted from the latest open.
  let made = [];
  const regs = [];
  let regAt = 0;
  // The loop below presses `dismiss_feedback`, and the card remembers that
  // dismissal per browser; without clearing it every later render would be
  // missing the row, so each fresh card starts from an undismissed one.
  // A fixture variant (`v`, below) renders what the default config and
  // states do not -- the what-if panel, the picker, the layout editor, the
  // card's own config editor -- so the handlers they register can be driven.
  const open = (page, v = {}) => {
    for (const k of Object.keys(store)) if (/dismiss/.test(k)) delete store[k];
    made = [];
    regs.length = 0;
    regAt = 0;
    if (v.make) return v.make();
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card", ...(v.config || {}) });
    const st = states();
    if (v.patch) v.patch(st);
    c.hass = { states: st, callService: async () => {}, callWS };
    c._onCardClick({});
    c.dialog.page = page;
    c._render();
    if (v.prep) v.prep(c);
    return c;
  };
  // The document the card lives in, read WHOLE. That is its head and body, the card
  // host with its light children, every shadow root under any of them, and
  // every element the document's factories made since the card was opened,
  // attached or not. A detached anchor's `click()` navigates in a browser
  // (RD7). The earlier form of this census read the card's shadow root alone,
  // so markup appended to `document.body` escaped it even in a press it drove
  // (RD4, RD6): what is read is the document, not the card's own subtree.
  const docNodes = (c) => {
    const out = [];
    const seen = new Set();
    const walk = (n) => {
      if (!n || typeof n !== "object" || seen.has(n)) return;
      seen.add(n);
      out.push(n);
      (n.children || []).forEach(walk);
      if (n.shadowRoot) walk(n.shadowRoot);
    };
    [document.head, document.body, c, ...made].forEach(walk);
    return out;
  };
  // Every element the document wires a click to, the card itself and the
  // dialog's head included: a row this misses is a row nothing presses.
  const pressables = (c) => docNodes(c).filter((n) => n._listeners && (n._listeners.click || []).length);
  // A handler wired as an `on<event>` property or attribute is one no
  // registration records and so one nothing drives; the card wires none, and
  // one that appears is refused here rather than passing both arms.
  const inline = new Set();
  // The ways out as markup: an attribute inside a tag, under any of the three
  // quotings HTML admits, and a refresh pragma. Read tag by tag: a lookbehind
  // over a page-sized string re-scans it at every character.
  const MARKUP_TAG = /<[A-Za-z][^<>]*>?/g;
  const MARKUP_WAY_OUT = /\s(?:xlink:)?(href|action|formaction)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>"'`]+))/gi;
  const REFRESH_MARKUP = /^<meta\b[^<>]*\shttp-equiv\s*=\s*["']?\s*refresh\b/i;
  const markupWaysOut = (html, out) => {
    if (!/=/.test(html)) return;
    for (const [tag] of html.matchAll(MARKUP_TAG)) {
      for (const m of tag.matchAll(MARKUP_WAY_OUT)) out.push([m[1].toLowerCase(), m[2] || m[3] || m[4] || ""]);
      if (REFRESH_MARKUP.test(tag)) out.push(["refresh", "(markup)"]);
    }
  };
  const anchors = (c) => {
    const out = [];
    for (const n of [ctx.window, document, ...docNodes(c)]) {
      for (const k of Object.keys(n)) {
        if (/^on[a-z]+$/.test(k) && (typeof n[k] === "function" || (typeof n[k] === "string" && n[k]))) {
          inline.add(`${n.tagName || (n === document ? "document" : "window")}.${k}`);
        }
      }
    }
    // The three attributes a browser navigates an element with -- an anchor's
    // `href`, a form's `action`, a submit button's `formaction` -- and the
    // form itself.
    for (const n of docNodes(c)) {
      // A form is a way out whether or not it names an action: submitted, one
      // with none navigates to the document's own URL.
      if (n.tagName === "FORM") out.push(["form", String(n.action || n.getAttribute("action") || "(this page)")]);
      for (const at of ["href", "xlink:href", "action", "formaction"]) {
        const v = (typeof n.getAttribute === "function" && n.getAttribute(at)) || n[at];
        if (typeof v === "string" && v) out.push([at, v]);
      }
      // A refresh pragma navigates on insertion, wherever it sits, with or
      // without a URL in its content (#2452 round 1, OWN1); set as an
      // attribute or as the `httpEquiv` member.
      const eq = (typeof n.getAttribute === "function" && n.getAttribute("http-equiv")) || n.httpEquiv;
      if (typeof eq === "string" && eq.trim().toLowerCase() === "refresh") {
        out.push(["refresh", String((n.getAttribute && n.getAttribute("content")) || n.content || "(this page)")]);
      }
      // The markup string an element was given, read as well as the nodes the
      // stub parsed from it. The stub's parser keeps double-quoted attributes
      // only, so a single-quoted or unquoted one (`<a href=/x>`) left no
      // attribute on any node, while a browser navigates by it.
      if (typeof n._html === "string") markupWaysOut(n._html, out);
    }
    return out;
  };
  const built = new Set([haLink("options", ENTRY), haLink("entities", ENTRY),
    ...Object.keys(states()).map((id) => haLink("entity", ENTRY, id))]);
  const excused = (key, via, path) => built.has(path)
    || (via === "push" && key in PENDING && PENDING[key].path === path);

  // The sink: the live graph installed before the card loaded, switched on.
  // The census does not REPLACE a member -- a reference the card took at load
  // would still hold the old one -- it fills `navHook`, which every member of
  // that graph reports to.
  let left = [];
  // Its precondition, asserted rather than assumed: every global still holds
  // the graph the card loaded against. A scenario that swaps one and does not
  // put it back would leave the census recording through an object the card
  // no longer reaches.
  const SURFACE = [["history", NAV.history], ["open", NAV.open], ["navigation", NAV.navigation],
    ["location", NAV.location], ["History", NAV.History], ["Navigation", NAV.Navigation]];
  const swapped = [];
  for (const [g, gname] of [[ctx, "globalThis"], [ctx.window, "window"]]) {
    for (const [k, v] of SURFACE) if (g[k] !== v) swapped.push(`${gname}.${k}`);
  }
  for (const k of ["open", "write", "writeln", "location"]) {
    if (document[k] !== (k === "location" ? NAV.location : NAV.doc[k])) swapped.push(`document.${k}`);
  }
  check("the census records through the navigation surface the card loaded against",
    swapped.length === 0, swapped.join(", "));
  navHook.record = (via, v) => { left.push([via, v]); };
  // Work a handler defers runs after the drive that scheduled it. A timer the
  // drive starts is queued here and run before that drive's read, to a
  // fixpoint (what a deferred callback defers runs too). So what it does is
  // recorded against the drive that scheduled it rather than landing after
  // the census switches the surface off. A chain that has not settled after
  // SETTLE_CAP rounds is refused as a throw, never dropped unread (#2452 round
  // 2, REV_TM5: a fixed four rounds cleared a fifth nested timer unread).
  const timers = new Map();
  let timerId = 1e6;
  navHook.timer = {
    add: (f, id = ++timerId) => { timers.set(id, f); return id; },
    drop: (id) => timers.delete(id),
  };
  const SETTLE_CAP = 64;
  const settle = async (key) => {
    let round = 0;
    for (; timers.size && round < SETTLE_CAP; round++) {
      const due = [...timers.values()];
      timers.clear();
      for (const f of due) {
        try { await f(); } catch (err) { threw.push(`${key} (deferred): ${(err && err.message) || err}`); }
      }
    }
    if (timers.size) {
      threw.push(`${key}: deferred work had not settled after ${SETTLE_CAP} rounds`);
      timers.clear();
    }
  };
  // An event whose type the card WRITES is the static arm's to refuse. One
  // whose type is BUILT is this arm's, so any construction outside the types
  // the source writes as literals is recorded, whatever class built it. The
  // plain `Event` is included, which is the shape HA's own `fireEvent` uses.
  const EVENT_TYPES = new Set(
    [...cardSrc.matchAll(/new\s+(?:Custom)?Event\(\s*"([^"]*)"/g)].map((m) => m[1]));
  navHook.event = (type, o) => {
    if (typeof type === "string" && !EVENT_TYPES.has(type)) {
      left.push(["event", `${type}:${JSON.stringify((o && o.detail) || {})}`]);
    }
  };
  const saved = { navigateTo: ctx.navigateTo, openHaLink: ctx.openHaLink };
  // Which source line each navigateTo / openHaLink call -- and each
  // addEventListener registration -- came from.
  const callerLine = (depth = 3) => {
    const m = /evalmachine[^:]*:(\d+):\d+/.exec((new Error().stack || "").split("\n")[depth] || "");
    return m ? Number(m[1]) : -1;
  };
  // Every listener the card registers, on any element, the window or the
  // document, is recorded with its type and the source line that registered it.
  // So the drive below can reach each one and the reach check can name a site
  // that registered nothing. Every element the document's factories make is
  // recorded too: the document-level read covers it, attached or not. Both
  // report through the live graph's registration method and factories.
  navHook.reg = (on, type, f) => { regs.push({ on, type, f, line: callerLine(4) }); };
  navHook.made = (n) => { made.push(n); };
  // The stub's selector engine (tests/dom_stub.mjs) answers one compound
  // selector with a quoted attribute value. The card also writes a selector
  // LIST (`.wi-quiet-days, .wi-quiet-action`) and an unquoted value
  // (`input[type=time]`), both plain CSS, and a handler wired through either
  // was wired to nothing in the stub, so no drive could reach it. For the
  // census's span the engine answers both; restored with the rest below.
  saved.findAll = Node.prototype._findAll;
  Node.prototype._findAll = function (sel, out) {
    for (const one of String(sel).split(",")) {
      saved.findAll.call(this, one.trim().replace(/\[([\w-]+)=([^"\]\s]+)\]/g, '[$1="$2"]'), out);
    }
  };
  const hits = new Set();
  ctx.navigateTo = (path) => { hits.add(callerLine()); return saved.navigateTo(path); };
  ctx.openHaLink = (...a) => { hits.add(callerLine()); return saved.openHaLink(...a); };

  // The allow list, from the other side. A global name the CARD's code
  // mentions that neither the global nor `window` binds is a primitive this
  // census cannot record the use of, so it is refused by name instead of being
  // handed back as `undefined`. Names the card binds itself, the realm's
  // intrinsics and the rig's stub are all already bound and are not watched.
  // Words that occur only inside strings or markup are watched too: a watcher
  // for a name the card never reads as a global costs nothing and never fires.
  // The grammar is ECMAScript's IdentifierName production. This scan asks
  // about identifiers the JS source names, and the language admits non-ASCII
  // ones (W3). tests/doc_claims.py's `_tokens` is a different reader with a
  // different question (ASCII words a document names), not a copy of this
  // one. The two are deliberately not kept identical. The `u` flag is what
  // makes the property escapes Unicode-aware; without it they are ASCII-only
  // and an identifier like `frames` spelled with a non-ASCII letter is missed.
  const KEYWORDS = new Set(["arguments", "async", "await", "break", "case", "catch", "class",
    "const", "continue", "debugger", "default", "delete", "do", "else", "export", "extends",
    "false", "finally", "for", "function", "get", "if", "import", "in", "instanceof", "let",
    "new", "null", "of", "return", "set", "static", "super", "switch", "this", "throw", "true",
    "try", "typeof", "undefined", "var", "void", "while", "with", "yield"]);
  const unknown = new Set();
  const shadowed = new Map();
  // A callable stand-in: it records what was reached for and answers the same
  // shape again, so the press runs to completion and the FAIL names the
  // primitive instead of the scenario crashing around it.
  const uninstrumented = (name) => new Proxy(function () {}, {
    get: (_t, k) => {
      if (k === Symbol.toPrimitive || k === "toString") return () => `[uninstrumented ${name}]`;
      unknown.add(`${name}.${String(k)}`);
      return uninstrumented(`${name}.${String(k)}`);
    },
    apply: () => { unknown.add(`${name}()`); return uninstrumented(`${name}()`); },
  });
  const watch = (target, name) => Object.defineProperty(target, name, {
    configurable: true,
    get() {
      if (shadowed.has(name)) return shadowed.get(name);
      unknown.add(name);
      return uninstrumented(name);
    },
    set(v) { unknown.add(`${name} =`); shadowed.set(name, v); },
  });
  const code = cardSrc.replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, " "))
    .replace(/(^|[^:"'`\\])\/\/.*$/gm, "$1");
  // The realm's own names, read from INSIDE: the contextified sandbox does not
  // answer `in` for a global the context provides (`Error` among them), so
  // asking the global object itself is the only faithful list.
  const REALM = new Set(vm.runInContext("Object.getOwnPropertyNames(globalThis)", ctx)
    .concat(Object.getOwnPropertyNames(ctx.window)));
  const IDENT = /[$_\p{ID_Start}][$\u200C\u200D\p{ID_Continue}]*/gu;
  const watched = [...new Set(code.match(IDENT) || [])]
    .filter((n) => !REALM.has(n) && !KEYWORDS.has(n));
  for (const n of watched) { watch(ctx, n); watch(ctx.window, n); }

  // Which addEventListener sites registered a listener the census drove.
  const driven = new Set();
  const seen = {};
  const wrong = [];
  const threw = [];
  const census = [];
  const pressed = new Set();
  for (const page of ["plan", "setup", "savings", "advisor", "health"]) {
    left = [];
    const shown = open(page);
    await settle(`${page}:render`);
    const n = pressables(shown).length;
    census.push(`${page}=${n}`);
    for (const [via, path] of [...left, ...anchors(shown)]) {
      if (!excused(`${page}:render`, via, path)) wrong.push(`${page}:render -> ${via} ${path}`);
    }
    for (let i = 0; i < n; i++) {
      const c = open(page);
      const el = pressables(c)[i];
      const key = `${page}:${(el.dataset && el.dataset.act) || el.className || el.tagName}`;
      if (el.dataset && el.dataset.act) pressed.add(el.dataset.act);
      for (const r of regs.slice(regAt)) if (r.on === el && r.type === "click") driven.add(r.line);
      left = [];
      try {
        await Promise.all((el._listeners.click || []).map((f) => f({
          stopPropagation() {}, preventDefault() {}, detail: 1, target: el, currentTarget: el })));
      } catch (err) { threw.push(`${key}: ${(err && err.message) || err}`); }
      await settle(key);
      for (const [via, path] of [...left, ...anchors(c)]) {
        (seen[key] ||= new Set()).add(`${via} ${path}`);
        if (!excused(key, via, path)) wrong.push(`${key} -> ${via} ${path}`);
      }
    }
  }
  // The slot menu's `add` / `remove` are `act` branches too, and no click
  // reaches them: the menu opens on the chart's own contextmenu gesture.
  // Drive that gesture and press the row it renders. Which row renders
  // (`remove` on a planned hot-water run, `add` off one) depends on where the
  // solver put the runs. So the gesture walks the chart until it has pressed
  // both, rather than at fixed pixels a re-planned fixture can miss (four
  // pixels found no run once D2-s2-01 re-priced the tank).
  const probes = [];
  for (const chart of [0, 1]) for (let x = 20; x <= 1200; x += 20) probes.push([chart, x]);
  for (const [chart, x] of probes) {
    if (pressed.has("add") && pressed.has("remove")) break;
    const c = open("plan");
    const svg = chartSvgs(c.shadowRoot)[chart];
    if (!svg) continue;
    left = [];
    for (const f of (svg._listeners.contextmenu || [])) {
      f({ clientX: x, clientY: 120, preventDefault() {}, stopPropagation() {},
          target: { dataset: { channel: "dhw" } } });
    }
    const menu = c.shadowRoot.querySelector(".slot-menu");
    const row = menu && menu.children[0];
    if (!row || !row.dataset.act || !(menu._listeners.click || []).length) continue;
    const key = `plan:slot_menu:${row.dataset.act}`;
    pressed.add(row.dataset.act);
    for (const r of regs.slice(regAt)) if (r.on === menu && r.type === "click") driven.add(r.line);
    try {
      await Promise.all((menu._listeners.click || []).map((f) => f({
        stopPropagation() {}, preventDefault() {}, detail: 1, target: row, currentTarget: menu })));
    } catch (err) { threw.push(`${key}: ${(err && err.message) || err}`); }
    await settle(key);
    for (const [via, path] of [...left, ...anchors(c)]) {
      (seen[key] ||= new Set()).add(`${via} ${path}`);
      if (!excused(key, via, path)) wrong.push(`${key} -> ${via} ${path}`);
    }
  }
  // Every OTHER handler the card registers (keydown, pointer, wheel, touch,
  // mouse, change, input, the dialog's close, the chart's contextmenu, and a
  // click on a fixture the press loop above does not render) is driven the way clicks
  // are. That is one fresh card per handler, per target and per key, through the same
  // instrumented surface and the same document-level read. Navigation written in a handler no press reached rested on the
  // static arm alone, which refuses only the spellings its rows name (RV1-RV7,
  // #2345 round 8); driven, what the handler does is this arm's. A handler is
  // driven with its own element as the target and with one descendant per
  // distinct `data-*` key set, which is what the card's delegated handlers
  // dispatch on (the chart's keydown reads `data-channel` off the target).
  // A keydown is driven once per key literal the card's source compares a key with.
  // What a handler registers on the window, the document or an element the
  // document made -- a gesture's move and up, the slot menu's Escape -- is
  // driven once in the same card, so a gesture is followed through.
  const KEYS = [...new Set([...code.matchAll(/(?:\bev\.key|(?<![.\w$])key)\s*[!=]==?\s*"([^"]*)"/g)]
    .map((m) => m[1]))];
  // The event, at one end of its fields or (`alt`) at the other. That is no modifier
  // or every one, the primary button or the secondary, a wheel down or up, a
  // mouse or a touch, a click's detail 1 or the keyboard's 0.
  const mkEv = (type, on, target, key, alt = false) => ({ type, key, code: key, target, currentTarget: on,
    detail: alt ? 0 : 1, clientX: 300, clientY: 120, pointerId: 1, pointerType: alt ? "touch" : "mouse",
    isPrimary: !alt, button: alt ? 2 : 0, buttons: alt ? 2 : 1, deltaX: alt ? 100 : 0, deltaY: alt ? -100 : 100,
    deltaMode: 0, ctrlKey: alt, shiftKey: alt, altKey: alt, metaKey: alt,
    touches: [{ clientX: 300, clientY: 120 }], changedTouches: [{ clientX: 300, clientY: 120 }],
    preventDefault() {}, stopPropagation() {}, stopImmediatePropagation() {} });
  const VARY = ["detail", "pointerType", "isPrimary", "button", "buttons", "deltaX", "deltaY",
    "ctrlKey", "shiftKey", "altKey", "metaKey"];
  const isDoc = (on) => on === ctx.window || on === document;
  // The handlers a fresh card holds: registered since it was opened, on the
  // window, the document or an element the document still holds -- a
  // listener on an element a re-render threw away is one no event reaches.
  const handlers = (c, types) => {
    const live = new Set(docNodes(c));
    return regs.slice(regAt).filter((r) => types(r) && (isDoc(r.on) || live.has(r.on)));
  };
  const targetsOf = (on) => {
    if (isDoc(on)) return [on];
    const out = [on];
    const sigs = new Set();
    const walk = (n) => {
      for (const k of n.children || []) {
        const sig = Object.keys(k.dataset || {}).sort().join(",");
        if (sig && !sigs.has(sig)) { sigs.add(sig); out.push(k); }
        walk(k);
      }
    };
    walk(on);
    return out;
  };
  let drives = 0;
  // The event a handler is driven with records which of its fields the
  // handler read. One that never reads `target` is driven on its own element
  // alone. One that never reads `key` is driven once rather than once per key, and one
  // that reads none of VARY at one end of the event's fields only.
  const probe = (ev, reads) => new Proxy(ev, { get: (t, k) => { reads.add(k); return t[k]; } });
  const label = (on) => (isDoc(on) ? (on === document ? "document" : "window")
    : (on.dataset && on.dataset.act) || on.className || on.tagName);
  const driveOne = async (page, v, types, i, j, k, alt = false) => {
    const c = open(page, v);
    const r = handlers(c, types)[i];
    const key = `${v.name || page}:${r.type}:${label(r.on)}#${i}/${j}${k === undefined ? "" : `:${k}`}${alt ? "~alt" : ""}`;
    const reads = new Set();
    left = [];
    drives++;
    const mark = regs.length;
    const run = async (name, h, ev) => {
      driven.add(h.line);
      try { await h.f.call(h.on, probe(ev, reads)); } catch (err) { threw.push(`${name}: ${(err && err.message) || err}`); }
    };
    await run(key, r, mkEv(r.type, r.on, targetsOf(r.on)[j], k, alt));
    const madeNow = new Set(made);
    for (const f of regs.slice(mark)) {
      if (f.type === "click" || !(isDoc(f.on) || madeNow.has(f.on))) continue;
      for (const fk of f.type === "keydown" ? KEYS : [undefined]) {
        await run(`${key} then ${f.type}${fk === undefined ? "" : `:${fk}`}`, f, mkEv(f.type, f.on, f.on, fk, alt));
      }
    }
    await settle(key);
    for (const [via, path] of [...left, ...anchors(c)]) {
      (seen[key] ||= new Set()).add(`${via} ${path}`);
      if (!excused(key, via, path)) wrong.push(`${key} -> ${via} ${path}`);
    }
    return reads;
  };
  // Drive every handler `types` admits on one fixture, each from a fresh card.
  const driveAll = async (page, v, types) => {
    const hs = handlers(open(page, v), types);
    for (let i = 0; i < hs.length; i++) {
      const nt = targetsOf(hs[i].on).length;
      const first = await driveOne(page, v, types, i, 0, undefined);
      for (let j = 0; j < (first.has("target") ? nt : 1); j++) {
        const base = j === 0 ? first : await driveOne(page, v, types, i, j, undefined);
        const keys = base.has("key") || base.has("code") ? [undefined, ...KEYS] : [undefined];
        for (const k of keys) {
          const reads = k === undefined ? base : await driveOne(page, v, types, i, j, k);
          if (VARY.some((f) => reads.has(f))) await driveOne(page, v, types, i, j, k, true);
        }
      }
    }
  };
  // The five pages, then the fixtures they do not render. Each is driven for
  // the handlers registered from a SITE no earlier drive reached: every
  // element that site wired on that fixture, clicks included where the press
  // loop above did not reach the site. So a site is driven on the first
  // fixture that renders it, not once per page that repeats it. The variants
  // render every site the pages do; the pages lead because they are the
  // cheaper render, not because a verdict needs them.
  const press = (c, sel) => {
    const el = c.shadowRoot.querySelector(sel);
    for (const f of (el && el._listeners.click) || []) f(mkEv("click", el, el));
  };
  const FIXTURES = [
    ...["plan", "setup", "savings", "advisor", "health"].map((page) => ({ page })),
    { name: "plan+what_if", page: "plan", config: { what_if: true },
      patch: (s) => {
        const sp = s[DEFAULT_SPACE].attributes;
        Object.assign(sp, { day_start_hour: 7, day_end_hour: 22,
          quiet_silent_windows_spec: "22:00-06:00", quiet_off_windows_spec: "14:00-15:00",
          silent_mode_power_fraction: 0.8,
          wood_fuel: { cheaper: false, show_whatif: true, ready: true, slots: [] } });
        s[DEFAULT_DHW].attributes.dhw_windows = "06:00-08:30, 17:00-22:00";
        s[DEFAULT_DHW].attributes.dhw_windows_spec = "06:00-08:30, 17:00-22:00";
        sp.manual_override = { active: true, expires_at: plan.space_plan.forecast.at(-1).t,
          space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] };
        s["switch.heat_pump_optimizer_away"] = { state: "on", attributes: {} };
        s["datetime.heat_pump_optimizer_away_return"] = { state: "unknown", attributes: {} };
        s["binary_sensor.heat_pump_optimizer_away_mode"] = { state: "off", attributes: { source: "none" } };
        // The boost row: pills on one channel, +1 h and Stop on the other.
        s["switch.heat_pump_optimizer_dhw_boost"] = { state: "off", attributes: {} };
        s["switch.heat_pump_optimizer_boost_space"] = { state: "on", attributes: {
          started_at: new Date(Date.now() - 3600000).toISOString(),
          finishes_at: new Date(Date.now() + 3 * 3600000).toISOString(), duration: "4:00:00" } };
      },
      // Zoomed, so the view-reset hint renders; a wood window added, so its
      // row's controls do.
      prep: (c) => { c.view.zoom(0.25); c._render(); press(c, ".wi-add-wood"); } },
    // The setup tab's Setup | Process switch renders only with a plant.
    { name: "setup+process", page: "setup", patch: (s) => {
      s[DEFAULT_SPACE].attributes.setup_topology = JSON.parse(execFileSync("python3", ["-c",
        "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from heatpump_optimizer.topology import describe_setup;"
        + "print(json.dumps(describe_setup({'topology_layout':'two_tank_4way','two_zone_mode':'on','dhw_enabled':True})))"],
      { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    } },
    // The Process view itself, where the plumbing editor (P3) renders its answers and Save.
    { name: "setup+process_view", page: "setup", patch: (s) => {
      s[DEFAULT_SPACE].attributes.setup_topology = JSON.parse(execFileSync("python3", ["-c",
        "import json,sys;sys.path[:0]=['tests','tests/hastub','custom_components'];from heatpump_optimizer.topology import describe_setup;"
        + "print(json.dumps(describe_setup({'topology_layout':'two_tank_4way','two_zone_mode':'on','dhw_enabled':True})))"],
      { cwd: path.join(testsDir, ".."), encoding: "utf8" }));
    }, prep: (c) => { c.setupView = "process"; c._render(); } },
    { name: "advisor+rows", page: "advisor",
      patch: (s) => {
        s[DEFAULT_SPACE].attributes.sensor_advisor = { basis: "history", candidates: [
          { key: "buffer_tank_temp_entity", label: "Buffer tank temperature",
            spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
          { key: "outdoor_temp_entity", label: "Outdoor temperature",
            priced: false, reason: "weather_backed" }] };
      } },
    // R10-UX-HEALTH H: the debug collection row finished (its Start arms a
    // confirm) and off (its Start starts).
    { name: "health+debug_final", page: "health", prep: (c) => {
      c._debug = { active: false, final: true, rows: 40, bytes: 9000, started_at: null };
      c._debugAt = Date.now(); c._render(); } },
    { name: "health+debug_off", page: "health", prep: (c) => { c._debug = null; c._debugAt = Date.now(); c._render(); } },
    { name: "setup+picker", page: "setup", prep: (c) => press(c, ".setup-hit") },
    { name: "setup+layout", page: "setup", prep: (c) => press(c, ".layout-edit-toggle") },
    { name: "savings+scenario", page: "savings",
      patch: (s) => {
        s["sensor.heat_pump_optimizer_monthly_savings"] = {
          state: "300.0",
          attributes: {
            unit_of_measurement: "SEK",
            savings_months: [{ month: "2026-10", baseline_sek: 1000, actual_sek: 700, savings_sek: 300, savings_pct: 30, estimated: false, scenario_baseline_sek: 1200, scenario_actual_sek: 840, scenario_savings_sek: 360, scenario_savings_pct: 30, scenario_coverage: 1, scenario_estimated: false, scenario_other_basis: false }],
            scenario_savings: { source: "template", template: "flat", label: "1.0 SEK/kWh", status: "ok" },
          },
        };
      } },
    { name: "setup+assistant_proposal", page: "setup", prep: (c) => {
      c._asstAnswer = "{\"format\":\"hpo-suggest/1\",\"items\":[{\"key\":\"price_weight\",\"value\":1.5,\"reason\":\"test\"}]}";
      c._asstResult = { accepted: [{ key: "price_weight", current: 1.0, value: 1.5, reason: "test" }], refused: [] };
      c._render();
    } },
    { name: "editor", make: () => {
      // The rig's createElement makes a plain stub node, not the registered
      // class, so the editor is built from its constructor.
      const e = new (ctx.customElements.get("heatpump-optimizer-card-editor"))();
      e.hass = { states: states(), language: "en" };
      e.setConfig(Card.getStubConfig());
      return e;
    } },
  ];
  for (const v of FIXTURES) {
    const fresh = new Set(driven);
    await driveAll(v.page, v, (r) => !fresh.has(r.line));
  }
  for (const k of Object.keys(navHook)) navHook[k] = null;
  Node.prototype._findAll = saved.findAll;
  ctx.navigateTo = saved.navigateTo; ctx.openHaLink = saved.openHaLink;
  for (const n of watched) { delete ctx[n]; delete ctx.window[n]; }

  check("haLink builds the three deep links Home Assistant routes",
    haLink("options", ENTRY) === `${BARE}#config_entry=${ENTRY}`
    && haLink("entities", ENTRY) === `/config/entities?config_entry=${ENTRY}`
    && haLink("entity", ENTRY, "sensor.a b") ===
      `/config/entities?config_entry=${ENTRY}&more-info-entity-id=sensor.a%20b&more-info-view=settings`,
    [...built].slice(0, 3).join(" | "));
  check("haLink refuses an unknown kind and an entity link with no entity",
    haLink("nowhere", ENTRY) === null && haLink("entity", ENTRY) === null);
  check("haLink without a resolved entry falls back to the domain, never a guessed entry",
    haLink("options", null) === BARE
    && haLink("entities", null) === "/config/entities?domain=heatpump_optimizer"
    && haLink("entity", null, "sensor.x") ===
      "/config/entities?domain=heatpump_optimizer&more-info-entity-id=sensor.x&more-info-view=settings");

  // The reach rule enumerates every MENTION of the two link functions, not the
  // `name(` call-site spelling. A call split from its `(` by whitespace or a
  // comment, `.call`/`.apply`, a value handed on, or a computed key all name
  // the route the same way. The round-5 review planted
  // `navigateTo ("/config/entities")` (one space) into code no press
  // reaches and it passed. As with the surface's `open`, the token is the NAME,
  // and every mention must be one the census reached. The two definitions are
  // not routes, and `openHaLink`'s own follow-through (`if (path)
  // navigateTo(path)`) is reached whenever an `openHaLink` call is, so it is
  // excused rather than owing a press of its own. Comments are blanked first,
  // so prose that names a route is not a mention.
  const srcLines = cardSrc.replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, " "))
    .replace(/(^|[^:"'`\\])\/\/.*$/gm, "$1").split("\n");
  const bodyOf = (re) => {
    const at = srcLines.findIndex((l) => re.test(l));
    return [at, srcLines.findIndex((l, i) => i > at && l === "}")];
  };
  const [openAt, openEnd] = bodyOf(/^\s*async function openHaLink\s*\(/);
  const LINK_NAME = /\b(navigateTo|openHaLink)\b/;
  const sites = srcLines.map((l, i) => [l, i])
    .filter(([l]) => LINK_NAME.test(l))
    .filter(([l]) => !/^\s*(?:async\s+)?function\s+(?:navigateTo|openHaLink)\s*\(/.test(l))
    .filter(([, i]) => !(i > openAt && i < openEnd))
    .map(([, i]) => i + 1);
  const unreached = sites.filter((i) => !hits.has(i));
  check("the act set the census declares is the one the card's source dispatches",
    srcActs.length > 0 && sourceOnly.length === 0 && declaredOnly.length === 0,
    `source-only ${sourceOnly.join(",")}; declared-only ${declaredOnly.join(",")}`);
  const unpressed = ACTS.filter((a) => !pressed.has(a));
  check("the census pressed every act branch the card can dispatch",
    unpressed.length === 0,
    `unpressed ${unpressed.join(",")}; pressed ${[...pressed].sort().join(",")}`);
  check("the event arm has a literal type to allow, so it measures something",
    EVENT_TYPES.size > 0, [...EVENT_TYPES].join(","));
  check("no primitive this census does not instrument is reached for on a page or a press",
    unknown.size === 0, [...unknown].join(", "));
  check("the census reached every navigateTo and openHaLink mention",
    sites.length > 0 && unreached.length === 0,
    `pressed ${census.join(" ")}; sites ${sites.join(",")}; unreached ${unreached.join(",")}`);
  // Every addEventListener site in the card's code registered a listener the
  // census drove, a click it pressed or a handler of any other type. A site
  // no fixture renders is a handler nothing drives, and is refused by line
  // rather than passing both arms unseen.
  const listenSites = srcLines.map((l, i) => [l, i])
    .filter(([l]) => /\baddEventListener\s*\(/.test(l)).map(([, i]) => i + 1);
  const undriven = listenSites.filter((i) => !driven.has(i));
  check("the census drove a listener from every addEventListener site in the card",
    listenSites.length > 0 && undriven.length === 0,
    `${drives} drives over ${listenSites.length} sites; undriven ${undriven.join(",")}`);
  check("the card wires no handler outside addEventListener",
    inline.size === 0, [...inline].join(", "));
  check("no press throws",
    threw.length === 0, threw.join("; "));
  check("every link the census records from a press is one haLink builds for this entry",
    wrong.length === 0, wrong.join("; "));
  const stale = Object.keys(PENDING).filter((k) => !seen[k] || !seen[k].has(`push ${PENDING[k].path}`));
  check("every PENDING row still names a button that makes its unconverted navigation",
    stale.length === 0, `stale (delete these rows): ${stale.join(", ")}`);

  // ARCH2-s5 C2: the in-card deep link into a Setup slot opens that slot's
  // picker. It hands focus into it only when the press came from the keyboard
  // (a click with detail 0), so a mouse user is never left with a stuck ring.
  const openSetupSlot = fn("openSetupSlot");
  const viaKeys = open("advisor");
  openSetupSlot(viaKeys, "heat_pump_power_entity", { detail: 0 });
  const viaMouse = open("advisor");
  openSetupSlot(viaMouse, "heat_pump_power_entity", { detail: 1 });
  check("openSetupSlot opens the slot's picker, focused only from the keyboard",
    viaKeys.dialog.page === "setup" && viaKeys.setup.pickerKey === "heat_pump_power_entity"
    && viaKeys.setup.pickerFocus === true && viaKeys.setup.pickerViaKeyboard === true
    && viaMouse.setup.pickerKey === "heat_pump_power_entity"
    && viaMouse.setup.pickerFocus === false && viaMouse.setup.pickerViaKeyboard === false,
    `keys ${viaKeys.setup.pickerFocus}/${viaKeys.setup.pickerViaKeyboard} mouse ${viaMouse.setup.pickerFocus}/${viaMouse.setup.pickerViaKeyboard}`);
  // P08/P41: and the opened picker is drawn -- the state above changes
  // nothing on screen until a render follows it.
  {
    const host = open("advisor");
    const renders = [];
    const real = host._render.bind(host);
    host._render = () => { renders.push(host.dialog.page); return real(); };
    openSetupSlot(host, "heat_pump_power_entity", { detail: 1 });
    check("openSetupSlot renders the page it opens",
      renders[renders.length - 1] === "setup", `renders on ${JSON.stringify(renders)}`);
  }

  // openHaLink resolves this card's entry through the registry and follows
  // haLink with it; a failed lookup links the whole integration. Driven
  // directly here so both registry answers (found, refused) are exercised
  // without a page: its real caller is the Setup page's Configure chip
  // (R10-UX-SETUP), which the press census above clicks.
  const follow = async (ws, kind, entityId) => {
    const c = open("advisor");
    c.hass = { ...c.hass, callWS: ws };
    const pushed = [];
    ctx.history = { ...NAV.history, pushState: (_a, _b, path) => pushed.push(path) };
    try { await saved.openHaLink(c, kind, entityId); } finally { ctx.history = NAV.history; }
    return pushed;
  };
  const asked = [];
  const okWs = async (msg) => { asked.push(msg); return callWS(msg); };
  const failWs = async () => { throw new Error("registry unreachable"); };
  const viaEntry = await follow(okWs, "entities");
  const viaEntity = await follow(okWs, "entity", BIN);
  const fallback = await follow(failWs, "options");
  check("openHaLink asks the registry for its own plan sensor and links this entry",
    asked.length === 2 && asked.every((m) => m.type === "config/entity_registry/get" && m.entity_id === DEFAULT_SPACE)
    && viaEntry.length === 1 && viaEntry[0] === haLink("entities", ENTRY)
    && viaEntity.length === 1 && viaEntity[0] === haLink("entity", ENTRY, BIN),
    `${JSON.stringify(asked)} -> ${viaEntry} | ${viaEntity}`);
  check("openHaLink falls back to the whole integration when the registry refuses",
    fallback.length === 1 && fallback[0] === haLink("options", null), String(fallback));
}

// --- R10-WHY-NOW-WIDGET: the "Why now" block ---------------------------------
// Rendered from the space-plan sensor's `why_now` attribute alone, after the
// headline narrative: one row per driver with its mark and signed share, one
// line when every driver is neutral, the no-data line when it is absent. The
// block and every row carry the metric in plain words as their hover.
{
  const stats = {
    "sensor.heat_pump_optimizer_optimization_score": {
      state: "82", attributes: { envelope: 90, machine: 75 } },
    "sensor.heat_pump_optimizer_plan_narrative": {
      state: "cheap_price", attributes: { lines: ["Most heating is placed in the cheapest hours."], language: "en" } },
  };
  const withWhy = (why, lang) => {
    const st = { ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...stats };
    if (why !== undefined) st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes, why_now: why } };
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = { states: st, ...(lang ? { language: lang } : {}) };
    if (c.connectedCallback) c.connectedCallback();
    c.hass = { states: st, ...(lang ? { language: lang } : {}) };
    const dump = unfolded(c);
    return (dump.match(/<div class="hl-fold[^"]*" data-fold-block="whynow">[\s\S]*?<\/div><\/div>\s*<\/div>/) || dump.match(/<div class="hl-fold[^"]*" data-fold-block="whynow">[\s\S]{0,4000}/) || [""])[0];
  };
  const why = { t: "2026-01-15T12:00:00+00:00", drivers: [
    { code: "price_rank", direction: "run", weight: 57.1 },
    { code: "away", direction: "idle", weight: -42.9 },
    { code: "mold_guard", direction: "neutral", weight: 0.0 },
    { code: "not_a_code", direction: "run", weight: 99 },
  ] };
  const fed = withWhy(why);
  const EN = fn("STRINGS.en");
  check("why-now: a row per known driver, with its mark and signed share, in the published order",
    /data-part="price_rank"[\s\S]*sb-val">↑ \+57%<[\s\S]*data-part="away"[\s\S]*sb-val">↓ −43%<[\s\S]*data-part="mold_guard"[\s\S]*sb-na">· 0%</.test(fed)
    && !/not_a_code/.test(fed), fed);
  check("why-now: the block and each row carry the plain-words metric as their hover",
    fed.includes(`title="${fn("esc")(EN["whynow.metric"])}"`)
    && fed.includes(fn("esc")(`Price rank: pushes toward running, ↑ +57%\n${EN["whynow.explain_price_rank"]}\n${EN["whynow.metric"]}`)), fed.slice(0, 600));
  check("why-now: each row names its direction in words: toward running, toward idle, no effect now",
    /data-part="price_rank"[\s\S]*?sb-text">pushes toward running</.test(fed)
    && /data-part="away"[\s\S]*?sb-text">pushes toward idle</.test(fed)
    && /data-part="mold_guard"[\s\S]*?sb-text">no effect now</.test(fed), fed);
  // R11-OUTSIDE-ROOMS-3B: a solve whose record carries a room lift publishes a
  // sixth driver, room_lift; a solve without one publishes the five above.
  const lifted = withWhy({ t: why.t, drivers: [
    { code: "comfort_floor", direction: "run", weight: 30.0 },
    { code: "room_lift", direction: "run", weight: 25.0 },
    { code: "price_rank", direction: "idle", weight: -45.0 }] });
  check("why-now: a room_lift driver renders its own row with its label and explanation; null control, the five-driver feed names no room lift",
    /data-part="comfort_floor"[\s\S]*sb-val">↑ \+30%<[\s\S]*data-part="room_lift"[\s\S]*sb-val">↑ \+25%</.test(lifted)
    && lifted.includes(fn("esc")(`Room lift: pushes toward running, ↑ +25%\n${EN["whynow.explain_room_lift"]}`))
    && !/room_lift|Room lift/.test(fed), lifted);
  const absent = withWhy(undefined);
  check("why-now: no why_now attribute renders the no-data line and no rows",
    absent.includes(`<div class="sb-text">${EN["whynow.no_data"]}</div>`) && !/sb-row/.test(absent), absent);
  const neutral = withWhy({ t: why.t, drivers: [
    { code: "price_rank", direction: "neutral", weight: 0 }, { code: "forecast", direction: "neutral", weight: 0 }] });
  check("why-now: every driver neutral renders the one all-neutral line",
    neutral.includes(`<div class="sb-text">${EN["whynow.all_neutral"]}</div>`) && !/sb-row/.test(neutral), neutral);
  const sv = withWhy(why, "sv-SE");
  const SV = fn("STRINGS.sv");
  check("why-now: Swedish words, hover and percent spacing",
    sv.includes(SV["whynow.title"]) && sv.includes("↑ +57 %") && sv.includes(fn("esc")(SV["whynow.metric"]))
    && sv.includes("Prisrang") && sv.includes("Bortaläge") && sv.includes("driver mot drift") && sv.includes("driver mot vila"), sv.slice(0, 600));
  const de = withWhy(why, "de-DE");
  const DE = fn("STRINGS.de");
  check("why-now: German words, hover and percent spacing",
    de.includes(DE["whynow.title"]) && de.includes("↑ +57 %") && de.includes(fn("esc")(DE["whynow.metric"]))
    && de.includes("Preisrang") && de.includes("Abwesenheit") && de.includes("drängt zum Laufen") && de.includes("drängt zum Pausieren"), de.slice(0, 600));
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)); // leave the module back in English
  const whyKeys = (lang) => Object.keys(fn(`STRINGS.${lang}`)).filter((k) => k.startsWith("whynow.")).sort();
  const whyLangs = Object.keys(fn("STRINGS"));
  check("why-now: every en string has its twin in every card language, and every driver code has a label and an explanation",
    whyLangs.every((lang) => JSON.stringify(whyKeys("en")) === JSON.stringify(whyKeys(lang)))
    && ["price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast"].every((c) => EN[`whynow.driver_${c}`] && EN[`whynow.explain_${c}`])
    // The roster brief's wording, verbatim (R10-WHY-NOW-WIDGET carry 1), and
    // the room lift's (R11-OUTSIDE-ROOMS-3B), in slot_drivers.DRIVER_CODES order.
    && ["Price rank", "Comfort floor", "Room lift", "Mold guard", "Away", "Forecast"].join() === ["price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast"].map((c) => EN[`whynow.driver_${c}`]).join()
    && ["Prisrang", "Komfortgolv", "Rumslyft", "Mögelskydd", "Bortaläge", "Prognos"].join() === ["price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast"].map((c) => fn("STRINGS.sv")[`whynow.driver_${c}`]).join()
    && ["Preisrang", "Komfortuntergrenze", "Raumanhebung", "Schimmelschutz", "Abwesenheit", "Prognose"].join() === ["price_rank", "comfort_floor", "room_lift", "mold_guard", "away", "forecast"].map((c) => fn("STRINGS.de")[`whynow.driver_${c}`]).join()
    && EN["whynow.metric"].startsWith("The reasons weighing on this hour's plan.") && fn("STRINGS.sv")["whynow.metric"].startsWith("Skälen som väger på den här timmens plan.")
    // The rows are pushes on the plan, not the decision: the text may not
    // claim a share decides the hour (fix review of #3274, finding 1).
    && !/decides the hour/.test(EN["whynow.metric"]) && EN["whynow.metric"].includes("can still do the opposite")
    && fn("STRINGS.sv")["whynow.metric"].includes("ändå göra tvärtom"),
    whyLangs.map((lang) => `${lang}: ${whyKeys(lang)}`).join(" | "));
}

// --- R10-CARD-COLLAPSE: two folds, and chips only while expanded ------------
// Owner request (2026-11-09): the per-reason breakdown and the "Why now"
// panel fold, collapsed by default, each behind a header button carrying
// aria-expanded and a one-line summary that stays visible while folded. The
// series chips and the dashed-line notes render only in the expanded dialog.
{
  const items = [
    { reason: "preheat_weather", kwh: 4.0, sek: 1.22, hours: 4 },
    { reason: "dhw_preheat", kwh: 1.3, sek: 0.44, hours: 1 },
    { reason: "idle", kwh: 0, sek: 0, hours: 23 },
  ];
  const lines = ["pre-heating 4.0 kWh before colder weather (1.22 SEK)",
    "charging the tank while electricity is cheap: 1.3 kWh (0.44 SEK)",
    "idle for 23.0 h"];
  const why = { t: "2026-01-15T12:00:00+00:00", drivers: [
    { code: "away", direction: "idle", weight: -42.9 },
    { code: "price_rank", direction: "run", weight: 57.1 },
  ] };
  const states = (narr, whyNow, lang = "en") => {
    const st = { ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
      "sensor.heat_pump_optimizer_optimization_score": {
        state: "82", attributes: { envelope: 90, machine: 75 } },
      "sensor.heat_pump_optimizer_predicted_savings": {
        state: "12.34", attributes: { unit_of_measurement: "SEK" } },
      "sensor.heat_pump_optimizer_plan_narrative": {
        state: "preheat_weather", attributes: { language: lang, ...narr } } };
    st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE],
      attributes: { ...st[DEFAULT_SPACE].attributes, why_now: whyNow } };
    return st;
  };
  const card = build(states({ items, lines }, why));
  const dump = () => collect(card.shadowRoot).join("\n");
  const head = (k) => card.shadowRoot.querySelector(`[data-fold="${k}"]`);
  const shut = dump();
  check("collapse: both folds render a header button, collapsed by default",
    /<button type="button" class="hl-fold-head" data-fold="narrative" aria-expanded="false"/.test(shut)
    && /<button type="button" class="hl-fold-head" data-fold="whynow" aria-expanded="false"/.test(shut),
    (shut.match(/<div class="headline">[\s\S]{0,1500}/) || [""])[0]);
  check("collapse: a folded section renders no body",
    !/class="hl-narrative"/.test(shut) && !/data-block="why-now"/.test(shut));
  check("collapse: the narrative summary is the rows' kWh and cost total, visible while folded",
    /data-fold="narrative"[^>]*>[\s\S]*?hl-fold-sum">5\.3 kWh · 1\.66 SEK in total</.test(shut), shut.slice(0, 0));
  check("collapse: the why-now summary is its strongest driver, visible while folded",
    /data-fold="whynow"[^>]*>[\s\S]*?hl-fold-sum">Price rank ↑ \+57%</.test(shut));
  let stopped = 0, cardOpened = false;
  card._onCardClick = () => { cardOpened = true; };
  head("narrative").dispatchEvent({ type: "click", stopPropagation() { stopped++; } });
  const open1 = dump();
  check("collapse: a click opens its own fold and only that one",
    /data-fold="narrative" aria-expanded="true"/.test(open1) && /<ul class="hl-narrative">/.test(open1)
    && /data-fold="whynow" aria-expanded="false"/.test(open1) && !/data-block="why-now"/.test(open1));
  check("collapse: the toggle does not reach the card's open-on-click", stopped === 1 && !cardOpened);
  check("collapse: focus returns to the rebuilt header",
    card.shadowRoot.activeElement === head("narrative"));
  head("whynow").dispatchEvent({ type: "click", stopPropagation() {} });
  check("collapse: the why-now fold opens to its rows",
    /data-fold="whynow" aria-expanded="true"/.test(dump()) && /data-block="why-now"[\s\S]*data-part="price_rank"/.test(dump()));
  head("narrative").dispatchEvent({ type: "click", stopPropagation() {} });
  check("collapse: a second click folds it again",
    /data-fold="narrative" aria-expanded="false"/.test(dump()) && !/class="hl-narrative"/.test(dump()));
  // Fold state is the card's, not the hass object's: a fresh hass whose data
  // moved (so the card does rebuild; the savings figure is the witness) keeps
  // both open folds open.
  head("narrative").dispatchEvent({ type: "click", stopPropagation() {} });
  const moved = states({ items, lines }, why);
  moved["sensor.heat_pump_optimizer_predicted_savings"] = {
    state: "98.76", attributes: { unit_of_measurement: "SEK" } };
  card.hass = { states: moved };
  const after = dump();
  check("collapse: a hass refresh rebuilds the card and keeps each fold as it was",
    /98[.,]76/.test(after) && !/12[.,]34/.test(after)
    && /data-fold="narrative" aria-expanded="true"/.test(after) && /<ul class="hl-narrative">/.test(after)
    && /data-fold="whynow" aria-expanded="true"/.test(after) && /data-block="why-now"/.test(after),
    (after.match(/<div class="headline">[\s\S]{0,600}/) || [""])[0]);
  // With the dialog open the headline renders twice; a press on the dialog's
  // copy returns focus to the dialog's rebuilt copy, never the card's behind it.
  const dc = build(states({ items, lines }, why));
  dc._onCardClick({});
  const dHeads = () => [...dc.shadowRoot.querySelectorAll("[data-fold]")];
  const nBefore = dHeads().length;
  dHeads()[2].dispatchEvent({ type: "click", stopPropagation() {} });
  const rebuilt = dHeads();
  check("collapse: focus returns to the dialog's copy of the pressed header",
    nBefore === 4 && rebuilt.length === 4 && dc.shadowRoot.activeElement === rebuilt[2]
    && rebuilt[2].getAttribute("aria-expanded") === "true",
    `heads ${nBefore} -> ${rebuilt.length}; activeElement is index ${rebuilt.indexOf(dc.shadowRoot.activeElement)}`);
  // The design decision against id/aria-controls: with the headline rendered
  // twice, an id would be minted twice. Null control: the fold heads number 4.
  const dlgDump = collect(dc.shadowRoot).join("\n");
  const ids = [...dlgDump.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]);
  const dupIds = ids.filter((v, i) => ids.indexOf(v) !== i);
  check("collapse: the doubly rendered headline mints no id and no aria-controls",
    (dlgDump.match(/data-fold="/g) || []).length === 4 && !/aria-controls=/.test(dlgDump) && dupIds.length === 0,
    `duplicate ids: ${[...new Set(dupIds)].join(", ")}`);
  dc.dialog.close();
  // Order on the folded card: savings and score, the two folds, then the chart.
  const iSave = shut.indexOf("12.34"), iNarr = shut.indexOf('data-fold="narrative"'),
    iWhy = shut.indexOf('data-fold="whynow"'), iChart = shut.indexOf('class="chartwrap');
  check("collapse: the folds sit after the savings figure and before the chart",
    iSave >= 0 && iSave < iNarr && iNarr < iWhy && iWhy < iChart, `${iSave} ${iNarr} ${iWhy} ${iChart}`);
  // The two stylesheet rules the polish states: a divider under the last fold,
  // and a summary that wraps rather than ellipsises.
  const sumRule = (shut.match(/\.hl-fold-sum\s*\{[^}]*\}/) || [""])[0];
  check("collapse: a rule under the last fold closes the headline off from the chart",
    /\.hl-fold:last-child\s*\{\s*border-bottom:\s*1px solid/.test(shut));
  check("collapse: the fold summary wraps and never ellipsises",
    /overflow-wrap:\s*anywhere/.test(sumRule) && !/nowrap|text-overflow|overflow:\s*hidden/.test(sumRule), sumRule);
  // The folded card draws what the dialog's chips last saved: hiding a series
  // in the dialog hides it on the card, and on a card built afterwards.
  const cv = build(states({ items, lines }, why));
  const priceOn = (c) => (collect(c.shadowRoot).join("\n").match(/data-key="price"/g) || []).length;
  // Earlier checks share the saved legend state, so the starting visibility is
  // read, not assumed; the check holds for whichever way the chip flips it.
  const hidBefore = !!cv.legend.hidden.price, shownBefore = priceOn(cv);
  cv.dialog.open();
  const chipPrice = { currentTarget: { getAttribute: (k) => (k === "data-key" ? "price" : null) } };
  cv.legend.onChipClick(chipPrice);
  cv.dialog.close();
  const hidAfter = !!cv.legend.hidden.price;
  const shownAfter = priceOn(cv), shownFresh = priceOn(build(states({ items, lines }, why)));
  const drawn = (n, hid) => (hid ? n === 0 : n > 0);
  check("collapse: the folded card keeps the visibility the dialog's chips last saved",
    hidAfter !== hidBefore && drawn(shownBefore, hidBefore) && drawn(shownAfter, hidAfter) && drawn(shownFresh, hidAfter),
    `hidden ${hidBefore} -> ${hidAfter}; drawn ${shownBefore} -> ${shownAfter}, fresh card ${shownFresh}`);
  cv.legend.onChipClick(chipPrice); // the saved state as the earlier checks left it
  // A fold's summary when the rows cannot be totalled: the first published line.
  const raw = collect(build(states({ lines }, undefined)).shadowRoot).join("\n");
  check("collapse: unpaired lines summarise as the first line; no why_now as the no-data line",
    /data-fold="narrative"[^>]*>[\s\S]*?hl-fold-sum">pre-heating 4\.0 kWh before colder weather \(1\.22 SEK\)</.test(raw)
    && /data-fold="whynow"[^>]*>[\s\S]*?hl-fold-sum">No data</.test(raw));
  // Chips and the dashed-line notes: the dialog only.
  const plain = build(states({ items, lines }, why));
  const closedDump = collect(plain.shadowRoot).join("\n");
  check("collapse: the folded card renders no series chip and no legend",
    !/class="chip/.test(closedDump) && !/class="legend"/.test(closedDump) && !/class="legend-note"/.test(closedDump));
  plain._onCardClick({});
  const dlg = (collect(plain.shadowRoot).join("\n").match(/<dialog[\s\S]*$/) || [""])[0];
  check("collapse: the expanded dialog carries the chips and the legend",
    /class="legend"/.test(dlg) && (dlg.match(/class="chip/g) || []).length >= 3);
  // Every new string in every card language.
  const foldKeys = (lang) => Object.keys(fn(`STRINGS.${lang}`)).filter((k) => k.startsWith("fold.")).sort();
  check("collapse: every fold string has its twin in en, sv and de",
    foldKeys("en").length >= 3 && ["sv", "de"].every((l) => JSON.stringify(foldKeys(l)) === JSON.stringify(foldKeys("en"))),
    ["en", "sv", "de"].map((l) => `${l}: ${foldKeys(l)}`).join(" | "));
  const sv = new Card();
  sv.setConfig({ type: "custom:heatpump-optimizer-card" });
  sv.hass = { states: states({ items, lines }, why, "sv"), language: "sv-SE" };
  const svDump = collect(sv.shadowRoot).join("\n");
  check("collapse: the headers speak the card language",
    svDump.includes(fn("STRINGS.sv")["fold.narrative_title"]) && svDump.includes("Varför nu") && /totalt/.test(svDump));
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)); // back to English
}

// R10-USER-TEXT-VERIFY-CARD: the card's claims a script can read back, each
// against the artifact that decides it, in every card language (the record is
// dev/audit/rounds/round10/user-text-card.md). The languages are STRINGS' own
// keys, never a list kept here.
{
  const tbl = fn("STRINGS");
  const langs = Object.keys(tbl);
  const pkg = path.join(testsDir, "..", "custom_components", "heatpump_optimizer");
  const read = (rel) => fs.readFileSync(path.join(pkg, rel), "utf8");
  // 1. Navigation text names the options flow's own menu labels in the same
  // language. A `setup.page_<step>` string is that step's label. Each
  // comma clause of an `advisor.step_<step>` string ("Configure → A → B,
  // then C → D") walks the menu tree from init: each segment is the label of
  // an entry (never "back") of the menu the previous one opened. One clause ends on the
  // step's own page. The de drift this group fixed ("Wärmespeicherung",
  // "Einsparungen vs. Komfort", "Netz-Spitzentarif") passed the en-only
  // Configure-chip check.
  const navBad = [];
  let navSeen = 0;
  for (const lang of langs) {
    const st = JSON.parse(read(`translations/${lang}.json`)).options.step;
    const init = st.init.menu_options;
    const flat = {};
    const collect = (id) => {
      for (const [k, v] of Object.entries(st[id].menu_options)) {
        if (k === "back" || k in flat) continue;
        flat[k] = v;
        if (st[k] && st[k].menu_options) collect(k);
      }
    };
    collect("init");
    const label = (step) => flat[step];
    // One walk: each segment a label of a (non-back) entry at the current level.
    const walkOk = (w) => {
      let level = init;
      for (let i = 0; i < w.length; i++) {
        const hit = Object.entries(level).find(([k, v]) => k !== "back" && v === w[i]);
        if (!hit) return false;
        const sub = st[hit[0]] && st[hit[0]].menu_options;
        if (i === w.length - 1) return !sub;
        if (!sub) return false;
        level = sub;
      }
      return false;
    };
    // A second clause opens at ", <then-word> <first-level label>"; a comma
    // inside a label ("Savings, grid & solar") opens none.
    const firsts = Object.values(init);
    const clauses = (text) => {
      const out = [];
      let start = 0;
      for (let i = text.indexOf(","); i !== -1; i = text.indexOf(",", i + 1)) {
        const rest = text.slice(i + 1).trimStart();
        const sp = rest.indexOf(" ");
        if (sp > 0 && firsts.some((v) => rest.slice(sp + 1).startsWith(v))) {
          out.push(text.slice(start, i));
          start = text.length - rest.length + sp + 1;
        }
      }
      out.push(text.slice(start));
      return out;
    };
    for (const [key, text] of Object.entries(tbl[lang])) {
      if (key.startsWith("setup.page_")) {
        navSeen++;
        const want = label(key.slice("setup.page_".length));
        if (text !== want) navBad.push(`${lang} ${key}: ${JSON.stringify(text)} vs ${JSON.stringify(want)}`);
      } else if (key.startsWith("advisor.step_")) {
        navSeen++;
        const own = label(key.slice("advisor.step_".length));
        const walks = clauses(text).map((c, i) => c.split("→").map((s) => s.trim()).slice(i === 0 ? 1 : 0));
        for (const w of walks) {
          if (!walkOk(w)) navBad.push(`${lang} ${key}: ${JSON.stringify(w)} is no menu path`);
        }
        // A step id that is no options page (`metering` names the opt-in, not a
        // page) is held to the walk alone.
        if (own !== undefined && !walks.some((w) => w[w.length - 1] === own)) navBad.push(`${lang} ${key}: never names ${JSON.stringify(own)}`);
      }
    }
  }
  check("user text: every setup.page_* and advisor.step_* names the options flow's own menu path, in every card language",
    navSeen >= 3 * langs.length && navBad.length === 0, `${navSeen} string(s); ${navBad.join("; ")}`);
  // 2. The COP fold's refusal reasons quote the code's own thresholds.
  const gate = Number((read("const.py").match(/^COP_TRACKING_ERROR_GATE\b[^=\n]*=\s*([0-9.]+)/m) || [])[1]);
  const modelled = (read("coordinator.py").match(/if modelled_cop <= ([0-9.]+):\s*\n\s*return COP_REFUSED_MODELLED/) || [])[1];
  const quotes = (text, v) => text.includes(v) || text.includes(String(v).replace(".", ","));
  const copBad = langs.filter((l) =>
    !tbl[l]["health.cop_reason_tracking_gate"].includes(`${Math.round(gate * 100)} %`)
    || !quotes(tbl[l]["health.cop_reason_modelled_cop"], modelled));
  check("user text: the COP refusal reasons quote COP_TRACKING_ERROR_GATE and the modelled-COP floor, in every card language",
    Number.isFinite(gate) && modelled !== undefined && copBad.length === 0,
    `gate ${gate}, modelled floor ${modelled}; wrong in: ${copBad.join(",")}`);
  // 3. The window-time error fires for silent/off windows too, so no
  // language may call the window a hot-water one. Both handlers that refuse
  // an invalid window -- Save (`onSaveSchedule`) and Simulate (`run`) -- are
  // driven with a valid hot-water window and an invalid quiet one: each must
  // print the error and call no service. A handler that checked hot-water
  // windows only would let the quiet one through.
  const hotWord = {
  en: /hot water/i, sv: /varmvatten/i, de: /warmwasser/i,
  fi: /lämmin vesi|lämpimän veden|käyttöve/i, nb: /varmtvann/i, da: /varmt vand|varmtvand/i,
};
  check("user text: the invalid-window error names no channel, in every card language",
    langs.every((l) => hotWord[l]) && langs.every((l) => !hotWord[l].test(tbl[l]["errors.invalid_window_time"])),
    langs.map((l) => `${l}: ${tbl[l]["errors.invalid_window_time"]}`).join(" | "));
  const quietRefused = [];
  for (const handler of ["onSaveSchedule", "run"]) {
    const ed = build(slotStates, { what_if: true });
    ed.dialog.open();
    let served = 0;
    ed._hass = mkHass(ed._hass.states, () => { served++; return {}; });
    const panel = ed.whatIf;
    panel.onSlotEdit = () => {}; // keep the draft below, not the DOM's rows
    const draft = panel.draft();
    draft.dhwWindows = [{ days: "daily", start: "06:00", end: "08:00" }];
    draft.quietWindows = [{ days: "daily", start: "notatime", end: "08:00", action: "silent" }];
    await panel[handler]({ stopPropagation: () => {} });
    const got = ed.shadowRoot.querySelector(".wi-result").textContent;
    const want = fn("L")("errors.invalid_window_time", { window: fn("windowRange")(draft.quietWindows[0]) });
    if (got !== want || served !== 0) quietRefused.push(`${handler}: ${JSON.stringify(got)} vs ${JSON.stringify(want)}, ${served} service call(s)`);
  }
  check("user text: Save and Simulate both refuse an invalid quiet window with the channel-neutral error",
    quietRefused.length === 0, quietRefused.join("; "));
  // 4. The refit row's uncertainty is the band the refit publishes
  // (`heat_loss_refit`'s `band_percent`, from accuracy.py's
  // REFIT_BAND_PERCENT), rendered in every card language. A probe band the
  // constant does not name proves the row reads the attribute, not a literal.
  const band = Number((read("accuracy.py").match(/^REFIT_BAND_PERCENT\s*=\s*([0-9.]+)/m) || [])[1]);
  const bandBad = [];
  for (const lang of langs) {
    for (const b of [band, 13]) {
      const s = restartStates();
      s[`${ADVISOR_PFX}_model_restart_advisor`].attributes.refit.band_percent = b;
      const c = new Card();
      c.setConfig({ type: "custom:heatpump-optimizer-card" });
      c.hass = { states: s, language: lang, callService: async () => {} };
      c._onCardClick({});
      c.dialog.page = "advisor";
      c._render();
      const html = collect(c.shadowRoot).join("\n");
      if (!html.includes(`±${b} %`) || !tbl[lang]["advisor.refit_detail"].includes("±{band} %")) bandBad.push(`${lang} band ${b}`);
    }
  }
  check("user text: the refit row states the band_percent the refit publishes, in every card language",
    Number.isFinite(band) && bandBad.length === 0, `REFIT_BAND_PERCENT ${band}; wrong: ${bandBad.join(", ")}`);
  // 5. The opt-in rows: the options page turns the price of a degree on, but
  // no page turns the wood, fuse or frequency advisor on. Each is a sensor
  // created disabled (sensor.py's `_attr_entity_registry_enabled_default =
  // False` in its class). So those rows say to enable the sensor, and the
  // degree row does not. The classes are named here: the card's ids are not
  // sensor keys.
  const sensorPy = read("sensor.py");
  const offByDefault = (cls) => {
    const at = sensorPy.indexOf(`class ${cls}(`);
    const next = sensorPy.indexOf("\nclass ", at + 1);
    return at >= 0 && /_attr_entity_registry_enabled_default = False/.test(sensorPy.slice(at, next < 0 ? undefined : next));
  };
  const optClass = { wood: "WoodBurnAdvisorSensor", fuse: "MonthlyPeakSensor", frequency: "FrequencyAdvisorSensor" };
  const optInIds = fn("ADVISOR_OPT_IN");
  const optBad = [];
  for (const id of optInIds) if (!offByDefault(optClass[id])) optBad.push(`${id}: ${optClass[id]} is not disabled by default`);
  for (const lang of langs) {
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    // Price tiles off, so the degree row is offered too: the note's control.
    const st = inboxStates();
    st[`${ADVISOR_PFX}_optimization_score`].attributes.price_tiles = {};
    c.hass = { states: st, language: lang, callService: async () => {} };
    c._onCardClick({});
    c.dialog.page = "advisor";
    c._render();
    const rowsHtml = collect(c.shadowRoot).join("\n").split('class="fact-inbox-row');
    const note = fn("esc")(tbl[lang]["advisor.optin_sensor_off"]);
    for (const id of ["degree", ...optInIds]) {
      const row = rowsHtml.find((r) => r.includes(fn("esc")(tbl[lang][`advisor.optin_${id}`])));
      if (row === undefined) { optBad.push(`${lang} ${id}: no row`); continue; }
      if (row.includes(note) !== optInIds.includes(id)) optBad.push(`${lang} ${id}: note ${row.includes(note)}`);
    }
  }
  check("user text: an opt-in advisor whose sensor is off by default says to enable it, in every card language",
    optInIds.length === 3 && optBad.length === 0, optBad.join("; "));
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)); // back to English
}

// --- A failed service call reads in the viewer's language (D4-s3-01) -------
// Home Assistant rejects a call whose integration raised a translated
// exception with `message` already formatted from en.json, and the key that
// names it beside it (the websocket error's translation_domain,
// translation_key, translation_placeholders). The stub below is that shape,
// and `localize` is the frontend's over this integration's own translation
// files, so the check reads the shipped sv text, not a test literal.
{
  const serviceFailureText = fn("serviceFailureText");
  const trDir = path.join(testsDir, "..", "custom_components", "heatpump_optimizer", "translations");
  const tr = (lang) => JSON.parse(fs.readFileSync(path.join(trDir, `${lang}.json`), "utf8"));
  const fmtPh = (s, ph) => s.replace(/\{(\w+)\}/g, (m, k) => (ph && ph[k] !== undefined ? String(ph[k]) : m));
  const localizeOver = (lang) => (key, ph) => {
    const m = /^component\.heatpump_optimizer\.exceptions\.(\w+)\.message$/.exec(key);
    const e = m && (tr(lang).exceptions || {})[m[1]];
    return e ? fmtPh(e.message, ph) : "";
  };
  const KEY = "apply_topology_unsupported";
  const PH = { layout: "two_tank_valve", requirement: "a wood tank" };
  const enText = fmtPh(tr("en").exceptions[KEY].message, PH);
  const svText = fmtPh(tr("sv").exceptions[KEY].message, PH);
  const haError = () => Object.assign(new Error(enText), {
    code: "home_assistant_error", translation_domain: "heatpump_optimizer",
    translation_key: KEY, translation_placeholders: PH });
  const sv = { localize: localizeOver("sv") };
  check("failure text: a translated Home Assistant exception reads in the viewer's language",
    svText !== enText && serviceFailureText(sv, haError()) === svText,
    serviceFailureText(sv, haError()));
  check("failure text: a rejection with no translation key, or one localize cannot resolve, keeps its message",
    serviceFailureText(sv, new Error("Service call failed")) === "Service call failed" &&
      serviceFailureText({ localize: () => "" }, haError()) === enText &&
      serviceFailureText(null, haError()) === enText && serviceFailureText(sv, "boom") === "boom",
    "fallbacks");
  // The production route: the layout page's tank toggle, under sv, against a
  // rejecting apply_topology. The card asks the frontend for the exceptions
  // category once per language, before anything can fail.
  const c = mkSetup();
  const loads = [];
  const svHass = (extra) => ({
    states: c.hass.states, language: "sv", localize: localizeOver("sv"),
    loadBackendTranslation: (cat, dom) => { loads.push(`${cat}/${dom}`); return Promise.resolve(); },
    callService: async () => { throw haError(); }, ...(extra || {}),
  });
  c.hass = svHass();
  c.hass = svHass();
  await c.setup.persistTanks(true, false);
  const note = String(c.setup.note || "");
  check("failure text: a layout save failing under sv shows the sv exception and no en.json text",
    note.includes(svText) && !note.includes(enText) && loads.join() === "exceptions/heatpump_optimizer",
    `${note} | loads ${loads.join()}`);
  c.hass = { ...svHass(), language: "en" };
  check("failure text: a language switch asks for that language's exceptions once more",
    loads.length === 2, loads.join());
  build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true)); // back to English
}

// --- The recorded past is bounded by the pan's own reach (D9-s2-01) ---------
// A card left open on a wall dashboard is panned into the past once a day for
// 30 days. HistorySource may only hold what `ensure` can still be asked for
// (HISTORY_SPAN_MS), so its rows plateau and its covered chunks stay at the
// 48 h span's 4-5. The control is a twin source whose prune is a no-op,
// driven with the same calls. Everything the window can still show reads the
// same from both, so the bound drops nothing a user sees. That includes the
// mode band and the held samples at the window's left edge: each series keeps
// its last row before the cut.
{
  const HistorySource = fn("HistorySource");
  const SPAN = fn("HISTORY_SPAN_MS");
  const CHUNK = fn("HISTORY_CHUNK_MS");
  const DAY = 24 * HOUR;
  const DAYS = 30;
  const T0 = FROZEN;
  let now = T0;
  const savedDate = ctx.Date;
  ctx.Date = class extends RealDate {
    constructor(...a) { super(...(a.length ? a : [now])); }
    static now() { return now; }
  };
  try {
    const api = historyApi(realisticHistory(T0 + (DAYS + 1) * DAY, { spanMs: (DAYS + 3) * DAY }));
    const states = withActuals(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
    const mkSource = () => new HistorySource({
      hass: { states, callApi: api.callApi },
      plan: { resolveEntity: (k) => (k === "space" ? DEFAULT_SPACE : k === "dhw" ? DEFAULT_DHW : null) },
      renderForced() {},
    });
    const hs = mkSource();
    const keepAll = mkSource();
    keepAll.prune = () => {};
    const rows = (s) => Object.values(s.log).reduce((n, a) => n + a.length, 0) + s.actionLog.length + s.seen.size;
    const byDay = [];
    for (let d = 1; d <= DAYS; d++) {
      now = T0 + d * DAY;
      for (let step = 0; step < 4; step++) {
        for (const s of [hs, keepAll]) s.ensure(now - 10 * HOUR, now);
        await flushHistory();
        now += 15 * 60000;
      }
      byDay.push({ rows: rows(hs), covered: hs.covered.size, chunks: hs.chunks.size, oldest: Math.min(...hs.chunks.keys()) });
    }
    const live = now - 15 * 60000;
    const cutMs = Math.floor((live - SPAN) / CHUNK) * CHUNK;
    const day10 = byDay[9], day30 = byDay[DAYS - 1];
    // `chunks` is read on its own: it is a separate Map from `covered`, and
    // `prune` drops each of them by its own loop.
    check("history: a card panned daily for 30 days holds no more than the 48 h span's chunks, and its rows plateau",
      day30.covered <= 5 && day30.chunks <= 5 && day30.chunks === day10.chunks &&
        day30.oldest >= Math.floor((live - SPAN) / CHUNK) &&
        day30.rows === day10.rows && !hs.unavailable && keepAll.chunks.size > 5,
      `covered ${day30.covered}, chunks day 10 ${day10.chunks} -> day 30 ${day30.chunks} (unpruned twin ${keepAll.chunks.size}), ` +
      `rows day 10 ${day10.rows} -> day 30 ${day30.rows}, unpruned twin ${rows(keepAll)}`);
    const shown = (s) => {
      const o = s.overlays() || { space: [], dhw: [], solar: [] };
      return JSON.stringify(Object.fromEntries(Object.entries(o).map(([k, pts]) =>
        [k, pts.filter((p) => Date.parse(p.t) >= cutMs)])));
    };
    const edgeModes = [cutMs, live - SPAN, live - SPAN + HOUR].map((t) => [hs.modeAt(t), keepAll.modeAt(t)]);
    check("history: the bound drops nothing the window can show -- every overlay point and the mode at its left edge match an unpruned source",
      shown(hs) === shown(keepAll) && edgeModes.every(([a, b]) => a === b && a !== null) &&
        Object.values(hs.log).every((a) => !a.length || a[0].t < cutMs) && hs.actionLog[0].t < cutMs,
      `modes ${JSON.stringify(edgeModes)}; first rows ${Object.values(hs.log).map((a) => a.length && a[0].t - cutMs).join(",")}`);
  } finally { ctx.Date = savedDate; }
}

// --- The boost row (R11-OWNER-BOOST-DURATION) -------------------------------
// Pills that start a boost of that length, a countdown with +1 h and Stop,
// read off this card's own boost switches and written through `set_boost`
// with this card's entry id. Null control throughout: the same plan with no
// boost switch draws no row.
{
  const DHW_SW = "switch.heat_pump_optimizer_dhw_boost";
  const SPACE_SW = "switch.heat_pump_optimizer_boost_space";
  // The card's own clock: the rig's context may freeze its Date.
  const now = vm.runInContext("Date.now()", ctx);
  const running = (hours, startedAgoMin) => {
    const start = now - startedAgoMin * 60000;
    return { state: "on", attributes: { started_at: new Date(start).toISOString(),
      finishes_at: new Date(start + hours * 3600000).toISOString(), duration: `${hours}:00:00` } };
  };
  const withBoost = (extra) => ({ ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true), ...extra });
  const dump = (c) => collect(c.shadowRoot).join("\n");
  const rowsOf = (c) => [...dump(c).matchAll(/data-boost-row="(\w+)" data-boost-state="(\w+)"/g)].map((m) => `${m[1]}:${m[2]}`);
  const flush = () => new Promise((r) => setTimeout(r, 0));
  const wired = (states, { reject = null, config, ws = async () => ({ config_entry_id: "E1" }) } = {}) => {
    const c = build(states, config);
    const calls = [];
    c._hass.callWS = ws;
    c._hass.callService = async (domain, service, data) => {
      calls.push({ domain, service, data });
      if (reject) throw reject;
    };
    return { c, calls };
  };
  const click = (c, sel) => {
    const btn = c.shadowRoot.querySelector(sel);
    if (btn) btn.dispatchEvent({ type: "click", stopPropagation() {} });
    return btn;
  };

  const bare = build(mkStates(DEFAULT_SPACE, DEFAULT_DHW, true));
  check("boost: no boost switch, no row (null control)", !/boost-strip|boost-style|data-boost/.test(dump(bare)));
  const off = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} }, [SPACE_SW]: { state: "off", attributes: {} } }));
  check("boost: both switches off draw two rows of the four pills 2, 4, 6 and 8 h",
    JSON.stringify(rowsOf(off)) === JSON.stringify(["dhw:off", "space:off"])
    && [...dump(off).matchAll(/data-boost-minutes="(\d+)"/g)].map((m) => m[1]).join(",") === "120,240,360,480,120,240,360,480",
    JSON.stringify(rowsOf(off)));
  check("boost: the pills are one labelled group, each named for its length",
    /role="group" aria-labelledby="hpo-boost-dhw"/.test(dump(off)) && /aria-label="Boost hot water for 4 hours"/.test(dump(off)));
  const hidden = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }), { show_boost: false });
  check("boost: show_boost false hides the row", !/data-boost-row/.test(dump(hidden)));
  const spaceOnly = build(withBoost({ [SPACE_SW]: { state: "off", attributes: {} } }));
  check("boost: a row per switch the entry has", JSON.stringify(rowsOf(spaceOnly)) === JSON.stringify(["space:off"]));

  // The device fallback: a boost switch renamed off the twin id is found on
  // the plan sensor's own device, never on another entry's.
  const renamed = withBoost({ "switch.tank_rush": { state: "off", attributes: {} },
    "switch.other_house_boost_space": { state: "off", attributes: {} } });
  const byDevice = build(renamed);
  byDevice.hass = { states: renamed, entities: {
    [DEFAULT_SPACE]: { entity_id: DEFAULT_SPACE, device_id: "dev-1" },
    "switch.tank_rush": { entity_id: "switch.tank_rush", device_id: "dev-1", translation_key: "dhw_boost" },
    "switch.other_house_boost_space": { entity_id: "switch.other_house_boost_space", device_id: "dev-2", translation_key: "boost_space" } } };
  check("boost: a renamed switch is found on the plan sensor's device, another entry's is not",
    JSON.stringify(rowsOf(byDevice)) === JSON.stringify(["dhw:off"]), JSON.stringify(rowsOf(byDevice)));

  // A pill press: "starting" at once, then set_boost with duration and entry_id.
  {
    const { c, calls } = wired(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }));
    const btn = click(c, '[data-boost-minutes="240"]');
    check("boost: the pressed pill reads starting before the switch turns on",
      btn && JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:starting"]) && /aria-busy="true"/.test(dump(c)));
    await flush();
    check("boost: a pill sends set_boost with duration 240 and this card's entry_id",
      calls.length === 1 && calls[0].service === "set_boost"
      && JSON.stringify(calls[0].data) === JSON.stringify({ channel: "dhw", duration: 240, entry_id: "E1" }),
      JSON.stringify(calls));
    check("boost: a tap never opens the dialog", !c.dialog.expanded);
    c.hass = { ...c._hass, states: withBoost({ [DHW_SW]: running(4, 0) }) };
    check("boost: the switch reading on ends starting", JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:running"]));
    c.boostStrip.disconnect();
  }
  // A refused call clears starting at once and shows the reason.
  {
    const refusal = Object.assign(new Error("No hot water"), { translation_domain: "heatpump_optimizer",
      translation_key: "boost_no_hot_water", translation_placeholders: { entry_ids: "E1" } });
    const { c } = wired(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }), { reject: refusal });
    click(c, '[data-boost-minutes="120"]');
    await flush();
    await flush();
    check("boost: a refused call drops starting at once and shows its reason",
      JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:off"]) && /class="boost-line">No hot water</.test(dump(c)),
      JSON.stringify(rowsOf(c)));
    check("boost: the refusal leaves no pending timer", Object.keys(c.boostStrip.pending).length === 0);
  }
  // No entry id, no call: `set_boost` without `entry_id` acts on every loaded
  // entry, so a registry that rejects, or answers with no config entry, refuses
  // the tap on the row instead. Driven for a pill, +1 h and Stop; the null
  // control is the wired registry above, whose pill does send.
  for (const [why, ws] of [
    ["a rejecting registry", async () => { throw new Error("registry down"); }],
    ["a registry entry with no config entry", async (m) => ({ entity_id: m.entity_id, config_entry_id: null })],
  ]) {
    const { c, calls } = wired(withBoost({ [DHW_SW]: { state: "off", attributes: {} } }), { ws });
    click(c, '[data-boost-minutes="480"]');
    await flush();
    await flush();
    check(`boost: with ${why}, a pill sends no set_boost, drops starting and says why`,
      calls.length === 0 && JSON.stringify(rowsOf(c)) === JSON.stringify(["dhw:off"])
      && /class="boost-line">This card cannot tell which heat pump it belongs to/.test(dump(c))
      && Object.keys(c.boostStrip.pending).length === 0,
      JSON.stringify({ calls, rows: rowsOf(c) }));
    const run = wired(withBoost({ [SPACE_SW]: running(4, 60) }), { ws });
    click(run.c, '[data-boost-extend="space"]');
    await flush();
    click(run.c, '[data-boost-stop="space"]');
    await flush();
    await flush();
    check(`boost: with ${why}, +1 h and Stop send no set_boost`,
      run.calls.length === 0 && /class="boost-line">This card cannot tell/.test(dump(run.c)),
      JSON.stringify(run.calls));
    run.c.boostStrip.disconnect();
  }
  // Running: countdown, bar, +1 h sends extend 60, Stop sends active false.
  {
    const { c, calls } = wired(withBoost({ [SPACE_SW]: running(4, 60) }));
    const d = dump(c);
    check("boost: a running boost shows the time left and its end, as a timer",
      /role="timer" data-boost-left="space">3 h left · until /.test(d), d.match(/data-boost-left[^<]*/)?.[0]);
    check("boost: the bar starts at the share left", /data-boost-bar="space" style="width:75\.0%"/.test(d));
    click(c, '[data-boost-extend="space"]');
    await flush();
    click(c, '[data-boost-stop="space"]');
    await flush();
    check("boost: +1 h sends extend 60 and Stop sends active false, both scoped to the entry",
      JSON.stringify(calls.map((x) => x.data)) === JSON.stringify([
        { channel: "space", extend: 60, entry_id: "E1" }, { channel: "space", active: false, entry_id: "E1" }]),
      JSON.stringify(calls));
    check("boost: a running boost ticks every 30 s and the tick stops at disconnect",
      [...intervals.values()].length > 0 && (c.boostStrip.disconnect(), c.boostStrip._tick === null));
  }
  const capped = build(withBoost({ [SPACE_SW]: running(7.5, 10) }));
  check("boost: +1 h is disabled within an hour of the eight-hour maximum",
    /data-boost-extend="space" disabled/.test(dump(capped)));
  capped.boostStrip.disconnect();
  const ended = build(withBoost({ [DHW_SW]: { state: "on", attributes: {
    started_at: new Date(now - 3 * 3600000).toISOString(), finishes_at: new Date(now - 60000).toISOString(), duration: "2:00:00" } } }));
  check("boost: past its end, still on, the row reads Ending with Stop and no +1 h",
    JSON.stringify(rowsOf(ended)) === JSON.stringify(["dhw:expiring"]) && /Ending…/.test(dump(ended))
    && /data-boost-stop="dhw"/.test(dump(ended)) && !/data-boost-extend/.test(dump(ended)));
  const blocked = build(withBoost({ [DHW_SW]: { state: "off", attributes: {} },
    "switch.heat_pump_optimizer_block_dhw": { state: "on", attributes: {} },
    [SPACE_SW]: { state: "off", attributes: {} },
    "switch.heat_pump_optimizer_optimizer_active": { state: "on", attributes: { mode: "boost" } } }));
  check("boost: a live block and the global boost mode each show a line on their row",
    /Hot water is blocked; a boost lifts the block/.test(dump(blocked))
    && /Boost mode is on for the whole plan/.test(dump(blocked)));
  const sv = build(withBoost({ [SPACE_SW]: running(4, 60) }));
  sv.hass = { states: withBoost({ [SPACE_SW]: running(4, 60) }), language: "sv-SE" };
  check("boost: the row speaks the frontend's language", /Värmeboost/.test(dump(sv)) && /kvar · till/.test(dump(sv)));
  sv.boostStrip.disconnect();
  sv.hass = { states: withBoost({ [SPACE_SW]: running(4, 60) }), language: "en" };
  const tables = vm.runInContext("STRINGS", ctx);
  const boostKeys = Object.keys(tables.en).filter((k) => k.startsWith("boost.") || k === "editor.show_boost");
  check("boost: every boost key is in en, sv and de",
    boostKeys.length >= 14 && ["sv", "de"].every((l) => boostKeys.every((k) => typeof tables[l][k] === "string")),
    boostKeys.join(","));

  // The block row: a third panel under the boosts over both block switches,
  // written through `set_boost` with channel "all" and block true.
  const BLK_SPACE = "switch.heat_pump_optimizer_block_space";
  const BLK_DHW = "switch.heat_pump_optimizer_block_dhw";
  const idle = { state: "off", attributes: {} };
  const blkOff = build(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: idle }));
  check("block: the space block switch draws a third row of the pills 2, 4, 6 and 8 h",
    JSON.stringify(rowsOf(blkOff)) === JSON.stringify(["block:off"])
    && [...dump(blkOff).matchAll(/data-boost-minutes="(\d+)"/g)].map((m) => m[1]).join(",") === "120,240,360,480"
    && />Block</.test(dump(blkOff)) && /Heating, cooling and hot water/.test(dump(blkOff)), JSON.stringify(rowsOf(blkOff)));
  const blkUnder = build(withBoost({ [DHW_SW]: idle, [SPACE_SW]: idle, [BLK_SPACE]: idle }));
  check("block: the row is drawn under the two boost rows, naming heating and cooling with no hot-water block",
    JSON.stringify(rowsOf(blkUnder)) === JSON.stringify(["dhw:off", "space:off", "block:off"])
    && /Heating and cooling/.test(dump(blkUnder)) && !/Heating, cooling and hot water/.test(dump(blkUnder)), JSON.stringify(rowsOf(blkUnder)));
  check("block: no space block switch, no block row (null control)",
    !/data-boost-row="block"/.test(dump(build(withBoost({ [BLK_DHW]: idle, [SPACE_SW]: idle })))));
  check("block: show_boost false hides it", !/data-boost-row/.test(dump(build(withBoost({ [BLK_SPACE]: idle }), { show_boost: false }))));
  {
    const { c, calls } = wired(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: idle }));
    click(c, '[data-boost-minutes="240"]');
    check("block: the pressed pill reads starting", JSON.stringify(rowsOf(c)) === JSON.stringify(["block:starting"]));
    await flush();
    check("block: the 4 h pill sends set_boost channel all, block true, duration 240 and the entry_id",
      calls.length === 1 && calls[0].service === "set_boost"
      && JSON.stringify(calls[0].data) === JSON.stringify({ channel: "all", block: true, duration: 240, entry_id: "E1" }),
      JSON.stringify(calls));
    c.boostStrip.disconnect();
  }
  {
    const { c, calls } = wired(withBoost({ [BLK_SPACE]: running(4, 60), [BLK_DHW]: running(2, 60) }));
    const d = dump(c);
    check("block: running shows the later end as a countdown with its bar",
      /role="timer" data-boost-left="block">3 h left · until /.test(d) && /data-boost-bar="block" style="width:75\.0%"/.test(d),
      d.match(/data-boost-left[^<]*/)?.[0]);
    check("block: both switches on, no not-blocked line", !/is not blocked/.test(d));
    click(c, '[data-boost-extend="block"]');
    await flush();
    click(c, '[data-boost-stop="block"]');
    await flush();
    check("block: +1 h sends extend 60 and Stop sends active false",
      JSON.stringify(calls.map((x) => x.data)) === JSON.stringify([
        { channel: "all", block: true, extend: 60, entry_id: "E1" },
        { channel: "all", block: true, active: false, entry_id: "E1" }]), JSON.stringify(calls));
    c.boostStrip.disconnect();
  }
  const blkCapped = build(withBoost({ [BLK_SPACE]: running(7.5, 10) }));
  check("block: +1 h is disabled within an hour of the maximum", /data-boost-extend="block" disabled/.test(dump(blkCapped)));
  blkCapped.boostStrip.disconnect();
  {
    const one = build(withBoost({ [BLK_SPACE]: { ...running(4, 60), attributes: { ...running(4, 60).attributes,
      block_release: "frost floor", cooling_not_blocked: true } }, [BLK_DHW]: idle }));
    const d = dump(one);
    check("block: only heating blocked names hot water as not blocked", /Hot water is not blocked/.test(d) && !/Heating is not blocked/.test(d));
    check("block: a block_release shows a held-off line", /class="boost-line">Held off: frost floor</.test(d));
    check("block: cooling_not_blocked shows the cooling line",
      /Cooling continues: no supply switch is configured/.test(d));
    one.boostStrip.disconnect();
    const dhwOnly = build(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: running(4, 60) }));
    check("block: only hot water blocked names heating as not blocked",
      /Heating is not blocked/.test(dump(dhwOnly)) && !/Held off|Cooling continues/.test(dump(dhwOnly)));
    dhwOnly.boostStrip.disconnect();
  }
  {
    const blockKeys = ["boost.block", "boost.block_sub", "boost.block_sub_nodhw", "boost.start_block",
      "boost.free_dhw", "boost.free_space", "boost.held", "boost.cooling_continues"];
    check("block: every new key is in en, sv and de",
      ["en", "sv", "de"].every((l) => blockKeys.every((k) => typeof tables[l][k] === "string")), blockKeys.join(","));
  }
}

// --- the heat price series (#4167, requested by rasenschachmatt) ------------
// Price over the COP the plan priced each step's heat at, one series per
// channel, published per forecast row as `heat_price`; hidden until asked for.
{
  const clearStore = () => { for (const k of Object.keys(store)) delete store[k]; };
  const defs = vm.runInContext("SERIES_DEFS", ctx);
  const hp = defs.filter((d) => d.key === "heat_space" || d.key === "heat_dhw");
  check("heat price: two price-panel series read heat_price and one reads heat_source_price, hidden by default (#4167, #4001)",
    hp.length === 2 && hp.every((d) => d.axis === "price" && d.panel === "price" && d.field === "heat_price"
      && d.hiddenByDefault === true && d.chipNeedsData === true)
    && hp[0].sensor === "space" && hp[1].sensor === "dhw"
    && defs.filter((d) => d.hiddenByDefault || d.chipNeedsData).length === 3,
    JSON.stringify(hp));
  check("heat price: the fixture plan carries a heat price on both channels",
    plan.space_plan.forecast.some((r) => typeof r.heat_price === "number")
    && plan.dhw_plan.forecast.some((r) => typeof r.heat_price === "number"));

  // Rows as the base published them: no heat_price key at all.
  const strip = (rows, keep) => rows.map((r) => {
    const o = { ...r };
    if (keep === undefined) delete o.heat_price; else o.heat_price = keep(o.heat_price);
    return o;
  });
  const statesWith = (space, dhw) => {
    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes, forecast: space } };
    st[DEFAULT_DHW] = { ...st[DEFAULT_DHW], attributes: { ...st[DEFAULT_DHW].attributes, forecast: dhw } };
    return st;
  };
  const vis = (c) => Object.fromEntries((c._series || []).map((x) => [x.key, x.visible]));
  const has = (c) => Object.fromEntries((c._series || []).map((x) => [x.key, x.hasData]));

  clearStore();
  const plainStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const dflt = build(plainStates);
  check("heat price: with no series config both series load hidden and every other series visible",
    vis(dflt).heat_space === false && vis(dflt).heat_dhw === false && has(dflt).heat_space === true
    && defs.filter((d) => !d.hiddenByDefault).every((d) => vis(dflt)[d.key] === true),
    JSON.stringify(vis(dflt)));

  // NULL CONTROL: hidden (the default), the card renders byte-identically to a
  // plan whose rows carry no heat price at all -- the fork's payload.
  clearStore();
  const base = build(statesWith(strip(plan.space_plan.forecast), strip(plan.dhw_plan.forecast)));
  clearStore();
  const head = build(plainStates);
  const baseDump = collect(base.shadowRoot).join("\n");
  const headDump = collect(head.shadowRoot).join("\n");
  check("heat price null control: hidden, the card renders byte-identically to rows without a heat price",
    baseDump === headDump && !/data-key="heat_/.test(headDump), `${baseDump.length} vs ${headDump.length}`);
  const baseLegend = expandedDump(base), headLegend = expandedDump(head);
  const chipKeys = (d) => [...d.matchAll(/<button[^>]*class="(chip[^"]*)"[^>]*data-key="([^"]+)"/g)].map((m) => `${m[2]}:${m[1]}`);
  check("heat price: the legend gains exactly the two off chips, every existing chip unchanged",
    JSON.stringify(chipKeys(headLegend)) === JSON.stringify(chipKeys(baseLegend).concat(["heat_space:chip off", "heat_dhw:chip off"])),
    `${chipKeys(baseLegend)} | ${chipKeys(headLegend)}`);
  check("heat price: the chip names the unit per kWh of heat and what the figure leaves out",
    /title="Heat price, heating \(SEK\/kWh heat\) – Electricity price ÷ planned COP at the start of the step, before part-load losses\."/.test(headLegend),
    (headLegend.match(/title="Heat price[^"]*"/) || [""])[0]);

  clearStore();
  const on = build(plainStates, { series: { heat_space: true } });
  const onSvg = collect(on.shadowRoot).join("\n");
  const spacePaths = onSvg.match(/<path class="series" data-key="heat_space"[^>]*>/g) || [];
  check("heat price: series.heat_space true draws the space line alone, a stroke with no area fill",
    vis(on).heat_space === true && vis(on).heat_dhw === false && spacePaths.length > 0
    && spacePaths.every((p) => /fill="none"/.test(p) && /stroke="var\(--hpo-series-heat_space/.test(p))
    && !/data-key="heat_dhw"/.test(onSvg),
    spacePaths.slice(0, 2).join(" "));
  clearStore();
  const both = build(plainStates, { series: { heat_space: true, heat_dhw: true } });
  const dhwPaths = collect(both.shadowRoot).join("\n").match(/<path class="series" data-key="heat_dhw"[^>]*>/g) || [];
  check("heat price: the hot-water line is dashed 2 2",
    dhwPaths.length > 0 && dhwPaths.every((p) => /stroke-dasharray="2 2"/.test(p)), dhwPaths.slice(0, 1).join(""));
  clearStore();
  const off = build(plainStates, { series: { heat_space: false, price: false } });
  check("heat price: series false keeps it hidden; an existing key's false still hides that key",
    vis(off).heat_space === false && vis(off).price === false && vis(off).heat_dhw === false && vis(off).solar === true,
    JSON.stringify(vis(off)));
  clearStore();
  const stored = build(plainStates, { series: { heat_space: true } });
  stored.legend.onChipClick({ currentTarget: { getAttribute: (k) => (k === "data-key" ? "heat_space" : null) } });
  const reloaded = build(plainStates, { series: { heat_space: true } });
  check("heat price: a chip click is stored and wins over the config on reload",
    vis(stored).heat_space === false && vis(reloaded).heat_space === false, JSON.stringify(vis(reloaded)));
  clearStore();

  // Chip absent where the install has no such price: no hot-water channel or
  // a combi store (DHW rows all null), and cooling (every row null).
  const noDhw = build(statesWith(plan.space_plan.forecast, strip(plan.dhw_plan.forecast, () => null)));
  const noDhwLegend = expandedDump(noDhw);
  check("heat price: no hot-water price drops the hot-water chip and keeps the space chip",
    !/data-key="heat_dhw"/.test(noDhwLegend) && /data-key="heat_space"/.test(noDhwLegend)
    && /data-key="dhw_temp"/.test(noDhwLegend));
  clearStore();
  const cooling = build(statesWith(strip(plan.space_plan.forecast, () => null), strip(plan.dhw_plan.forecast, () => null)),
    { series: { heat_space: true, heat_dhw: true } });
  const coolingDump = expandedDump(cooling) + collect(cooling.shadowRoot).join("\n");
  check("heat price: with no heat price on any row (cooling) neither chip nor line is drawn, even when asked for",
    !/data-key="heat_/.test(coolingDump) && has(cooling).heat_space === false, JSON.stringify(has(cooling)));
  clearStore();

  check("heat price: the unit is the price's currency per kWh of heat",
    dflt.plan.seriesUnit(hp[0]) === "SEK/kWh heat" && dflt.plan.seriesUnit(defs.find((d) => d.key === "price")) === "SEK/kWh",
    dflt.plan.seriesUnit(hp[0]));
  const tables = vm.runInContext("STRINGS", ctx);
  const hpKeys = ["series.heat_space", "series.heat_dhw", "series.heat_note", "series.heat_unit"];
  check("heat price: every language the card carries names both series, the note and the unit",
    Object.keys(tables).length >= 3 && Object.values(tables).every((t) => hpKeys.every((k) => typeof t[k] === "string" && t[k].length > 0)),
    Object.keys(tables).join(","));

  // The editor: both toggles start off; turning one on stores `true`, leaving
  // them off stores nothing, and the base's "only false" rule holds for the rest.
  const ed2 = new (ctx.customElements.get("heatpump-optimizer-card-editor"))();
  ed2.hass = { states: {}, language: "en" };
  ed2.setConfig(Card.getStubConfig());
  const form2 = ed2.querySelector("ha-form");
  let fired2 = null;
  ed2.addEventListener("config-changed", (ev) => { fired2 = ev.detail.config; });
  const startOff = form2.data.series.heat_space === false && form2.data.series.heat_dhw === false && form2.data.series.price === true;
  form2.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
    ...form2.data, series: { ...form2.data.series, heat_space: true, solar: false } } } }));
  const onSaved = fired2 && fired2.series;
  ed2.setConfig(fired2);
  const roundTrip = form2.data && ed2.querySelector("ha-form").data.series.heat_space === true;
  form2.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
    ...ed2.querySelector("ha-form").data, series: { ...ed2.querySelector("ha-form").data.series, heat_space: false, solar: true } } } }));
  check("heat price editor: toggles start off, on stores true and survives a round trip, off stores nothing",
    startOff && onSaved && onSaved.heat_space === true && onSaved.solar === false && !("heat_dhw" in onSaved)
    && !("price" in onSaved) && roundTrip && fired2 && fired2.series === undefined,
    JSON.stringify({ onSaved, after: fired2 && fired2.series }));
}

// --- R11-OWNER-SCENARIO-SAVINGS ---------------------------------------------------------
{
  const clearStore = () => { for (const k of Object.keys(store)) delete store[k]; };
  clearStore();
  const baseSt = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const plainRows = [
    { month: "2026-10", baseline_sek: 1000.0, actual_sek: 700.0, savings_sek: 300.0, savings_pct: 30, estimated: false },
  ];
  const offSt = {
    ...baseSt,
    "sensor.heat_pump_optimizer_monthly_savings": { state: "300.0", attributes: { unit_of_measurement: "SEK", savings_months: plainRows } },
  };
  const offCard = build(offSt, { title: "scen-off" });
  offCard.dialog.open();
  offCard.dialog.page = "savings";
  offCard._sig = null;
  offCard._render();
  const offHtml = offCard.shadowRoot.innerHTML;
  check("R11-SCEN card null: inactive install keeps 5-col table, zero scenario chip or note",
    offCard.shadowRoot.querySelectorAll(".savings-table thead th").length === 5
    && !/data-scenario-toggle/.test(offHtml)
    && !/savings-scenario-note/.test(offHtml),
    offHtml.slice(0, 200));

  // Editor null control (N2): inactive omits show_scenario_savings from schema and data
  const edOff = new (ctx.customElements.get("heatpump-optimizer-card-editor"))();
  edOff.hass = { states: offSt, language: "en" };
  edOff.setConfig(Card.getStubConfig());
  const edOffForm = edOff.querySelector("ha-form");
  check("R11-SCEN editor null (N2): inactive omits show_scenario_savings from editor schema & data",
    !edOffForm.schema.some((s) => s.name === "show_scenario_savings")
    && !("show_scenario_savings" in edOffForm.data));

  // Active scenario rows: 6th column, toggle chip persisted to localStorage, D2 partial badge, other_basis, counterfactual note + attribution
  const activeRows = [
    {
      month: "2026-09", baseline_sek: 800.0, actual_sek: 600.0, savings_sek: 200.0, savings_pct: 25, estimated: false,
      scenario_baseline_sek: null, scenario_actual_sek: null, scenario_savings_sek: null, scenario_savings_pct: null,
      scenario_coverage: 0.3, scenario_estimated: false, scenario_other_basis: true,
    },
    {
      month: "2026-10", baseline_sek: 1000.0, actual_sek: 700.0, savings_sek: 300.0, savings_pct: 30, estimated: false,
      scenario_baseline_sek: 1200.0, scenario_actual_sek: 840.0, scenario_savings_sek: 360.0, scenario_savings_pct: 30,
      scenario_coverage: 0.67, scenario_estimated: true, scenario_other_basis: false,
    },
  ];
  const onSt = {
    ...baseSt,
    "sensor.heat_pump_optimizer_monthly_savings": {
      state: "300.0",
      attributes: {
        unit_of_measurement: "SEK",
        savings_months: activeRows,
        scenario_savings: { source: "external_integration", template: "flat", label: "ha-nuclear-whatif", status: "ok" },
      },
    },
  };
  const onCard = build(onSt, { title: "scen-on" });
  onCard.dialog.open();
  onCard.dialog.page = "savings";
  onCard._sig = null;
  onCard._render();
  const onHtml = onCard.shadowRoot.innerHTML;
  const ths = [...onCard.shadowRoot.querySelectorAll(".savings-table thead th")];
  check("R11-SCEN card active: 6 columns, chip present, partial(67%), other_basis, counterfactual note & attribution",
    ths.length === 6
    && /Scenario savings \(SEK\)/.test(ths[5].textContent)
    && /data-scenario-toggle/.test(onHtml)
    && /partial \(67%\)/.test(onHtml)
    && /other scenario/.test(onHtml)
    && /hypothetical and counterfactual/i.test(onHtml)
    && /ha-nuclear-whatif/.test(onHtml),
    `ths=${ths.length}`);

  // Toggle chip hides 6th col & persists to localStorage `${storageKey}:scenario`
  onCard.shadowRoot.querySelector("[data-scenario-toggle]").dispatchEvent({ type: "click", stopPropagation() {} });
  const hiddenCard = build(onSt, { title: "scen-on" });
  hiddenCard.dialog.open();
  hiddenCard.dialog.page = "savings";
  hiddenCard._sig = null;
  hiddenCard._render();
  check("R11-SCEN toggle: clicking chip hides 6th col and persists under storageKey:scenario",
    hiddenCard.shadowRoot.querySelectorAll(".savings-table thead th").length === 5
    && store[`${hiddenCard.legend.storageKey(hiddenCard.config)}:scenario`] === "false");
  clearStore();

  // parseConfig validates show_scenario_savings (N14)
  let badCfgErr = "";
  try { build(onSt, { show_scenario_savings: "yes" }); } catch (e) { badCfgErr = e.message; }
  check("R11-SCEN parseConfig (N14): non-boolean show_scenario_savings throws localized error",
    /show_scenario_savings/.test(badCfgErr), badCfgErr);

  // Editor active exposes show_scenario_savings (N2)
  const edOn = new (ctx.customElements.get("heatpump-optimizer-card-editor"))();
  edOn.hass = { states: onSt, language: "en" };
  edOn.setConfig(Card.getStubConfig());
  check("R11-SCEN editor active: includes show_scenario_savings boolean",
    edOn.querySelector("ha-form").schema.some((s) => s.name === "show_scenario_savings"));

  // Warning status banner when unavailable/currency_mismatch even if savings_months is empty
  const warnSt = {
    ...baseSt,
    "sensor.heat_pump_optimizer_monthly_savings": {
      state: "unavailable",
      attributes: {
        savings_months: [],
        scenario_savings: { source: "external_integration", template: "flat", label: "ha-nuclear-whatif", status: "currency_mismatch" },
      },
    },
  };
  const warnCard = build(warnSt, { title: "scen-warn" });
  warnCard.dialog.open();
  warnCard.dialog.page = "savings";
  warnCard._sig = null;
  warnCard._render();
  check("R11-SCEN status banner: currency_mismatch warning renders",
    /currency differs/i.test(warnCard.shadowRoot.innerHTML));

  // 6-language STRINGS parity for all 10 new keys
  const tables = vm.runInContext("STRINGS", ctx);
  const scenKeys = [
    "savings.col_scenario_savings", "savings.toggle_scenario", "savings.scenario_estimated",
    "savings.scenario_other_basis", "savings.scenario_counterfactual_note",
    "savings.scenario_external_attribution", "savings.scenario_unavailable",
    "savings.scenario_currency_mismatch", "editor.show_scenario_savings", "errors.cfg_show_scenario_savings",
  ];
  check("R11-SCEN STRINGS parity: all 6 languages carry every scenario savings key",
    ["en", "sv", "de", "fi", "nb", "da"].every((l) => tables[l] && scenKeys.every((k) => typeof tables[l][k] === "string" && tables[l][k].length > 0)),
    Object.keys(tables).join(","));
}

// ---------------------------------------------------------------------------
// R11-OUTSIDE-HYBRID-SOURCE-P3C (#4001): card-equal diagnostic block test and
// price panel's third comparison series (heat_source) across all six languages.
// ---------------------------------------------------------------------------
console.log("\n-- R11-OUTSIDE-HYBRID-SOURCE-P3C: card-equal and price-panel third series");
{
  const defs = vm.runInContext("SERIES_DEFS", ctx);
  const hsDef = defs.find((d) => d.key === "heat_source");
  check("SERIES_DEFS defines heat_source on price panel, heat_unit axis, hidden with chipNeedsData",
    hsDef && hsDef.panel === "price" && hsDef.axis === "price" && hsDef.unitKey === "series.heat_unit"
    && hsDef.sensor === "space" && hsDef.field === "heat_source_price"
    && hsDef.hiddenByDefault === true && hsDef.chipNeedsData === true && Boolean(hsDef.dash),
    JSON.stringify(hsDef));

  const langs = ["en", "sv", "de", "fi", "nb", "da"];
  const trAll = vm.runInContext("STRINGS", ctx);
  const missingLangs = langs.filter((lg) => !trAll[lg] || !trAll[lg]["series.heat_source"] || !trAll[lg]["series.heat_source_note"]);
  check("card STRINGS include series.heat_source and series.heat_source_note in all six languages",
    missingLangs.length === 0, JSON.stringify(missingLangs));

  const clearStore = () => { for (const k of Object.keys(store)) delete store[k]; };
  const plainStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  const sp = plainStates["sensor.heat_pump_optimizer_plan_space_heating"];
  const withDiagOnly = {
    ...plainStates,
    "sensor.heat_pump_optimizer_plan_space_heating": {
      ...sp,
      attributes: {
        ...sp.attributes,
        hybrid_source: { status: "active", cost_per_kwh: 0.35, planned_source_kwh: 2.0, fuel_cost: 0.7 },
        setup_topology: { ...(sp.attributes.setup_topology || {}), hybrid_source: { modelled: true, cost: 0.35 } },
      },
    },
  };
  clearStore();
  const cPlain = build(plainStates);
  clearStore();
  const cDiag = build(withDiagOnly);
  const dumpPlain = collect(cPlain.shadowRoot).join("\n");
  const dumpDiag = collect(cDiag.shadowRoot).join("\n");
  check("card-equal: diagnostic hybrid_source block without heat_source_price renders identically",
    dumpPlain === dumpDiag && expandedDump(cPlain) === expandedDump(cDiag),
    `len plain=${dumpPlain.length} diag=${dumpDiag.length}`);

  const withSeries = {
    ...plainStates,
    "sensor.heat_pump_optimizer_plan_space_heating": {
      ...sp,
      attributes: {
        ...sp.attributes,
        forecast: sp.attributes.forecast.map((step) => ({ ...step, heat_source_price: 0.35 })),
      },
    },
  };
  clearStore();
  const cHas = build(withSeries, { series: { heat_source: true } });
  const srcPaths = collect(cHas.shadowRoot).join("\n").match(/<path class="series" data-key="heat_source"[^>]*>/g) || [];
  clearStore();
  const dfltHas = build(withSeries);
  const dDump = expandedDump(dfltHas);
  const dChips = [...dDump.matchAll(/<button[^>]*class="(chip[^"]*)"[^>]*data-key="([^"]+)"/g)].map((m) => `${m[2]}:${m[1]}`);
  check("price panel third series appears in dialog chips when heat_source_price exists and draws when enabled",
    srcPaths.length > 0 && /stroke-dasharray/.test(srcPaths[0])
    && dChips.includes("heat_source:chip off"),
    JSON.stringify({ paths: srcPaths.length, dChips }));
}

// --- AI setup assistant section on Setup tab (R11-AI-SETUP-ASSISTANT-P2) ---
{
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.setup_topology = {
    layout: "single_buffer",
    slots: [{ key: "indoor_temp_entity", label: "Indoor", role: "sensor", entity_id: "sensor.in" }],
  };
  const nonAdmin = new Card();
  nonAdmin.setConfig({ type: "custom:heatpump-optimizer-card" });
  nonAdmin.hass = { states: st, user: { is_admin: false }, callService: async () => ({}) };
  nonAdmin._onCardClick({});
  nonAdmin.dialog.page = "setup";
  nonAdmin._render();
  check("setup assistant section is hidden from non-admin users",
    !nonAdmin.shadowRoot.querySelector(".setup-assistant"));

  const calls = [];
  const adminCard = new Card();
  adminCard.setConfig({ type: "custom:heatpump-optimizer-card" });
  adminCard.hass = {
    states: st,
    user: { is_admin: true },
    callWS: async () => ({ config_entry_id: "01JASSISTANTENTRY" }),
    callService: async (domain, svc, data) => {
      calls.push([domain, svc, data]);
      if (svc === "export_tuning_brief") return { response: { prompt: "PROMPT <script>bad</script>" } };
      if (svc === "suggest_settings") {
        return {
          response: {
            accepted: [{ key: "price_weight", current: 1.0, value: 1.5, reason: "<b>safe</b>" }],
            refused: [{ key: "target_temp", reason_class: "not-suggestible" }],
            unchanged: [],
            staged: Boolean(data.stage),
          },
        };
      }
      return {};
    },
  };
  adminCard._onCardClick({});
  adminCard.dialog.page = "setup";
  adminCard._render();
  const exportBtn = adminCard.shadowRoot.querySelector(".asst-export");
  check("setup assistant section renders for admins with export, validate, apply",
    Boolean(exportBtn && adminCard.shadowRoot.querySelector(".asst-validate")
    && adminCard.shadowRoot.querySelector(".asst-apply")));
  await Promise.all((exportBtn._listeners.click || []).map((f) => f({ stopPropagation() {}, preventDefault() {} })));
  const briefEl = adminCard.shadowRoot.querySelector(".asst-brief");
  check("Show what is sent calls export_tuning_brief and HTML-escapes prompt",
    calls.some(([, svc]) => svc === "export_tuning_brief")
    && briefEl && !collect(adminCard.shadowRoot).join("\n").includes("<script>bad</script>"));
  adminCard._asstAnswer = '{"format":"hpo-suggest/1","items":[{"key":"price_weight","value":1.5,"reason":"ok"}]}';
  const validateBtn = adminCard.shadowRoot.querySelector(".asst-validate");
  await Promise.all((validateBtn._listeners.click || []).map((f) => f({ stopPropagation() {}, preventDefault() {} })));
  const applyBtn = adminCard.shadowRoot.querySelector(".asst-apply");
  check("validate renders table and enables apply button",
    Boolean(adminCard.shadowRoot.querySelector(".asst-table") && applyBtn
    && applyBtn.getAttribute("disabled") == null && (applyBtn._listeners.click || []).length > 0
    && calls.some(([, svc, d]) => svc === "suggest_settings" && d.stage === false)));
  await Promise.all((applyBtn._listeners.click || []).map((f) => f({ stopPropagation() {}, preventDefault() {} })));
  check("apply calls suggest_settings with stage true",
    calls.some(([, svc, d]) => svc === "suggest_settings" && d.stage === true));
}

// --- AI setup assistant: AI Task entity picker (R11-AI-SETUP-ASSISTANT-P3) ---
{
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.setup_topology = {
    layout: "single_buffer",
    slots: [{ key: "indoor_temp_entity", label: "Indoor", role: "sensor", entity_id: "sensor.in" }],
  };
  const stub = { stopPropagation() {}, preventDefault() {} };
  const fire = (el) => Promise.all((el._listeners.click || []).map((f) => f(stub)));
  const mk = (states, services) => {
    const calls = [];
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = {
      states, services, user: { is_admin: true },
      callWS: async () => ({ config_entry_id: "01JASSISTANTENTRY" }),
      callService: async (domain, svc, data) => {
        calls.push([domain, svc, data]);
        return { response: {
          accepted: [{ key: "price_weight", current: 1.0, value: 1.5, reason: "ok" }],
          refused: [], unchanged: [], staged: Boolean(data.stage) } };
      },
    };
    c._onCardClick({});
    c.dialog.page = "setup";
    c._render();
    return { c, calls };
  };
  const withAi = { ...st,
    "ai_task.b": { state: "unknown", attributes: { supported_features: 1 } },
    "ai_task.a": { state: "unknown", attributes: { supported_features: 3 } },
    "ai_task.img": { state: "unknown", attributes: { supported_features: 4 } } };
  const svc = { ai_task: { generate_data: {} } };

  const none = mk(st, {});
  check("AI Task picker hidden without the ai_task generate_data service",
    !none.c.shadowRoot.querySelector(".asst-ai-entity") && !none.c.shadowRoot.querySelector(".asst-ask"));
  const noSvc = mk(withAi, {});
  check("AI Task picker hidden with entities but no ai_task service",
    !noSvc.c.shadowRoot.querySelector(".asst-ask"));
  const noBit = mk({ ...st, "ai_task.img": withAi["ai_task.img"] }, svc);
  check("AI Task picker hidden with the service but no entity supporting generate data",
    !noBit.c.shadowRoot.querySelector(".asst-ask"));

  const { c, calls } = mk(withAi, svc);
  const sel = c.shadowRoot.querySelector(".asst-ai-entity");
  const html = collect(c.shadowRoot).join("\n");
  check("AI Task picker shown with service and capable entities, sorted, incapable omitted",
    Boolean(sel && c.shadowRoot.querySelector(".asst-ask") && c.shadowRoot.querySelector(".asst-note"))
    && html.indexOf("ai_task.a") !== -1 && html.indexOf("ai_task.a") < html.indexOf("ai_task.b")
    && !html.includes("ai_task.img"));

  await fire(c.shadowRoot.querySelector(".asst-ask"));
  const ask = calls.filter(([, s]) => s === "suggest_settings");
  check("Ask calls suggest_settings with exactly entry_id, ai_task_entity, stage false",
    ask.length === 1 && JSON.stringify(Object.keys(ask[0][2]).sort()) === '["ai_task_entity","entry_id","stage"]'
    && ask[0][2].ai_task_entity === "ai_task.a" && ask[0][2].stage === false && !("answer" in ask[0][2]));
  check("Ask renders the result and enables Apply",
    Boolean(c.shadowRoot.querySelector(".asst-table"))
    && c.shadowRoot.querySelector(".asst-apply").getAttribute("disabled") == null);

  await fire(c.shadowRoot.querySelector(".asst-apply"));
  const ap = calls.filter(([, s, d]) => s === "suggest_settings" && d.stage === true);
  const parsed = ap.length === 1 && JSON.parse(ap[0][2].answer);
  check("Apply after Ask sends the accepted items as answer text, stage true, no entity",
    ap.length === 1 && !("ai_task_entity" in ap[0][2]) && parsed.format === "hpo-suggest/1"
    && JSON.stringify(parsed.items) === JSON.stringify([{ key: "price_weight", value: 1.5, reason: "ok" }]));

  c._asstAnswer = '{"format":"hpo-suggest/1","items":[]}';
  await fire(c.shadowRoot.querySelector(".asst-validate"));
  await fire(c.shadowRoot.querySelector(".asst-apply"));
  const ap2 = calls.filter(([, s, d]) => s === "suggest_settings" && d.stage === true);
  check("a paste Validate after Ask returns Apply to the paste path",
    ap2.length === 2 && ap2[1][2].answer === c._asstAnswer && !("ai_task_entity" in ap2[1][2]));
}

// R11-HOTFIX-AI-ASK-SILENT: Ask returned in seconds with a result the owner
// never saw -- nothing changed while it ran, and the result rendered below the
// brief with an empty status. Every call now shows a busy state, and every
// terminal outcome writes a status line the card scrolls into view.
{
  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
  st[DEFAULT_SPACE].attributes.setup_topology = {
    layout: "single_buffer",
    slots: [{ key: "indoor_temp_entity", label: "Indoor", role: "sensor", entity_id: "sensor.in" }],
  };
  const stub = { stopPropagation() {}, preventDefault() {} };
  const fire = (el) => Promise.all((el._listeners.click || []).map((f) => f(stub)));
  const svc = { ai_task: { generate_data: {} } };
  const states = { ...st, "ai_task.a": { state: "unknown", attributes: { supported_features: 1 } } };
  const mk = (reply) => {
    const calls = [];
    const c = new Card();
    c.setConfig({ type: "custom:heatpump-optimizer-card" });
    c.hass = {
      states, services: svc, user: { is_admin: true },
      callWS: async () => ({ config_entry_id: "01JASSISTANTENTRY" }),
      callService: (domain, s, data) => { calls.push([domain, s, data]); return reply(s, data); },
    };
    c._onCardClick({});
    c.dialog.page = "setup";
    c._render();
    return { c, calls };
  };
  const q = (c, sel) => c.shadowRoot.querySelector(sel);
  const status = (c) => (q(c, ".asst-status") || {}).textContent || "";
  const btns = (c) => [...c.shadowRoot.querySelectorAll(".asst-btn"), q(c, ".asst-ai-entity")];
  const NP = Object.getPrototypeOf(q(mk(async () => ({})).c, ".asst-status"));
  const scrolls = [];
  NP.scrollIntoView = function (o) { scrolls.push([this.className, o && o.block]); };
  const res = (accepted, refused, unchanged) => ({ response: { accepted, refused, unchanged, staged: false } });
  const ITEM = { key: "price_weight", current: 1.0, value: 1.5, reason: "ok" };

  // In progress: the call is held open while the card is read.
  let release;
  const held = mk(() => new Promise((r) => { release = () => r(res([ITEM], [], [])); }));
  const askEl = q(held.c, ".asst-ask");
  const pending = fire(askEl);
  check("Ask in progress: every assistant button and the picker are disabled",
    btns(held.c).every((el) => el && el.disabled != null && el.disabled !== false),
    btns(held.c).map((el) => el && el.className + "=" + el.disabled).join(","));
  check("Ask in progress: the Ask button says it is working and the status names the entity",
    q(held.c, ".asst-ask").textContent === "Working…" && q(held.c, ".asst-ask").getAttribute("aria-busy") === "true"
    && status(held.c) === "Asking ai_task.a — this can take up to a minute…", status(held.c));
  await fire(askEl);
  check("Ask in progress: a second press makes no second call",
    held.calls.filter(([, s]) => s === "suggest_settings").length === 1);
  scrolls.length = 0;
  release();
  await pending;
  const kids = [...q(held.c, ".setup-assistant").children].map((el) => el.className);
  check("Ask result: the status names the count and the buttons are live again",
    status(held.c) === "Suggestions: 1 — review them below, then press Apply."
    && q(held.c, ".asst-ask").disabled == null && q(held.c, ".asst-ask").textContent === "Ask"
    && q(held.c, ".asst-apply").disabled == null && !q(held.c, ".asst-ai-entity").disabled, status(held.c));
  check("Ask result: the status sits above the table and is scrolled into view",
    kids.indexOf("asst-status") !== -1 && kids.indexOf("asst-status") < kids.indexOf("asst-table")
    && JSON.stringify(scrolls) === '[["asst-status","start"]]', `${kids} ${JSON.stringify(scrolls)}`);

  // Each outcome a reply can carry says which one it is.
  const outcomes = [
    ["accepted and refused", res([ITEM], [{ key: "target_temp", reason_class: "x" }], []),
      "Suggestions: 1, refused: 1 — review them below, then press Apply."],
    ["no usable item", res([], [{ key: "a", reason_class: "x" }, { key: "b", reason_class: "y" }], []),
      "No usable suggestion: all 2 were refused (listed below)."],
    ["nothing to change", res([], [], ["price_weight"]), "No changes to apply."],
    ["no item at all", res([], [], []), "The answer proposed no settings."],
  ];
  for (const [label, reply, want] of outcomes) {
    const o = mk(async () => reply);
    scrolls.length = 0;
    await fire(q(o.c, ".asst-ask"));
    check(`Ask outcome visible: ${label}`, status(o.c) === want && scrolls.length === 1, status(o.c));
  }
  // Every failure the action raises -- transport, timeout, unavailable entity,
  // unreadable answer -- reaches the status line, and the controls come back.
  for (const [label, msg] of [["timeout", "did not return a usable answer within 60 seconds"],
    ["unavailable", "No AI Task entity that can generate data is available"],
    ["unreadable", "could not be read as an hpo-suggest/1 JSON object"]]) {
    const o = mk(async () => { throw new Error(msg); });
    scrolls.length = 0;
    await fire(q(o.c, ".asst-ask"));
    check(`Ask failure visible: ${label}`,
      status(o.c).startsWith("Could not run assistant action:") && status(o.c).includes(msg)
      && scrolls.length === 1 && btns(o.c).filter((el) => el.className !== "asst-btn asst-apply").every((el) => !el.disabled)
      && !o.c._asstBusy, status(o.c));
  }
  delete NP.scrollIntoView;
}

// R11-OWNER-CARD-STARTUP-LOADING: the card says "loading" instead of an error
// while Home Assistant starts (phase 1) and while the first plan is solved
// (phase 3). Every doubt renders today's text byte for byte; the null
// controls assert that text exactly and the absence of every startup.* string.
{
  const SP = DEFAULT_SPACE, DH = DEFAULT_DHW;
  const START = {
    ha_starting: "Home Assistant is starting…", first_solve: "Calculating the first plan…",
    pill: "Planning…", pill_title: "The first plan is being calculated; it normally lands within one optimization interval.",
    waiting: "Waiting for the first plan.",
  };
  const noStartup = (d) => Object.values(START).every((t) => !d.includes(t));
  const iso = (ms) => new Date(ms).toISOString().replace("Z", "+00:00");
  const mk = (over) => ({ first_solve_pending_since: iso(FROZEN - 60e3), first_solve_pending_bound_s: 1800, ...over });
  const np = (kind, attrs) => ({ state: "no plan", attributes: { plan_kind: kind, friendly_name: kind,
    ...(kind === "space" ? { setup_topology: setupTopo() } : {}), ...attrs } });
  const restored = () => ({ state: "unavailable", attributes: { restored: true, supported_features: 0 } });
  const stOf = (space, dhw) => ({ ...(space ? { [SP]: space } : {}), ...(dhw ? { [DH]: dhw } : {}) });
  const dumpOf = (c) => collect(c.shadowRoot).join("\n");
  const cardOf = (states, coreState, hassExtra) => buildCard(Card, states, {},
    { ...(coreState === undefined ? {} : { config: { state: coreState } }), ...(hassExtra || {}) });
  // Today's strings, spelled out.
  const SPACE_NF = `Space heating: <code>${SP}</code> has no forecast attribute yet. It appears after the first optimization run.`;
  const DHW_NF = `DHW: <code>${DH}</code> has no forecast attribute yet. It appears after the first optimization run.`;
  const SPACE_MISSING = `Space heating: no entity found. Looked for <code>${SP}</code>. Check the entity id in Developer Tools &gt; States and set <code>space_entity</code> in the card config.`;
  const DHW_MISSING = `DHW: no entity found. Looked for <code>${DH}</code>. Check the entity id in Developer Tools &gt; States and set <code>dhw_entity</code> in the card config.`;
  const unavail = (label, id, s = "unavailable") => `${label}: <code>${id}</code> is ${s}.`;
  const today = (space, dhw) => `<div class="empty">No plan data available yet.<br>\n      ${space}<br>\n      ${dhw}</div>`;
  const pillOf = (d) => { const m = d.match(/<span class="status-pill tone-(\w+)" data-status="(\w+)"[^>]*>([^<]*)</);
    return m ? { tone: m[1], key: m[2], text: m[3] } : null; };
  const isToday = (name, d, space, dhw) => check(`startup null control ${name}: today's text, no startup text`,
    d.includes(today(space, dhw)) && noStartup(d), (/<div class="empty">[\s\S]{0,300}/.exec(d) || [d.slice(0, 200)])[0]);
  const phase3 = (over, dhw) => stOf(np("space", mk(over)), dhw === null ? null : (dhw || np("dhw", {})));
  const page = (c, name) => { if (!c.dialog.expanded) c.dialog.open(); c.dialog.page = name; c._render(); return dumpOf(c); };
  const count = (d, t) => d.split(t).length - 1;

  // Phase 1: Home Assistant itself is starting.
  for (const core of ["NOT_RUNNING", "STARTING"]) {
    const d = dumpOf(cardOf(stOf(restored(), restored()), core));
    check(`startup phase 1 (${core}, both restored): the body says Home Assistant is starting, DHW line suppressed`,
      d.includes(`<div class="empty">${START.ha_starting}</div>`) && !d.includes("No plan data") && !d.includes("<code>")
      && !pillOf(d), d.slice(0, 300));
  }
  const d1 = dumpOf(cardOf({}, "STARTING"));
  check("startup phase 1: no plan entity yet reads Home Assistant is starting", d1.includes(`<div class="empty">${START.ha_starting}</div>`), d1.slice(0, 200));
  const d1b = dumpOf(cardOf(stOf(restored(), np("dhw", {})), "STARTING"));
  check("startup phase 1: a live DHW sensor keeps today's DHW line",
    d1b.includes(`<div class="empty">${START.ha_starting}<br>\n      ${DHW_NF}</div>`), d1b.slice(0, 300));

  // Phase 3: the first plan is being solved.
  for (const core of ["RUNNING", "STARTING", "NOT_RUNNING", undefined]) {
    const c = cardOf(phase3(), core);
    const d = dumpOf(c), p = pillOf(d);
    check(`startup phase 3 (${core}): body says calculating, DHW line is today's, pill is Planning`,
      d.includes(`<div class="empty">${START.first_solve}<br>\n      ${DHW_NF}</div>`) && !d.includes("No plan data")
      && !!p && p.key === "planning" && p.tone === "idle" && p.text === START.pill && d.includes(START.pill_title)
      && !d.includes(START.ha_starting), JSON.stringify(p));
  }
  check("startup phase 3: a marker up to one bound in the future (clock skew) still holds",
    dumpOf(cardOf(phase3({ first_solve_pending_since: iso(FROZEN + 60e3) }), "RUNNING")).includes(START.first_solve));
  check("startup phase 3: a marker one bound-ish old but inside the bound holds",
    dumpOf(cardOf(phase3({ first_solve_pending_since: iso(FROZEN - 1799e3) }), "RUNNING")).includes(START.first_solve));
  const noDhw = dumpOf(cardOf(phase3({}, null), "RUNNING"));
  check("startup phase 3: with no DHW sensor the DHW line is today's not-found line, never loading",
    noDhw.includes(`<div class="empty">${START.first_solve}<br>\n      ${DHW_MISSING}</div>`) && count(noDhw, START.first_solve) === 1);

  // Phase 3 dialog pages. Phase 1 never opens the dialog (it cannot be opened there).
  const gapId = SP.replace("_plan_space_heating", "") + "_sensor_gap_advisor";
  const pageStates = (extra, marker) => ({ ...(marker === false ? stOf(np("space", {}), np("dhw", {})) : phase3()), ...extra });
  const SAV = SP.replace("_plan_space_heating", "") + "_plan_monthly_savings";
  const pageProbe = (marker) => {
    const mkc = (extra) => cardOf(pageStates(extra, marker), "RUNNING");
    return {
      row: page(mkc({ [gapId]: { state: "unavailable", attributes: {} } }), "advisor"),
      inbox: page(mkc({}), "advisor"),
      health: page(mkc({ [SAV]: { state: "unavailable", attributes: {} } }), "health"),
      savings: page(mkc({}), "savings"),
    };
  };
  const ph = pageProbe(true);
  check("startup phase 3 dialog: an unavailable advisor row reads waiting",
    /<div class="fact-inbox-row fact-error"><span class="fact-text">Waiting for the first plan\.<\/span>/.test(ph.row)
    && !ph.row.includes("This advice is unavailable right now"));
  check("startup phase 3 dialog: advisor inbox-empty and the page's empty text read waiting",
    count(ph.inbox, `<div class="empty">${START.waiting}`) === 1 && count(ph.inbox, START.waiting) >= 2
    && !ph.inbox.includes("Every optional temperature sensor"), String(count(ph.inbox, START.waiting)));
  check("startup phase 3 dialog: Health Plan block and Still-learning rows read waiting",
    count(ph.health, START.waiting) >= 2 && ph.health.includes("Still learning") && ph.health.includes("Savings this month")
    && !ph.health.includes("Needs a few settled days"), String(count(ph.health, START.waiting)));
  check("startup phase 3 dialog: savings empty text reads waiting",
    ph.savings.includes(`<div class="empty">${START.waiting}</div>`) && !ph.savings.includes("No settled savings months yet."));

  // Unconfigured-keys null control: no marker, RUNNING -> today's output on body, pill and every dialog page.
  const nm = pageProbe(false);
  const nmBody = dumpOf(cardOf(pageStates({}, false), "RUNNING"));
  check("startup unconfigured null control: no marker, RUNNING renders today's body and pill",
    nmBody.includes(today(SPACE_NF, DHW_NF)) && noStartup(nmBody) && pillOf(nmBody).key === "fallback" && pillOf(nmBody).tone === "crit");
  check("startup unconfigured null control: every dialog page is today's",
    nm.row.includes("This advice is unavailable right now") && nm.inbox.includes("Every optional temperature sensor")
    && nm.savings.includes("No settled savings months yet.") && nm.health.includes("Still learning")
    && [nm.row, nm.inbox, nm.health, nm.savings].every(noStartup));

  // Null controls (a)-(h) of the design.
  isToday("(a) RUNNING, restored", dumpOf(cardOf(stOf(restored(), restored()), "RUNNING")),
    unavail("Space heating", SP), unavail("DHW", DH));
  for (const core of ["STOPPING", "FINAL_WRITE", "STOPPED", undefined, "running", "BOGUS"]) {
    isToday(`(b) ${core} with restored states`, dumpOf(cardOf(stOf(restored(), restored()), core)),
      unavail("Space heating", SP), unavail("DHW", DH));
  }
  isToday("(b) restored flag not exactly true", dumpOf(cardOf(
    stOf({ state: "unavailable", attributes: { restored: "true" } }, restored()), "STARTING")),
    unavail("Space heating", SP), unavail("DHW", DH));
  for (const core of ["RUNNING", "STARTING"]) {
    isToday(`(c) space unavailable, not restored, ${core}`, dumpOf(cardOf(
      stOf({ state: "unavailable", attributes: {} }, { state: "unavailable", attributes: {} }), core)),
      unavail("Space heating", SP), unavail("DHW", DH));
  }
  for (const core of ["RUNNING", "STARTING", undefined]) {
    const d = dumpOf(cardOf(stOf(np("space", {}), np("dhw", {})), core));
    isToday(`(d) no plan, no marker, ${core}`, d, SPACE_NF, DHW_NF);
    check(`startup null control (d) ${core}: the crit fallback pill remains`, pillOf(d).key === "fallback" && pillOf(d).tone === "crit");
  }
  isToday("(f) space entity absent, RUNNING", dumpOf(cardOf({}, "RUNNING")), SPACE_MISSING, DHW_MISSING);
  const bad = [["since in the past beyond the bound", { first_solve_pending_since: iso(FROZEN - 1801e3) }],
    ["since in the future by the bound", { first_solve_pending_since: iso(FROZEN + 1801e3) }],
    ["since malformed", { first_solve_pending_since: "not a date" }],
    ["since empty", { first_solve_pending_since: "" }],
    ["since missing", { first_solve_pending_since: undefined }],
    ["since a number", { first_solve_pending_since: FROZEN }],
    ["bound 0", { first_solve_pending_bound_s: 0 }], ["bound negative", { first_solve_pending_bound_s: -5 }],
    ["bound NaN", { first_solve_pending_bound_s: NaN }], ["bound a string", { first_solve_pending_bound_s: "1800" }],
    ["bound missing", { first_solve_pending_bound_s: undefined }], ["bound null", { first_solve_pending_bound_s: null }]];
  for (const [what, over] of bad) {
    const d = dumpOf(cardOf(phase3(over), "RUNNING"));
    isToday(`(e) ${what}`, d, SPACE_NF, DHW_NF);
    check(`startup null control (e) ${what}: the crit fallback pill remains`, pillOf(d).key === "fallback" && pillOf(d).tone === "crit");
  }
  // (g) STARTING + restored, then Home Assistant reaches RUNNING.
  {
    const states = stOf(restored(), restored());
    const c = cardOf(states, "STARTING");
    const before = dumpOf(c).includes(START.ha_starting);
    c.hass = { states, config: { state: "RUNNING" } };
    const after = dumpOf(c);
    check("startup null control (g): STARTING then RUNNING re-renders to today's text",
      before && after.includes(today(unavail("Space heating", SP), unavail("DHW", DH))) && noStartup(after));
  }
  // (h) the bound elapses with no new state: the armed timer re-renders to today's text.
  {
    const live = new Map();
    const realST = ctx.setTimeout, realCT = ctx.clearTimeout, realDate = ctx.Date;
    ctx.setTimeout = (fn, ms) => { const id = realST(fn, ms); live.set(id, { fn, ms }); return id; };
    ctx.clearTimeout = (id) => { live.delete(id); realCT(id); };
    try {
      const states = phase3();
      const c = cardOf(states, "RUNNING");
      const armed = [...live.entries()].filter(([, t]) => t.ms > 1000e3 && t.ms < 1900e3);
      const wantMs = (FROZEN - 60e3) + 1800e3 - FROZEN + 1;
      check("startup (h): exactly one re-render timer is armed, at since + bound",
        armed.length === 1 && armed[0][1].ms === wantMs, JSON.stringify([...live.values()].map((t) => t.ms)));
      check("startup (h): before the bound the text is the first-solve text", dumpOf(c).includes(START.first_solve));
      ctx.Date = frozenDateClass(RealDate, FROZEN + 1801e3);
      if (armed.length) armed[0][1].fn();
      const d = dumpOf(c);
      check("startup (h): the timer's re-render at the bound shows today's text and the fallback pill",
        d.includes(today(SPACE_NF, DHW_NF)) && noStartup(d) && pillOf(d).key === "fallback");
      ctx.Date = realDate;
      const c2 = cardOf(states, "RUNNING");
      c2.hass = { states, config: { state: "RUNNING" } };
      const mine = () => [...live.values()].filter((t) => t.ms > 1000e3 && t.ms < 1900e3).length;
      const before = mine();
      c2.hass = { states, config: { state: "RUNNING" } };
      check("startup (h): re-arming on a new hass leaves the count of live timers unchanged", mine() === before, `${before} -> ${mine()}`);
      c2.disconnectedCallback();
      check("startup (h): disconnecting the card clears its armed timer", mine() === before - 1, `${before} -> ${mine()}`);
    } finally { ctx.setTimeout = realST; ctx.clearTimeout = realCT; ctx.Date = realDate; }
  }

  // D12: every axis tools/audit/enumerate.py prints maps to a DESIGN §4 row, and each row's cell holds.
  {
    const out = execFileSync("python3", ["tools/audit/enumerate.py", "d12-cells"], { cwd: path.join(testsDir, ".."), encoding: "utf8" });
    const ROWS = {
      buffer: ["layout", "BUFFER_TANK_TEMP_ENTITY", "BUFFER_ROOM_TEMP_ENTITY"],
      extra_heat: ["EXTERNAL_HEAT_ENTITY", "HEAT_PUMP_BACKUP_HEATER_ENTITY", "HYBRID_SOURCE_AVAILABILITY_ENTITY",
        "HYBRID_SOURCE_COST_ENTITY", "wood_type", "wood_packing", "WOOD_TANK_TOP_ENTITY", "WOOD_TANK_BOTTOM_ENTITY"],
      valve: ["mixing_valve_mode", "valve_write_target", "MIXING_VALVE_TARGET_ENTITY", "MIXING_VALVE_WRITE_ENTITY", "VALVE_OUTLET_TEMP_ENTITY"],
      dhw: ["combi_tank", "tank_volume", "DHW_TEMP_ENTITY", "DHW_SETPOINT_ENTITY", "DHW_INLET_ENTITY", "DHW_HYSTERESIS_ENTITY",
        "DHW_DISINFECTION_SWITCH_ENTITY", "HEAT_PUMP_DHW_BOOSTER_ENTITY", "VVC_PUMP_ENTITY"],
      two_zone: ["two_zone_mode", "LOWER_FLOOR_TEMP_ENTITY", "FLOOR_RETURN_TEMP_ENTITY"],
      prices: ["price_source", "PRICE_ENTITY", "price_shape", "grid_fee_mode", "GRID_FEE_ENTITY", "PV_EXPORT_PRICE_ENTITY", "SCENARIO_ENTITY"],
      operation_mode: ["operation_mode"], language: ["language"], ha_version: ["ha_version_floor", "ha_version_typed"],
      physics: ["climate", "compressor_modulation", "emitter", "energy_unit", "era", "flow_unit", "foundation",
        "heat_curve_target_kind", "house_size", "power_unit", "pump_duty_mode", "solar_source", "space_setpoint_unit",
        "structure", "temperature_unit"],
    };
    const rowOf = (axis) => {
      const bare = axis.replace(/^CONF_/, "");
      for (const [row, names] of Object.entries(ROWS)) if (names.includes(bare)) return row;
      return /_ENTITY$|_ENTITIES$/.test(bare) ? "other_entity" : null;
    };
    const axes = new Set(), surfaces = [], unparsed = [];
    for (const line of out.split("\n").filter(Boolean)) {
      let m;
      if ((m = /^level (\S+?)=(\S+)\t.+$/.exec(line))) axes.add(m[1]);
      else if ((m = /^surface (card|blueprint) (\S+)\t.+$/.exec(line))) surfaces.push([m[1], m[2]]);
      else unparsed.push(line);
    }
    check("D12 startup: every line of d12-cells parses", unparsed.length === 0 && axes.size > 0, unparsed.join(" | "));
    const unmapped = [...axes].filter((a) => !rowOf(a));
    check(`D12 startup: all ${axes.size} axes map to a DESIGN §4 row`, unmapped.length === 0, unmapped.join(", "));
    const rows = new Set([...axes].map(rowOf).filter(Boolean));
    const asBuffer = (name) => {
      const c = cardOf(phase3(), "RUNNING"); const d = dumpOf(c), p = pillOf(d);
      const g = page(cardOf({ ...phase3(), [gapId]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
      check(`D12 startup row ${name}: body first_solve, pill planning, unavailable advisor row reads waiting`,
        d.includes(START.first_solve) && !!p && p.key === "planning" && g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting));
    };
    const FIX = {
      buffer: () => asBuffer("buffer"), extra_heat: () => asBuffer("extra_heat"), other_entity: () => asBuffer("other_entity"),
      physics: () => asBuffer("physics"), two_zone: () => asBuffer("two_zone"),
      valve: () => {
        const v = SP.replace("_plan_space_heating", "") + "_valve_target_recommendation";
        const g = page(cardOf({ ...phase3(), [v]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
        const none = page(cardOf(phase3(), "RUNNING"), "advisor");
        check("D12 startup row valve: the valve advisor row reads waiting; with no valve sensor no such row exists",
          g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting) && !none.includes("fact-error"));
      },
      dhw: () => {
        const w = dumpOf(cardOf(phase3(), "RUNNING"));
        const dId = SP.replace("_plan_space_heating", "") + "_dhw_setpoint_advisor";
        const g = page(cardOf({ ...phase3(), [dId]: { state: "unavailable", attributes: {} } }, "RUNNING"), "advisor");
        const wo = dumpOf(cardOf(phase3({}, null), "RUNNING"));
        check("D12 startup row dhw: with DHW the line is no-forecast and the advisor row waits; without, not-found, never loading",
          w.includes(START.first_solve) && w.includes(DHW_NF) && pillOf(w).key === "planning"
          && g.includes("fact-error\"><span class=\"fact-text\">" + START.waiting)
          && wo.includes(START.first_solve) && wo.includes(DHW_MISSING) && count(wo, START.first_solve) === 1 && pillOf(wo).key === "planning");
      },
      prices: () => {
        const d = dumpOf(cardOf(stOf({ state: "unavailable", attributes: {} }, np("dhw", {})), "RUNNING"));
        check("D12 startup row prices: a price outage leaves the space sensor unavailable, not restored: today's text",
          d.includes(`<div class="empty">No plan data available yet.<br>\n      ${unavail("Space heating", SP)}<br>`) && noStartup(d));
        asBuffer("prices");
      },
      operation_mode: () => {
        const d = dumpOf(cardOf(stOf(np("space", {}), np("dhw", {})), "RUNNING"));
        check("D12 startup row operation_mode: after the first full cycle (no marker) today's output returns",
          d.includes(today(SPACE_NF, DHW_NF)) && pillOf(d).key === "fallback" && noStartup(d));
        asBuffer("operation_mode");
      },
      language: () => {
        const T = { en: ["Calculating the first plan…", "Planning…"], sv: ["Beräknar den första planen…", "Planerar…"],
          de: ["Der erste Plan wird berechnet…", "Plane…"], fi: ["Lasketaan ensimmäistä suunnitelmaa…", "Suunnitellaan…"],
          nb: ["Beregner den første planen…", "Planlegger…"], da: ["Beregner den første plan…", "Planlægger…"] };
        const bad2 = Object.entries(T).filter(([lang, [body, pill]]) => {
          const d = dumpOf(cardOf(phase3(), "RUNNING", { language: lang }));
          return !(d.includes(`<div class="empty">${body}<br>`) && pillOf(d).text === pill);
        }).map(([l]) => l);
        check("D12 startup row language: all six tables carry the first-solve body and pill", bad2.length === 0, bad2.join(","));
      },
      ha_version: () => {
        const bad3 = ["NOT_RUNNING", "STARTING", "RUNNING"].filter((core) => {
          const d = dumpOf(cardOf(phase3(), core)); return !(d.includes(START.first_solve) && pillOf(d).key === "planning");
        });
        check("D12 startup row ha_version: first_solve holds at every config.state", bad3.length === 0, bad3.join(","));
      },
    };
    for (const row of rows) {
      if (!FIX[row]) check(`D12 startup row ${row} has a fixture`, false);
      else FIX[row]();
    }
    const card = surfaces.filter(([k]) => k === "card"), bps = surfaces.filter(([k]) => k === "blueprint");
    check("D12 startup surfaces: the card is the subject, and no blueprint reads a marker key",
      card.length === 1 && bps.length > 0 && bps.every(([, p]) =>
        !/first_solve_pending/.test(fs.readFileSync(path.join(testsDir, "..", p), "utf8"))), JSON.stringify(surfaces.length));
  }
}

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

// --- R12-SEAM-card-data (#4556, #4426, #4418, #4528) ------------------------
{
  // #4556 (N-step-grid): manual-setpoint input matches mixing_valve_target's
  // step "any" grid (config_flow.py and services.py accept any float 0..30).
  {
    const topo = {
      layout: "single_tank_valve",
      slots: [{ key: "mixing_valve_target_entity", label: "Valve target",
        place: "mixing_valve", entity: null, manual_setpoint: 21.3, domains: ["number"] }],
    };
    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
    states[DEFAULT_SPACE].attributes.setup_topology = topo;
    const c = build(states);
    c._hass = { ...c._hass, user: { is_admin: true } };
    c.dialog.open();
    c.dialog.page = "setup";
    c.setup.pickerKey = "mixing_valve_target_entity";
    c._render();
    const sp = c.shadowRoot.querySelector(".sp-setpoint");
    const html = collect(c.shadowRoot).join("\n");
    check("#4556 sp-setpoint accepts step='any' over 0..30 with stored 21.3",
      !!sp && /class="sp-filter sp-setpoint"[^>]*step="any"/.test(html)
      && /min="0"/.test(html) && /max="30"/.test(html) && sp.value === "21.3",
      html.match(/<input[^>]*sp-setpoint[^>]*>/)?.[0] || "missing");
  }

  // #4426 (P1): setConfig rejects non-string, empty, and non-ISO currency codes.
  {
    const badValues = [5, {}, ["EUR"], true, null, "", "   ", "EURO", "123", "€"];
    for (const bad of badValues) {
      let msg = null;
      try {
        new Card().setConfig({ type: "custom:heatpump-optimizer-card", currency: bad });
      } catch (e) {
        msg = e.message;
      }
      check(`#4426 setConfig rejects currency=${JSON.stringify(bad)} quoting 'currency'`,
        typeof msg === "string" && msg.includes("'currency'"), msg || "accepted");
    }
    let lowerOk = null;
    try {
      const c = new Card();
      c.setConfig({ type: "custom:heatpump-optimizer-card", currency: "eur" });
      lowerOk = c._config.currency;
    } catch (e) {
      lowerOk = `ERROR:${e.message}`;
    }
    check("#4426 setConfig accepts lowercase 'eur' and normalizes to 'EUR'",
      lowerOk === "EUR", String(lowerOk));
    let enErr = "";
    const langs = ["en", "sv", "de", "fi", "nb", "da"];
    const errOk = [];
    for (const lang of langs) {
      const c = new Card();
      c.hass = { language: lang, states: {} };
      let msg = "";
      try {
        c.setConfig({ type: "custom:heatpump-optimizer-card", currency: 5 });
      } catch (e) {
        msg = e.message;
      }
      if (lang === "en") enErr = msg;
      const valid = msg.includes("'currency'") && (lang === "en" || msg !== enErr);
      if (!valid) errOk.push(`${lang}:${msg}`);
    }
    check("#4426 errors.cfg_currency is translated and quotes 'currency' in all 6 languages",
      enErr.includes("'currency'") && errOk.length === 0, errOk.join(" | "));
  }

  // #4418 (P2): wrong existing plan-sensor id falls back, reports <kind>_entity,
  // and editor pickers narrow to matching plan_kind sensors.
  {
    const WRONG = "sensor.heat_pump_optimizer_cost_current_electricity_price";
    const mkWrong = () => ({
      ...mkStates(DEFAULT_SPACE, DEFAULT_DHW, true),
      [WRONG]: { state: "0.81", attributes: { unit_of_measurement: "SEK/kWh", friendly_name: "Price" } },
    });
    const base = build(mkWrong(), {});
    const baseKeys = new Set((base._series || []).filter((s) => s.hasData).map((s) => s.key));
    for (const kind of ["space", "dhw", "solar"]) {
      const c = build(mkWrong(), { [`${kind}_entity`]: WRONG });
      const keys = new Set((c._series || []).filter((s) => s.hasData).map((s) => s.key));
      const lost = [...baseKeys].filter((k) => !keys.has(k));
      const html = collect(c.shadowRoot).join("\n");
      check(`#4418 wrong ${kind}_entity keeps all series and reports ${kind}_entity`,
        lost.length === 0 && html.includes(`${kind}_entity`) && html.includes(WRONG),
        `lost=[${lost.join(",")}] named=${html.includes(`${kind}_entity`)} wrong=${html.includes(WRONG)}`);
    }
    // Wrong plan_kind (dhw sensor passed as space_entity) also falls back and warns.
    const cross = build(mkWrong(), { space_entity: DEFAULT_DHW });
    const crossHtml = collect(cross.shadowRoot).join("\n");
    check("#4418 cross-kind plan sensor (dhw as space_entity) falls back and reports space_entity",
      cross.plan.resolveEntity("space") === DEFAULT_SPACE
      && crossHtml.includes("space_entity") && crossHtml.includes(DEFAULT_DHW),
      `resolved=${cross.plan.resolveEntity("space")}`);
    // Wrong entity with no replacement reports space_entity in no-plan diagnostics.
    const orphan = build({ [WRONG]: { state: "0.81", attributes: { unit_of_measurement: "SEK/kWh" } } },
      { space_entity: WRONG });
    const orphanHtml = collect(orphan.shadowRoot).join("\n");
    check("#4418 wrong entity with no replacement still names space_entity and id",
      orphanHtml.includes("space_entity") && orphanHtml.includes(WRONG),
      orphanHtml.slice(0, 240));
    // Null control: valid config produces no mismatch alert banner.
    const okHtml = collect(base.shadowRoot).join("\n");
    check("#4418 null control: valid config emits no entity mismatch warning",
      !okHtml.includes("space_entity") && !okHtml.includes("dhw_entity") && !okHtml.includes("solar_entity"),
      "unexpected warning");
    // Editor picker narrows include_entities when plan_kind sensors exist.
    const Editor = ctx.customElements.get("heatpump-optimizer-card-editor");
    const ed = new Editor();
    ed.hass = { language: "en", states: mkWrong() };
    ed.setConfig(Card.getStubConfig());
    const schema = ed._form.schema;
    for (const [kind, want] of [["space", DEFAULT_SPACE], ["dhw", DEFAULT_DHW], ["solar", "sensor.heat_pump_optimizer_solar_irradiance"]]) {
      const row = schema.find((s) => s.name === `${kind}_entity`);
      const inc = row && row.selector && row.selector.entity && row.selector.entity.include_entities;
      check(`#4418 editor ${kind}_entity narrows include_entities to matching plan_kind`,
        Array.isArray(inc) && inc.length === 1 && inc[0] === want, JSON.stringify(inc));
    }
  }

  // #4528 (P8): advisorRows converts °F/K temperature states to °C before
  // clamping, comparing, interpolating, labeling, and applying.
  {
    const advisorRows = vm.runInContext("advisorRows", ctx);
    for (const [rec, f] of [[18, "64.4"], [20, "68"], [22, "71.6"], [24, "75.2"]]) {
      const st = { state: f, attributes: { unit_of_measurement: "°F", device_class: "temperature",
        configured_target: rec - 0.5, mixing_valve_mode: "manual", reason: "" } };
      const plan = { statEntity: (s) => (s === "_valve_target_recommendation" ? st : null), currency: () => "SEK" };
      const row = advisorRows({ plan, hass: {} }).find((r) => r.kind === "valve");
      check(`#4528 valve advisor converts ${f} °F to ${rec} °C (diff 0.5 kept)`,
        !!row && row.target === rec && row.title.includes(`${rec} °C`),
        JSON.stringify(row));
    }
    const kv = { state: "293.15", attributes: { unit_of_measurement: "K", device_class: "temperature",
      configured_target: 0, mixing_valve_mode: "manual", reason: "" } };
    const kvRow = advisorRows({
      plan: { statEntity: (s) => (s === "_valve_target_recommendation" ? kv : null), currency: () => "SEK" },
      hass: {},
    }).find((r) => r.kind === "valve");
    check("#4528 valve advisor converts 293.15 K to 20 °C",
      !!kvRow && kvRow.target === 20 && kvRow.title.includes("20 °C"), JSON.stringify(kvRow));
    // DHW advisor in °F: equal target suppresses row; different target without
    // recommended_setpoint converts before interpolation and write.
    const dhwEq = { state: "125.6", attributes: { unit_of_measurement: "°F", device_class: "temperature",
      current_setpoint: 52, candidates: [{ setpoint: 52, cost_per_day: 10 }, { setpoint: 60, cost_per_day: 12 }] } };
    check("#4528 dhw advisor in °F (125.6 °F == 52 °C) produces no row",
      !advisorRows({
        plan: { statEntity: (s) => (s === "_dhw_setpoint_advisor" ? dhwEq : null), currency: () => "SEK" },
        hass: {},
      }).some((r) => r.kind === "dhw"));
    const dhwDiff = { state: "131", attributes: { unit_of_measurement: "°F", device_class: "temperature",
      current_setpoint: 60, candidates: [{ setpoint: 55, cost_per_day: 9 }, { setpoint: 60, cost_per_day: 11 }] } };
    const dhwRow = advisorRows({
      plan: { statEntity: (s) => (s === "_dhw_setpoint_advisor" ? dhwDiff : null), currency: () => "SEK" },
      hass: {},
    }).find((r) => r.kind === "dhw");
    check("#4528 dhw advisor in °F (131 °F -> 55 °C) interpolates and writes °C",
      !!dhwRow && dhwRow.target === 55 && dhwRow.value > 0 && dhwRow.title.includes("60 → 55 °C"),
      JSON.stringify(dhwRow));
  }
}

// ---- R12-SEAM-card-visual (#4414, #4415, #4419, #4420, #4421, #4427, #4429) ----
{
  const tokens = vm.runInContext("CARD_TOKENS", ctx);
  const scaleTokens = vm.runInContext("CARD_SCALE_TOKENS", ctx);
  const scaledList = vm.runInContext("DIALOG_SCALED_TOKENS", ctx);
  const woodColor = vm.runInContext("WOOD_LANE_COLOR", ctx);
  const seriesDefs = vm.runInContext("SERIES_DEFS", ctx);
  const seriesPaintFn = vm.runInContext("seriesPaint", ctx);
  const themeFallbacksFn = vm.runInContext("themeFallbacks", ctx);
  const scenCss = vm.runInContext("SCENARIO_SAVINGS_CSS", ctx);
  const asstCss = vm.runInContext("ASSISTANT_CSS", ctx);
  const receiptCss = vm.runInContext("RECEIPT_CSS", ctx);
  const cardStyleFn = vm.runInContext("cardStyleBlock", ctx);
  const valueClearEm = vm.runInContext("VALUE_LABEL_CLEAR_EM", ctx);
  const chipH = vm.runInContext("SETUP_CHIP_H", ctx);
  const chipLine = vm.runInContext("SETUP_CHIP_LINE", ctx);
  const setupSvgHtmlFn = vm.runInContext("setupSvgHtml", ctx);
  const ManualPlanCls = vm.runInContext("ManualPlan", ctx);
  const stringsAll = vm.runInContext("STRINGS", ctx);
  const EditorCls = ctx.customElements.get("heatpump-optimizer-card-editor");

  // #4414: slot-editor lanes paint from CARD_TOKENS and clear 3:1 at 0.85 over --hpo-plot
  const dummyEditor = new ManualPlanCls({ plan: { hotWaterAbsent: () => false } });
  const specs = dummyEditor.laneSpecs();
  const dhwDef = seriesDefs.find((d) => d.key === "dhw_slots");
  const spaceDef = seriesDefs.find((d) => d.key === "space_slots");
  check("R12 #4414: laneSpecs reuse seriesPaint tokens for dhw_slots and space_slots",
    specs.length === 2
    && specs.find((s) => s.channel === "dhw").color === seriesPaintFn(dhwDef)
    && specs.find((s) => s.channel === "space").color === seriesPaintFn(spaceDef),
    JSON.stringify(specs.map((s) => [s.channel, s.color])));
  check("R12 #4414: WOOD_LANE_COLOR uses CARD_TOKENS --hpo-wood with light and dark entries",
    !!tokens["--hpo-wood"] && /^#/.test(tokens["--hpo-wood"].light) && /^#/.test(tokens["--hpo-wood"].dark)
    && woodColor === `var(--hpo-wood, ${tokens["--hpo-wood"].light})`,
    `wood=${woodColor} token=${JSON.stringify(tokens["--hpo-wood"])}`);
  const laneContrastBad = [];
  for (const theme of ["light", "dark"]) {
    const plot = sRGB(tokens["--hpo-plot"][theme]);
    for (const [name, tok] of [
      ["dhw_slots", tokens["--hpo-series-dhw_slots"]],
      ["space_slots", tokens["--hpo-series-space_slots"]],
      ["wood", tokens["--hpo-wood"]],
    ]) {
      const lit = tok && tok[theme];
      if (!lit) { laneContrastBad.push(`${name}|${theme}:missing`); continue; }
      const ratio = contrast(over(sRGB(lit), plot, 0.85), plot);
      if (ratio < 3) laneContrastBad.push(`${name}|${theme}:${ratio.toFixed(2)}`);
    }
  }
  check("R12 #4414: all lane slots at 0.85 opacity clear 3:1 against --hpo-plot in both themes",
    laneContrastBad.length === 0, laneContrastBad.join(", "));

  // #4415: SCENARIO_SAVINGS_CSS uses --hpo-* tokens with >= 4.5:1 active chip contrast
  check("R12 #4415: SCENARIO_SAVINGS_CSS uses --hpo-* tokens without --primary-color, #fff or literal rgba banner",
    !/--primary-color/.test(scenCss)
    && !/#fff\b/i.test(scenCss)
    && !/rgba\(255\s*,\s*152\s*,\s*0/.test(scenCss)
    && /var\(--hpo-accent,/.test(scenCss)
    && /var\(--hpo-plot,/.test(scenCss)
    && /var\(--hpo-warn-bg,/.test(scenCss)
    && /var\(--hpo-ink,/.test(scenCss),
    scenCss.trim());
  const chipContrastBad = [];
  for (const theme of ["light", "dark"]) {
    const themed = themeFallbacksFn(scenCss, theme === "dark");
    const activeRule = (/\.savings-scenario-chip\.active\s*\{([^}]*)\}/.exec(themed) || [])[1] || "";
    const fgM = /(?:^|[;\s])color\s*:\s*var\([^,]+,\s*(#[0-9a-f]{6})\)/i.exec(activeRule);
    const bgM = /(?:^|[;\s])background\s*:\s*var\([^,]+,\s*(#[0-9a-f]{6})\)/i.exec(activeRule);
    if (!fgM || !bgM) { chipContrastBad.push(`${theme}:missing-var`); continue; }
    const r = contrast(sRGB(fgM[1]), sRGB(bgM[1]));
    if (r < 4.5) chipContrastBad.push(`${theme}:${r.toFixed(2)}`);
  }
  check("R12 #4415: scenario active chip fallback pair clears 4.5:1 in both themes",
    chipContrastBad.length === 0, chipContrastBad.join(", "));

  // #4415: _savingsPageHtml passes SCENARIO_SAVINGS_CSS through themeFallbacks
  const savCard = new Card();
  savCard._hass = mkHass({
    "sensor.heatpump_optimizer_plan": {
      state: "ok", attributes: { forecast: [] },
    },
    "sensor.heatpump_optimizer_monthly_savings": {
      state: "100",
      attributes: {
        unit_of_measurement: "SEK",
        savings_months: [{ month: "2026-11", savings_sek: 100, scenario_savings_sek: 20 }],
        scenario_savings: { status: "ok" },
      },
    },
  });
  savCard._hass.themes = { darkMode: true };
  savCard.setConfig({ type: "custom:heatpump-optimizer-card" });
  const savHtmlDark = savCard._savingsPageHtml();
  savCard._hass.states["sensor.heatpump_optimizer_monthly_savings"].attributes = {
    unit_of_measurement: "SEK",
    savings_months: [],
    scenario_savings: { status: "entity_unavailable" },
  };
  savCard.setConfig({ type: "custom:heatpump-optimizer-card" });
  const savEmptyDark = savCard._savingsPageHtml();
  check("R12 #4415: _savingsPageHtml themes SCENARIO_SAVINGS_CSS fallbacks for dark mode",
    savHtmlDark.includes(tokens["--hpo-warn-bg"].dark)
    && savHtmlDark.includes(tokens["--hpo-accent"].dark)
    && savEmptyDark.includes(tokens["--hpo-warn-bg"].dark)
    && savEmptyDark.includes(tokens["--hpo-accent"].dark),
    `rows=${savHtmlDark.slice(0, 120)} empty=${savEmptyDark.slice(0, 120)}`);

  // #4419: value-axis tick labels clear their text box height
  check("R12 #4419: VALUE_LABEL_CLEAR_EM is at least 1.25 em",
    valueClearEm >= 1.25, String(valueClearEm));

  // #4420: setup Configure chip keeps both 11px lines and wrapped lines apart
  check("R12 #4420: SETUP_CHIP_LINE >= 14 and SETUP_CHIP_H >= 34",
    chipLine >= 14 && chipH >= 34, `SETUP_CHIP_H=${chipH} SETUP_CHIP_LINE=${chipLine}`);
  const chipTopo = setupTopo();
  const chipHtml = setupSvgHtmlFn(chipTopo, {
    picking: false, unsetOpen: new Set(), editing: false,
    slotLive: (s) => (s.entity ? "21.3 °C" : null), solarFallback: () => null,
  }).html;
  const lblY = Number((/class="setup-chip-label"[^>]*y="([\d.]+)"/.exec(chipHtml) || [])[1]);
  const pgY = Number((/class="setup-chip-page"[^>]*y="([\d.]+)"/.exec(chipHtml) || [])[1]);
  check("R12 #4420: rendered setup-chip-page clears setup-chip-label by at least 14 units and SETUP_CHIP_LINE",
    Number.isFinite(lblY) && Number.isFinite(pgY) && (pgY - lblY) >= 14 && (pgY - lblY) >= chipLine,
    `lblY=${lblY} pgY=${pgY} diff=${pgY - lblY} chipLine=${chipLine}`);

  // #4421: layout editor Tab order follows drawn position while pipes stay painted under boxes
  const editTopo = setupTopo();
  const editRes = setupSvgHtmlFn(editTopo, {
    picking: false,
    unsetOpen: new Set(),
    editing: true,
    setupWidth: () => 720,
    slotLive: (s) => (s.entity ? "21.3 °C" : null),
    solarFallback: () => null,
    edit: {
      edges: editTopo.edges,
      positions: {
        heat_pump: [16, 260],
        wood_tank: [16, 16],
      },
      invalid: [],
      match: true,
      drag: null,
      kbConnectFrom: null,
    },
  });
  const eSvg = editRes.html;
  const firstBoxAt = eSvg.indexOf("<g>");
  const paintPipeMatches = [...eSvg.matchAll(/<path class="layout-pipe-paint[^"]*"/g)];
  const focusPipeMatches = [...eSvg.matchAll(/<path class="setup-pipe[^"]*" data-edge="([^"]+)"[^>]*tabindex="0"/g)];
  const hitPipeMatches = [...eSvg.matchAll(/<path class="layout-pipe-hit"/g)];
  const tabMatches = [...eSvg.matchAll(/<(rect|path)\b((?:"[^"]*"|[^">])*\btabindex="0"(?:"[^"]*"|[^">])*)>/g)].map((m) => {
    const attrs = m[2];
    const edge = (/\bdata-edge="([^"]+)"/.exec(attrs) || [])[1] || null;
    const place = (/\bdata-place="([^"]+)"/.exec(attrs) || [])[1] || null;
    const cls = (/\bclass="([^"]+)"/.exec(attrs) || [])[1] || "";
    return { tag: m[1], cls, edge, place, x: Number((/\bx="([^"]+)"/.exec(attrs) || [])[1]), y: Number((/\by="([^"]+)"/.exec(attrs) || [])[1]) };
  });
  const boxStops = tabMatches.filter((t) => t.cls.includes("setup-box"));
  const posOf = new Map(editRes.boxes.map((b) => [b.place, b]));
  const boxesOutOfOrder = [];
  for (let i = 1; i < boxStops.length; i++) {
    const a = posOf.get(boxStops[i - 1].place);
    const b = posOf.get(boxStops[i].place);
    if (b.y + 40 < a.y || (Math.abs(b.y - a.y) < 40 && b.x < a.x)) {
      boxesOutOfOrder.push(`${a.place}@${a.x},${a.y}->${b.place}@${b.x},${b.y}`);
    }
  }
  const firstBoxStopIdx = tabMatches.findIndex((t) => t.cls.includes("setup-box"));
  const firstPipeStopIdx = tabMatches.findIndex((t) => t.edge !== null);
  const posTabindex = /tabindex="[1-9]/.test(eSvg);
  check("R12 #4421: layout editor emits paint/hit pipes under boxes, focus pipes after their row, boxes in row-major (y,x) order, no positive tabindex",
    firstBoxAt > 0
    && paintPipeMatches.length === editTopo.edges.length
    && paintPipeMatches.every((m) => m.index < firstBoxAt)
    && hitPipeMatches.length === editTopo.edges.length
    && hitPipeMatches.every((m) => m.index < firstBoxAt)
    && focusPipeMatches.length === editTopo.edges.length
    && focusPipeMatches.every((m) => m.index > firstBoxAt)
    && firstBoxStopIdx === 0 && firstPipeStopIdx > firstBoxStopIdx
    && boxesOutOfOrder.length === 0
    && !posTabindex,
    `firstBoxAt=${firstBoxAt} paint=${paintPipeMatches.length} focus=${focusPipeMatches.length} hit=${hitPipeMatches.length} firstBoxStop=${firstBoxStopIdx} firstPipeStop=${firstPipeStopIdx} ooo=${boxesOutOfOrder.join(",")} posTab=${posTabindex}`);

  // #4427: card editor sets computeHelper in all 6 languages for every TERM field
  const termRe = /\b(DHW|COP|PV|irradiance|power|temperature|price|hours?|currency|kWh|kW)\b/i;
  const walkSchema = (items) => items.flatMap((s) => (s.type === "expandable" ? walkSchema(s.schema || []) : [s]));
  const helperBad = [];
  for (const lang of Object.keys(stringsAll)) {
    const ed = new EditorCls();
    ed.hass = { states: {}, language: lang };
    ed.setConfig({ type: "custom:heatpump-optimizer-card" });
    const form = ed.querySelector("ha-form");
    if (typeof form.computeHelper !== "function") {
      helperBad.push(`${lang}:no-computeHelper`);
      continue;
    }
    const enEd = new EditorCls();
    enEd.hass = { states: {}, language: "en" };
    enEd.setConfig({ type: "custom:heatpump-optimizer-card" });
    const enForm = enEd.querySelector("ha-form");
    const fields = walkSchema(form.schema);
    // Include show_scenario_savings even when not conditionally shown
    const allFields = fields.some((f) => f.name === "show_scenario_savings")
      ? fields
      : [...fields, { name: "show_scenario_savings" }];
    for (const f of allFields) {
      const h = form.computeHelper(f);
      if (typeof h === "string" && /^editor\..*_help$/.test(h)) {
        helperBad.push(`${lang}:${f.name}:raw-key`);
      }
      const enLabel = enForm.computeLabel(f);
      if (termRe.test(enLabel)) {
        const label = form.computeLabel(f);
        if (!h || h === label) helperBad.push(`${lang}:${f.name}:missing`);
      }
    }
    const hrsH = form.computeHelper({ name: "hours" }) || "";
    if (!/1/.test(hrsH) || !/168/.test(hrsH)) helperBad.push(`${lang}:hours:no-range`);
  }
  check("R12 #4427: card editor computeHelper answers every TERM field in all STRINGS languages without raw keys",
    helperBad.length === 0, helperBad.slice(0, 10).join(", "));

  // #4429: type tokens for every HTML text rule and font-family: inherit on .asst-btn
  check("R12 #4429: CARD_SCALE_TOKENS and DIALOG_SCALED_TOKENS define --hpo-text-xl",
    scaleTokens["--hpo-text-xl"] === "28px" && scaledList.includes("--hpo-text-xl"),
    `xl=${scaleTokens["--hpo-text-xl"]} inScaled=${scaledList.includes("--hpo-text-xl")}`);
  check("R12 #4429: RECEIPT_CSS, ASSISTANT_CSS, SCENARIO_SAVINGS_CSS use type tokens instead of literal px or 2em",
    !/font-size\s*:\s*\d+(?:\.\d+)?px/.test(receiptCss + asstCss + scenCss)
    && /font-size\s*:\s*var\(--hpo-text-xl,\s*28px\)/.test(receiptCss),
    `pxMatches=${(receiptCss + asstCss + scenCss).match(/font-size\s*:\s*[^;]+/g)?.join(" | ")}`);
  check("R12 #4429: .empty in cardStyleBlock sizes from var(--hpo-text-base, 14px)",
    /\.empty\s*\{[^}]*font-size\s*:\s*var\(--hpo-text-base,\s*14px\)/.test(cardStyleFn(false))
    && /\.empty\s*\{[^}]*font-size\s*:\s*var\(--hpo-text-base,\s*14px\)/.test(cardStyleFn(true)),
    "missing font-size token on .empty");
  check("R12 #4429: .setup-assistant .asst-btn sets font-family: inherit",
    /\.setup-assistant\s+\.asst-btn\s*\{[^}]*font-family\s*:\s*inherit/.test(asstCss),
    asstCss.slice(asstCss.indexOf(".asst-btn"), asstCss.indexOf(".asst-btn") + 220));
}

// ---- D4-s1-01/D4-s3-01, D4-s1-02/D4-s3-02, D4-s3-03 regressions ----
{
  const themeFallbacksFn = vm.runInContext("themeFallbacks", ctx);
  const cardStyleFn = vm.runInContext("cardStyleBlock", ctx);
  const boostStyleFn = vm.runInContext("boostStyleBlock", ctx);
  const tokens = vm.runInContext("CARD_TOKENS", ctx);

  // D4-s3-03: balanced-paren fallback scanner (input domain corpus).
  const corpus = [
    ["rgba fallback", "background: var(--hpo-divider, rgba(127, 127, 127, 0.3));", "background: var(--hpo-divider, #3a3a3a);"],
    ["nested var fallback", "color: var(--hpo-ink, var(--other, rgba(0, 0, 0, 0.2)));", "color: var(--hpo-ink, #e1e1e1);"],
    ["unspaced comma", "border-color: var(--hpo-divider,rgba(1,2,3,.4));", "border-color: var(--hpo-divider, #3a3a3a);"],
    ["unknown token kept", "color: var(--hpo-unknown, rgba(1, 2, 3, 0.4));", "color: var(--hpo-unknown, rgba(1, 2, 3, 0.4));"],
    ["bare var kept", "color: var(--hpo-ink);", "color: var(--hpo-ink);"],
    ["scale token kept", "gap: var(--hpo-space-2, 8px);", "gap: var(--hpo-space-2, 8px);"],
    ["unclosed kept", "background: var(--hpo-divider, rgba(1, 2", "background: var(--hpo-divider, rgba(1, 2"],
  ];
  const tfBad = [];
  for (const [label, input, want] of corpus) {
    const gotDark = themeFallbacksFn(input, true);
    if (gotDark !== want) tfBad.push(`${label}: dark got=${gotDark}`);
    const gotLight = themeFallbacksFn(input, false);
    if (gotLight !== input) tfBad.push(`${label}: light mutated=${gotLight}`);
  }
  const darkStyle = cardStyleFn(true);
  const lightStyle = cardStyleFn(false);
  const modelBarDark = (/\.model-bar\s*\{([^}]*)\}/.exec(darkStyle) || [])[1] || "";
  const unbalanced = [];
  for (const decl of darkStyle.split(/[;{}]/)) {
    if (!decl.includes("var(--hpo-")) continue;
    let d = 0;
    for (const ch of decl) { if (ch === "(") d++; else if (ch === ")") d--; if (d < 0) break; }
    if (d !== 0) unbalanced.push(decl.trim());
  }
  check("D4-s3-03: themeFallbacks preserves nested parens and emits valid dark .model-bar background",
    tfBad.length === 0
    && /background:\s*var\(--hpo-divider,\s*#3a3a3a\);/.test(modelBarDark)
    && !/\)\)/.test(modelBarDark)
    && unbalanced.length === 0,
    `${tfBad.join(" | ")} | modelBar=${modelBarDark.trim()} | unbalanced=${unbalanced.join(",")}`);

  // D4-s1-01 / D4-s3-01: .pv-* pairs darkMode-literal ink/status/ramp with --hpo-plot (never HA-theme --hpo-surface).
  const pvSlice = (css) => {
    const start = css.indexOf("/* The setup tab's process view");
    const end = css.indexOf(".dlg-tabs {", start);
    return start >= 0 && end > start ? css.slice(start, end) : "";
  };
  const pvDark = pvSlice(darkStyle);
  const pvLight = pvSlice(lightStyle);
  const pvSurfaceHits = (pvDark.match(/var\(--hpo-surface(?![\w-])/g) || []).concat(pvLight.match(/var\(--hpo-surface(?![\w-])/g) || []);
  const pvBgPlot = /\.pv-bg\s*\{[^}]*fill:\s*var\(--hpo-plot\)/.test(pvDark)
    && /\.pv-canvas\s*\{[^}]*background:\s*var\(--hpo-plot\)/.test(pvDark)
    && /\.pv-bal-pill\s*\{[^}]*background:\s*var\(--hpo-plot\)/.test(pvDark)
    && /\.pv-pill-set\s*\{[^}]*background:\s*var\(--hpo-plot\)/.test(pvDark);
  check("D4-s1-01/D4-s3-01: Process view CSS uses darkMode-literal --hpo-plot instead of HA-theme --hpo-surface",
    pvDark.length > 0 && pvSurfaceHits.length === 0 && pvBgPlot,
    `surfaceHits=${pvSurfaceHits.length} pvBgPlot=${pvBgPlot}`);

  // D4-s1-01 / D4-s3-01: BoostStrip pairs transparent HA-surface text with --hpo-text/--hpo-text-2 and accent controls with --hpo-plot.
  const boostDark = boostStyleFn(true);
  const boostRow = (/\.boost-row\s*\{([^}]*)\}/.exec(boostDark) || [])[1] || "";
  const boostPillAct = (/\.boost-pill,\s*\.boost-act\s*\{([^}]*color:[^}]*)\}/.exec(boostDark) || [])[1] || "";
  const boostNoteLine = (/\.boost-note,\s*\.boost-line\s*\{([^}]*)\}/.exec(boostDark) || [])[1] || "";
  const boostOk = /color:\s*var\(--hpo-text,/.test(boostRow) && !/--hpo-ink\b/.test(boostRow)
    && /color:\s*var\(--hpo-text-2,/.test(boostNoteLine) && !/--hpo-ink-2\b/.test(boostNoteLine)
    && /background:\s*var\(--hpo-plot,/.test(boostPillAct) && /color:\s*var\(--hpo-accent,/.test(boostPillAct);
  const boostPairLow = [];
  for (const theme of ["light", "dark"]) {
    const r = contrast(sRGB(tokens["--hpo-accent"][theme]), sRGB(tokens["--hpo-plot"][theme]));
    if (r < 4.5) boostPairLow.push(`accent/plot ${theme}=${r.toFixed(2)}`);
  }
  check("D4-s1-01/D4-s3-01: BoostStrip pairs HA-surface text with --hpo-text/--hpo-text-2 and accent controls with --hpo-plot",
    boostOk && boostPairLow.length === 0,
    `row=${boostRow.trim()} | pill=${boostPillAct.trim()} | note=${boostNoteLine.trim()} | low=${boostPairLow.join(",")}`);

  // D4-s1-02 / D4-s3-02: .pv-svg overrides global `svg { width: 100%; }` with intrinsic `width: auto` and keeps mobile scroll floors.
  const pvSvgBase = (/\.pv-svg\s*\{([^}]*)\}/.exec(pvLight) || [])[1] || "";
  const pvMobile = (/@media\s*\(max-width:\s*899px\)\s*\{([\s\S]*?\n\s*\})/.exec(pvLight) || [])[1] || "";
  check("D4-s1-02/D4-s3-02: .pv-svg sets width: auto to override global svg rule while keeping mobile scroll and min-width floors",
    /width:\s*auto\s*;/.test(pvSvgBase) && !/width:\s*100%\s*;/.test(pvSvgBase)
    && /overflow-x:\s*auto/.test(pvMobile)
    && /min-width:\s*840px/.test(pvMobile)
    && /\.pv-svg\.pv-compact\s*\{\s*min-width:\s*570px\s*;/.test(pvMobile),
    `base=${pvSvgBase.trim()} | mobile=${pvMobile.replace(/\s+/g, " ").trim()}`);
}

console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
process.exit(fails?1:0);

