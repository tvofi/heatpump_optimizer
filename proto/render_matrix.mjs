// render_matrix.mjs <base card.js> <new card.js> <payload.json> [--perturb]
// Runs itself as two --shard=i/2 workers. About 3 min on a busy 4-core machine.
// Null control of a card refactoring: both files must render identical markup in every cell.
import fs from "fs";
import path from "path";
import os from "os";
import { createHash } from "crypto";
import { execFileSync, spawn } from "child_process";
import { fileURLToPath } from "url";
import {
  DEFAULT_SPACE, DEFAULT_DHW, SOLAR_ID, HOUR, makeCardContext, loadCard,
  frozenDateClass, buildCard, planStates, flushHistory,
} from "../tests/card_rig.mjs";

process.env.TZ = "Europe/Stockholm";
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const perturb = argv.includes("--perturb");
const [baseFile, newFile, planFile] = argv.filter((a) => !a.startsWith("--"));
const plan = JSON.parse(fs.readFileSync(planFile, "utf8"));
const FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
// The topology and sensor-slot families do not depend on the horizon: they draw a
// 12 h cut of the payload, which keeps thousands of cells near a minute or two.
const cut = (p) => ({ ...p, forecast: p.forecast.slice(0, p.forecast.findIndex((s) => Date.parse(s.t) >= FROZEN + 6 * HOUR)) });
const short = { ...plan, space_plan: cut(plan.space_plan), dhw_plan: cut(plan.dhw_plan) };

// --- topologies, from the backend's own describe_setup ----------------------
const BASES = { // the three base topologies the sensor slots are varied on
  plain: "buf=yes|heat=none|valve=no|dhw=tank|zones=1",
  wood: "buf=yes|heat=wood|valve=yes|dhw=tank|zones=2",
  other: "buf=yes|heat=other|valve=yes|dhw=combi|zones=2",
};
const PY = `
import json, sys, itertools
from custom_components.heatpump_optimizer import topology, const
from custom_components.heatpump_optimizer.setup_slots import SLOTS
BASES = json.loads(sys.argv[1])
def config(a, drop=None):
    c = {"two_zone_mode": "on" if a["zones"] == "2" else "off",
         "mixing_valve_mode": "smart_read" if a["valve"] == "yes" else "none",
         "wood_furnace_enabled": a["heat"] == "wood",
         "hybrid_source_enabled": a["heat"] == "other",
         "dhw_enabled": a["dhw"] != "none",
         "dhw_combi_tank_enabled": a["dhw"] == "combi"}
    if a["buf"] == "yes": c["buffer_tank_volume"] = 500
    for key, _p, _l, domains, _c in SLOTS:
        if key == drop or (a["buf"] == "no" and key == "buffer_tank_temp_entity"): continue
        c[key] = domains[0] + ".x_" + key
    return c
out = {"topos": {}, "empty": {}}
axes = {"buf": ["yes","no"], "heat": ["none","wood","other"], "valve": ["no","yes"], "dhw": ["none","tank","combi"], "zones": ["1","2"]}
for vals in itertools.product(*axes.values()):
    a = dict(zip(axes, vals))
    out["topos"]["|".join(k+"="+v for k,v in a.items())] = topology.describe_setup(config(a))
for name, key in BASES.items():
    a = dict(x.split("=") for x in key.split("|"))
    for s in out["topos"][key]["slots"]:
        if s["entity"]:
            out["empty"][name + "/" + s["key"]] = topology.describe_setup(config(a, s["key"]))
print(json.dumps(out))
`;
const { topos, empty } = JSON.parse(execFileSync("/opt/hpo/venv-ci/bin/python", ["-c", PY, JSON.stringify(BASES)], {
  cwd: repo, encoding: "utf8", maxBuffer: 1 << 28,
  env: { ...process.env, PYTHONPATH: `${repo}/tests/hastub:${repo}` },
}));

// --- states -----------------------------------------------------------------
const liveOf = (id) => id.startsWith("switch.") || id.startsWith("binary_sensor.") || id.startsWith("input_boolean.")
  ? { state: "on", attributes: {} }
  : { state: "21.4", attributes: { unit_of_measurement: "°C" } };
const attrsDhwSched = { day_start_hour: 7, day_end_hour: 22 };
function states({ horizon = plan, topo, sensor = {}, plans = {}, space = {}, dhw = {}, zones } = {}) {
  const st = planStates(horizon);
  Object.assign(st[DEFAULT_SPACE].attributes, attrsDhwSched, {
    sensor_advisor: { basis: "history", candidates: [
      { key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true },
      { key: "outdoor_temp_entity", label: "Outdoor temperature", priced: false, reason: "weather_backed" }] },
  }, space);
  Object.assign(st[DEFAULT_DHW].attributes, attrsDhwSched, dhw);
  if (topo) st[DEFAULT_SPACE].attributes.setup_topology = topo;
  if (zones) { // as tests/card.mjs feeds a `plan.zone_groups` case; the series cut with the forecast rows
    const rows = horizon.space_plan.forecast.length;
    Object.assign(st[DEFAULT_SPACE].attributes, { zones: zones.zones,
      zone_forecast: Object.fromEntries(Object.entries(zones.zone_forecast).map(([id, v]) => [id, v.slice(0, rows)])) });
    st["sensor.heat_pump_optimizer_learning_model_status"] = { state: "learning", attributes: {
      heat_loss_w_per_k: 180, heat_loss: { observable: true, samples: 3 },
      learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3 }, ...zones.learner_progress } } };
  }
  st["sensor.heat_pump_optimizer_predicted_savings"] = { state: "12.34", attributes: { unit_of_measurement: "SEK" } };
  st["sensor.heat_pump_optimizer_optimization_score"] = { state: "82", attributes: { envelope: 90, machine: 75 } };
  for (const s of (topo && topo.slots) || []) {
    if (!s.entity) continue;
    const mode = sensor[s.key] || "live";
    st[s.entity] = mode === "live" ? liveOf(s.entity) : { state: mode, attributes: {} };
  }
  for (const [kind, mode] of Object.entries(plans)) {
    const id = { space: DEFAULT_SPACE, dhw: DEFAULT_DHW, solar: SOLAR_ID }[kind];
    if (mode === "missing") delete st[id];
    else if (mode !== "live") st[id] = { ...st[id], state: mode };
  }
  return st;
}

// --- cells ------------------------------------------------------------------
const noop = { stopPropagation() {}, preventDefault() {} };
const press = (card, sel, pick = () => true) => {
  const el = card.shadowRoot.querySelectorAll(sel).find(pick);
  if (!el) return false;
  (el._listeners.click || []).forEach((f) => f({ currentTarget: el, target: el, ...noop }));
  return true;
};
const unreached = new Map();
const miss = (view, why = "") => { const k = `${view}${why && ` ${why}`}`; unreached.set(k, (unreached.get(k) || 0) + 1); };
const open = (c, page) => {
  c._onCardClick({});
  if (page) { c.dialog.page = page; c._render(); }
};
const VIEWS = {
  tile: () => {},
  dialog: (c) => open(c),
  whatif: (c) => { open(c); if (!c.shadowRoot.querySelector(".wi-add-quiet")) miss("whatif"); },
  setup: (c) => open(c, "setup"),
  savings: (c) => open(c, "savings"),
  health: (c) => open(c, "health"),
  advisor: (c) => open(c, "advisor"),
  layout: (c) => { open(c, "setup"); if (!press(c, ".layout-bar .layout-edit-toggle")) miss("layout"); },
  process: (c) => { open(c, "setup"); if (!press(c, ".pv-switch .dlg-tab", (e) => e.dataset.setupView === "process")) miss("process", c.dialog.page === "setup" && c.shadowRoot.querySelector(".setup-page") ? "no switch" : "no setup page"); },
  picker: (c, cell) => {
    open(c, "setup");
    const hit = () => press(c, ".setup-hit", (h) => h.dataset.key === cell.pick);
    if (hit()) return;
    // An empty slot sits behind its place's fold row: open folds until it shows.
    const folds = c.shadowRoot.querySelectorAll(".setup-fold-hit").length;
    for (let i = 0; i < folds; i++) {
      press(c, ".setup-fold-hit", (h) => h === c.shadowRoot.querySelectorAll(".setup-fold-hit")[i]);
      if (hit()) return;
    }
    miss("picker", cell.pick);
  },
  card_process: null,
};
const cells = [];
const add = (family, axes, view, spec, extra = {}) =>
  cells.push({ name: [family, ...Object.entries(axes).map(([k, v]) => `${k}=${v}`), view].join(" "),
    family, axes: { ...axes, view }, view, spec, ...extra });

for (const [key, topo] of Object.entries(topos)) {
  const axes = Object.fromEntries(key.split("|").map((x) => x.split("=")));
  for (const view of ["tile", "dialog", "setup", "layout", "process", "card_process", "health", "advisor"])
    if (axes.buf === "yes" || ["tile", "setup", "process", "card_process"].includes(view))
      add("topology", axes, view, { topo, horizon: short });
}
// Sensor slots: every view on the wood base, the two setup drawings on the other one (the plain base's slots are a subset).
for (const [name, key] of Object.entries(BASES).filter(([n]) => n !== "plain")) {
  for (const slot of topos[key].slots) {
    if (!slot.entity) continue;
    for (const mode of ["live", "unavailable", "unknown", "empty"]) {
      const spec = mode === "empty" ? { topo: empty[`${name}/${slot.key}`] }
        : { topo: topos[key], sensor: { [slot.key]: mode } };
      spec.horizon = short;
      for (const view of name === "wood" ? ["setup", "picker", "process", "card_process", "health"] : ["setup", "card_process"])
        add("slot", { base: name, slot: slot.key, sensor: mode }, view, spec, { pick: slot.key });
    }
  }
}
for (const [name, key] of Object.entries(BASES).filter(([n]) => n !== "other")) {
  for (const which of ["all", "space", "dhw", "solar"]) {
    for (const mode of ["live", "unavailable", "unknown", "missing"]) {
      const plans = which === "all" ? { space: mode, dhw: mode, solar: mode } : { [which]: mode };
      for (const view of ["tile", "dialog", "setup", "process", "card_process", "health", "advisor", "savings"])
        add("plan", { base: name, which, plan: mode }, view, { topo: topos[key], plans });
    }
  }
}
const expiry = { none: null, today: new Date(FROZEN + 3 * HOUR).toISOString(), tomorrow: new Date(FROZEN + 24 * HOUR).toISOString(),
  in3days: new Date(FROZEN + 72 * HOUR).toISOString(), invalid: "not-a-date" };
const quiet = { none: {}, set: { quiet_silent_windows_spec: "daily 22:00-06:00", quiet_off_windows_spec: "weekend 01:00-03:00",
  silent_mode_power_fraction: 0.8, quiet_silent_not_enforced: true } };
const weekly = { none: {}, daily: { dhw_windows: "06:00-08:30" },
  weekly: { dhw_windows: "06:00-08:30", dhw_windows_spec: "weekdays 06:00-08:30, weekend 08:00-09:30" } };
const wood = { none: undefined, ready: { cheaper: true, show_whatif: true, ready: true, slots: [] },
  lane: { cheaper: false, show_whatif: true, ready: true, slots: [{ start: plan.space_plan.forecast[0].t, end: plan.space_plan.forecast[4].t, source: "detected" }] } };
const sched = (e, q, w, f) => {
  const info = e === "none" ? {} : { manual_override: { active: true, expires_at: expiry[e], space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] } };
  return { topo: topos[BASES.wood], space: { ...info, ...quiet[q], ...(wood[f] ? { wood_fuel: wood[f] } : {}) }, dhw: { ...info, ...weekly[w] } };
};
for (const lang of ["en", "sv", "de"])
  for (const e of Object.keys(expiry)) for (const q of Object.keys(quiet)) for (const w of Object.keys(weekly))
    for (const f of Object.keys(wood))
      for (const view of ["tile", "whatif"]) {
        if (view === "whatif" && f !== "none" && !(q === "set" && w === "weekly")) continue;
        if (lang !== "en" && (f !== "none" || w === "daily")) continue;
        add("sched", { lang, expiry: e, quiet: q, weekly: w, woodfuel: f }, view, sched(e, q, w, f), { lang });
      }
for (const lang of ["en", "sv", "de"])
  for (const [name, key] of Object.entries(BASES))
    for (const view of ["tile", "dialog", "setup", "layout", "process", "card_process", "health", "advisor", "savings"])
      add("lang", { base: name, lang }, view, { topo: topos[key], sensor: { indoor_temp_entity: "unknown" } }, { lang });

// A house of zone groups (`plan.zone_groups`), with the boxes where the drawing puts them and with two moved.
for (const z of plan.zone_groups) {
  const group = Object.keys(z.setup_topology.zone_emitters).find((p) => p.startsWith("zone_"));
  for (const positions of ["unset", "set"]) {
    const topo = positions === "set" ? { ...z.setup_topology, positions: { heat_pump: [40, 300], [group]: [420, 260] } } : z.setup_topology;
    for (const view of ["tile", "dialog", "setup", "layout", "process", "card_process", "health"])
      add("zones", { groups: z.k, layout: z.want, positions }, view, { topo, horizon: short, zones: z });
  }
}

// --- render -----------------------------------------------------------------
const NODE_INTERNALS = new Set(["tagName", "children", "style", "_html", "_text", "_listeners", "dataset", "classList", "parentNode", "shadowRoot"]);
// tests/card_drift.mjs's serialiser: the parsed tree plus everything written after the parse.
function serialize(node, out) {
  const attrs = Object.keys(node).filter((k) => !NODE_INTERNALS.has(k) && typeof node[k] !== "function").sort()
    .map((k) => `${k}=${node[k]?.tagName ? `<${node[k].tagName} ${[...node[k].classList._s].join(".")} ${JSON.stringify(node[k].dataset)}>` : JSON.stringify(node[k])}`);
  if (node.classList._s.size) attrs.push(`classes=${JSON.stringify([...node.classList._s])}`);
  for (const [n, o] of [["dataset", node.dataset], ["style", node.style]])
    if (Object.keys(o).length) attrs.push(`${n}=${JSON.stringify(o)}`);
  out.push(`<${node.tagName} ${attrs.join(" ")}>`);
  if (node._text) out.push(`text=${JSON.stringify(node._text)}`);
  if (node._html) out.push(node._html);
  for (const c of node.children) serialize(c, out);
  out.push("</>");
  return out;
}
function makeSide(src) {
  const rig = makeCardContext();
  Object.assign(rig.ctx, { setTimeout: () => 0, clearTimeout() {}, console: { log() {}, info() {}, warn() {}, error() {}, debug() {} } });
  const Card = loadCard(rig.ctx, src);
  rig.ctx.Date = frozenDateClass(Date, FROZEN);
  return { ...rig, Card };
}
async function render(side, cell) {
  for (const o of [side.store, side.winListeners, side.docListeners]) for (const k of Object.keys(o)) delete o[k];
  side.intervals.clear();
  side.document.activeElement = side.document.body;
  side.Card._sharedPatternSeq = 0;
  const lang = cell.lang || "en";
  const hass = { language: lang, locale: { language: lang }, user: { is_admin: true },
    callService: async () => ({ response: {} }), callApi: async () => [] };
  const st = states(cell.spec);
  try {
    let c;
    if (cell.view === "card_process") {
      c = new (side.ctx.customElements.get("heatpump-optimizer-process-card"))();
      c.setConfig({ type: "custom:heatpump-optimizer-process-card" });
      c.hass = { states: st, ...hass };
    } else {
      c = buildCard(side.Card, st, { ...(cell.spec.horizon ? { hours: 6 } : {}), ...(cell.view === "whatif" ? { what_if: true } : {}) }, hass);
      VIEWS[cell.view](c, cell);
    }
    await flushHistory();
    // P2 marks "Edit layout" with `data-layout-edit`; that attribute is the one markup difference.
    return serialize(c.shadowRoot, []).join("\n").replaceAll(` data-layout-edit="1"`, "").replaceAll(` dataset={"layoutEdit":"1"}`, "");
  } catch (e) {
    return `THREW: ${e && e.message}`;
  }
}

const baseSrc = fs.readFileSync(baseFile, "utf8");
let newSrc = fs.readFileSync(newFile, "utf8");
if (perturb) {
  const re = /(const hasNoState = \(st\) =>\s*!st \|\| st\.state === "unavailable") \|\| st\.state === "unknown"/;
  if (!re.test(newSrc)) throw new Error("perturbation: hasNoState definition not found");
  newSrc = newSrc.replace(re, "$1");
}
const A = makeSide(baseSrc), B = makeSide(newSrc);
const shard = argv.find((x) => x.startsWith("--shard="));
if (shard) {
  const [si, sn] = shard.slice(8).split("/").map(Number);
  const out = [];
  for (let i = si; i < cells.length; i += sn) {
    const cell = cells[i];
    const x = await render(A, cell), y = await render(B, cell);
    const r = { i, hash: createHash("sha1").update(x).digest("base64") };
    const bad = [x, y].find((t) => t.startsWith("THREW"));
    if (bad) r.threw = bad.slice(0, 160);
    if (x !== y) {
      let k = 0;
      while (k < x.length && x[k] === y[k]) k++;
      r.diff = `DIFF ${cell.name} | base=${JSON.stringify(x.slice(k, k + 80))} | new=${JSON.stringify(y.slice(k, k + 80))}`;
    }
    out.push(r);
  }
  fs.writeFileSync(argv.find((x) => x.startsWith("--out=")).slice(6), JSON.stringify({ out, unreached: [...unreached] }));
  process.exit(0);
}
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "render-matrix-"));
const parts = await Promise.all([0, 1].map((i) => new Promise((done, fail) => {
  const file = path.join(dir, `${i}.json`);
  spawn(process.execPath, [fileURLToPath(import.meta.url), ...argv, `--shard=${i}/2`, `--out=${file}`], { stdio: ["ignore", "ignore", "inherit"] })
    .on("exit", (code) => (code ? fail(new Error(`shard ${i} exited ${code}`)) : done(JSON.parse(fs.readFileSync(file, "utf8")))));
})));
fs.rmSync(dir, { recursive: true, force: true });
for (const part of parts) for (const [v, n] of part.unreached) unreached.set(v, (unreached.get(v) || 0) + n / 2); // both sides count
let different = 0, threw = 0;
const outputs = new Set();
for (const r of parts.flatMap((p) => p.out).sort((x, y) => x.i - y.i)) {
  const cell = cells[r.i];
  cell.out = r.hash; cell.diff = !!r.diff;
  outputs.add(r.hash);
  if (r.threw && threw++ < 5) console.log("THREW", cell.name, r.threw);
  if (r.diff) { different++; console.log(r.diff); }
}

// An axis is live when two cells differing ONLY in it render differently.
const AXES = ["buf", "heat", "valve", "dhw", "zones", "view", "slot", "sensor", "which", "plan", "lang", "expiry", "quiet", "weekly", "woodfuel", "base", "groups", "layout", "positions"];
console.log("\naxis | cells | distinct outputs | effective groups | differing cells");
let vacuous = 0;
for (const axis of AXES) {
  const mine = cells.filter((c) => axis in c.axes);
  const groups = new Map();
  for (const c of mine) {
    const k = JSON.stringify([c.family, Object.entries(c.axes).filter(([n]) => n !== axis)]);
    (groups.get(k) || groups.set(k, new Set()).get(k)).add(c.out);
  }
  const eff = [...groups.values()].filter((s) => s.size > 1).length;
  const distinct = new Set(mine.map((c) => c.out)).size;
  console.log(`${axis} | ${mine.length} | ${distinct} | ${eff}/${groups.size} | ${mine.filter((c) => c.diff).length}`);
  if (distinct < 2 || !eff) { console.log(`VACUOUS ${axis}`); vacuous++; }
}
const inert = [];
for (const k of new Set(cells.filter((c) => c.family === "slot").map((c) => `${c.axes.base}/${c.axes.slot}`))) {
  const by = new Map();
  for (const c of cells.filter((c) => c.family === "slot" && `${c.axes.base}/${c.axes.slot}` === k))
    (by.get(c.view) || by.set(c.view, new Set()).get(c.view)).add(c.out);
  if ([...by.values()].every((s) => s.size < 2)) inert.push(k);
}
console.log(`slots whose four states never change any view: ${inert.join(", ") || "none"}`);
console.log(`views not reached (cells): ${[...unreached].map(([v, n]) => `${v}=${n}`).join(", ") || "none"}; threw=${threw}`);
console.log(`RESULT cells=${cells.length} distinct=${outputs.size} different=${different}`);
process.exit(different || vacuous || threw ? 1 : 0);
