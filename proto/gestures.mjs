// gestures.mjs <base card.js> <part card.js> <payload.json> [--perturb]
// The gesture half of the null control: every bound control is used once on a fresh card, in both files, the event
// bubbling as in a browser. Compared: service calls, the layout editor's state, the page, what was stopped, the markup.
// Tank, plumbing and layout-bar controls: every topology. Every other kind of control: once per page on three base topologies.
// One difference is RULED (decision A): a lit tank or plumbing button no longer opens the layout editor.
// It also prints how many elements each selector handed to listen, onButton or onField found under its root.
// --perturb (tank, plumbing and layout controls only) puts back the first design's `onButton(root, ".layout-edit-toggle", ..)`: it must fail.
import fs from "fs";
import os from "os";
import path from "path";
import { createHash } from "crypto";
import { execFileSync, spawn } from "child_process";
import { fileURLToPath } from "url";
import { DEFAULT_SPACE, HOUR, makeCardContext, loadCard, frozenDateClass, buildCard, planStates, flushHistory } from "../tests/card_rig.mjs";

process.env.TZ = "Europe/Stockholm";
const SELF = fileURLToPath(import.meta.url), repo = path.resolve(path.dirname(SELF), "..");
const argv = process.argv.slice(2), opt = (n) => (argv.find((a) => a.startsWith(`--${n}=`)) || "").slice(n.length + 3);
const [baseFile, partFile, planFile] = argv.filter((a) => !a.startsWith("--"));
const PY = `
import json, itertools
from custom_components.heatpump_optimizer import topology
from custom_components.heatpump_optimizer.setup_slots import SLOTS
out = {}
for buf, heat, valve, dhw, zones in itertools.product(["yes","no"], ["none","wood","other"], ["no","yes"], ["none","tank","combi"], ["1","2"]):
    c = {"two_zone_mode": "on" if zones == "2" else "off", "mixing_valve_mode": "smart_read" if valve == "yes" else "none",
         "wood_furnace_enabled": heat == "wood", "hybrid_source_enabled": heat == "other",
         "dhw_enabled": dhw != "none", "dhw_combi_tank_enabled": dhw == "combi"}
    if buf == "yes": c["buffer_tank_volume"] = 500
    for key, _p, _l, domains, _c in SLOTS:
        if buf == "no" and key == "buffer_tank_temp_entity": continue
        c[key] = domains[0] + ".x_" + key
    out[f"buf={buf}|heat={heat}|valve={valve}|dhw={dhw}|zones={zones}"] = topology.describe_setup(c)
print(json.dumps(out))`;
const BASES = ["buf=yes|heat=none|valve=no|dhw=tank|zones=1", "buf=yes|heat=wood|valve=yes|dhw=tank|zones=2", "buf=yes|heat=other|valve=yes|dhw=combi|zones=2"];

if (!opt("shard")) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "gestures-")), n = 48;
  fs.writeFileSync(path.join(dir, "topos.json"), execFileSync("/opt/hpo/venv-ci/bin/python", ["-c", PY],
    { cwd: repo, maxBuffer: 1 << 28, env: { ...process.env, PYTHONPATH: `${repo}/tests/hastub:${repo}` } }));
  // Forty-eight shards, two processes at a time: each shard's cards are freed with its process.
  const shard = (i) => new Promise((done, fail) =>
    spawn(process.execPath, ["--max-old-space-size=4096", SELF, ...argv, `--shard=${i}`, `--dir=${dir}`], { stdio: ["ignore", "ignore", "inherit"] })
      .on("exit", (c, sig) => (c !== 0 ? fail(new Error(`shard ${i} exited ${c ?? sig}`)) : done(JSON.parse(fs.readFileSync(path.join(dir, `${i}.json`), "utf8"))))));
  const parts = []; let next = 0;
  await Promise.all([0, 1].map(async () => { while (next < n) { const i = next++; parts[i] = await shard(i); process.stderr.write(`shard ${i} done\n`); } }));
  fs.rmSync(dir, { recursive: true, force: true });
  const rows = parts.flatMap((p) => p.rows), found = {}, kinds = new Map();
  for (const r of rows) {
    const k = kinds.get(`${r.view} ${r.kind}`) || kinds.set(`${r.view} ${r.kind}`, { n: 0, base: 0, part: 0, calls: 0, ruled: 0, diff: 0 }).get(`${r.view} ${r.kind}`);
    k.n++; k.base += r.openBase; k.part += r.openPart; k.calls += r.calls; k.ruled += r.verdict === "ruled"; k.diff += r.verdict === "diff";
  }
  console.log("view control gesture | used | editor open: base, part | with a service call | ruled | different");
  for (const [k, v] of [...kinds].sort()) console.log(`${k} | ${v.n} | ${v.base}, ${v.part} | ${v.calls} | ${v.ruled} | ${v.diff}`);
  for (const p of parts) for (const [k, n] of Object.entries(p.found)) found[k] = Math.max(found[k] ?? 0, n);
  console.log("most elements a selector found under its root:", Object.entries(found).sort().map(([k, n]) => `${k} ${n}`).join("; "));
  const zoned = new Map();
  for (const r of rows.filter((r) => r.zone)) { const k = `${r.view} ${r.kind}${r.own ? " (in a zone box)" : ""}`; zoned.set(k, (zoned.get(k) || 0) + 1); }
  console.log("zone groups, used:", [...zoned].sort().map(([k, n]) => `${k} ${n}`).join("; "));
  console.log("zone groups, views not reached:", parts.flatMap((p) => p.unreached).join(", ") || "none");
  const bad = rows.filter((r) => r.verdict === "diff");
  for (const r of bad.slice(0, 6)) console.log("DIFF", r.name, r.why);
  const threw = rows.filter((r) => r.threw);
  for (const r of threw.slice(0, 6)) console.log("THREW", r.name, r.threw);
  const seen = (re) => rows.some((r) => re.test(r.kind));
  const vacuous = [/data-tank/, /data-plumbing/, /layout-edit-toggle/].filter((re) => !seen(re)).length;
  console.log(`RESULT gestures=${rows.length} ruled=${rows.filter((r) => r.verdict === "ruled").length} different=${bad.length} threw=${threw.length} vacuous=${vacuous} zones=${rows.filter((r) => r.zone).length}`);
  process.exit(bad.length || vacuous ? 1 : 0);
}

const plan = JSON.parse(fs.readFileSync(planFile, "utf8")), FROZEN = Date.parse(plan.dhw_plan.forecast[0].t) + 6 * HOUR;
const cut = (p) => ({ ...p, forecast: p.forecast.slice(0, p.forecast.findIndex((s) => Date.parse(s.t) >= FROZEN + 6 * HOUR)) });
const short = { ...plan, space_plan: cut(plan.space_plan), dhw_plan: cut(plan.dhw_plan) };
const topos = JSON.parse(fs.readFileSync(path.join(opt("dir"), "topos.json"), "utf8"));
let partSrc = fs.readFileSync(partFile, "utf8");
if (argv.includes("--perturb")) {
  const good = 'onButton(root, "[data-layout-edit]"';
  if (!partSrc.includes(good)) throw new Error("perturbation: the toggle's binding was not found");
  partSrc = partSrc.replace(good, 'onButton(root, ".layout-edit-toggle"');
}
function side(src) {
  const rig = makeCardContext();
  Object.assign(rig.ctx, { setTimeout: () => 0, clearTimeout() {}, console: { log() {}, info() {}, warn() {}, error() {}, debug() {} } });
  const Card = loadCard(rig.ctx, src);
  rig.ctx.Date = frozenDateClass(Date, FROZEN);
  return { ...rig, Card };
}
for (const owner of ["listen", "onButton"]) partSrc = partSrc.replace(new RegExp(`(function ${owner}\\(root, sel[^)]*\\) \\{)`), "$1 globalThis.__hit?.(sel, root.querySelectorAll(sel).length);");
const found = {};
const baseSrc = fs.readFileSync(baseFile, "utf8");
// A side keeps every card it built, so both are made anew every twenty gestures.
let SIDES = [];
const freshSides = () => { SIDES = [side(baseSrc), side(partSrc)]; SIDES[1].ctx.__hit = (sel, n) => { if (n > (found[sel] ?? -1)) found[sel] = n; }; };
freshSides();
const walk = (el, out = []) => { out.push(el); for (const c of el.children) walk(c, out); return out; };
// The new mark on "Edit layout" is the one markup difference, so it is left out.
const shape = (root) => walk(root).map((e) => `${e.tagName}|${[...e.classList._s].join(".")}|${JSON.stringify({ ...e.dataset, layoutEdit: undefined })}|${e._text || ""}|${e._html || ""}|${e.value ?? ""}`).join("\n").replaceAll(` data-layout-edit="1"`, "");
// As a browser does it: from the target outwards, until a handler stops it.
async function fire(el, type, key) {
  const ev = { type, key, target: el, clientX: 0, clientY: 0, stopped: 0, prevented: 0, stopPropagation() { this.stopped = 1; }, preventDefault() { this.prevented = 1; } };
  for (let at = el; at && !ev.stopped; at = at.parentNode) {
    ev.currentTarget = at;
    for (const f of [...((at._listeners || {})[type] || [])]) await f.call(at, ev);
  }
  return `stopped=${ev.stopped} prevented=${ev.prevented}`;
}
const click = (c, sel, pick = () => true) => { const el = c.shadowRoot.querySelectorAll(sel).find(pick); if (el) for (const f of [...(el._listeners.click || [])]) f({ currentTarget: el, target: el, stopPropagation() {}, preventDefault() {} }); return !!el; };
const setup = (c) => { c._onCardClick({}); c.dialog.page = "setup"; c._render(); };
const VIEWS = {
  tile: () => true,
  dialog: (c) => { c._onCardClick({}); return true; },
  setup: (c) => { setup(c); return true; },
  layout: (c) => { setup(c); return click(c, ".layout-bar .layout-edit-toggle"); },
  process: (c) => { setup(c); return click(c, ".pv-switch .dlg-tab", (e) => e.dataset.setupView === "process"); },
  picker: (c) => { setup(c); return click(c, ".setup-hit"); },
  savings: (c) => { c._onCardClick({}); c.dialog.page = "savings"; c._render(); return true; },
  health: (c) => { c._onCardClick({}); c.dialog.page = "health"; c._render(); return true; },
  advisor: (c) => { c._onCardClick({}); c.dialog.page = "advisor"; c._render(); return true; },
};
async function card(s, topo, view, z) {
  for (const o of [s.store, s.winListeners, s.docListeners]) for (const k of Object.keys(o)) delete o[k];
  s.intervals.clear(); s.document.activeElement = s.document.body; s.Card._sharedPatternSeq = 0;
  const calls = [], st = planStates(short);
  Object.assign(st[DEFAULT_SPACE].attributes, { day_start_hour: 7, day_end_hour: 22, setup_topology: topo,
    quiet_silent_windows_spec: "daily 22:00-06:00", dhw_windows_spec: "weekdays 06:00-08:30", silent_mode_power_fraction: 0.8,
    manual_override: { active: true, expires_at: new Date(FROZEN + 3 * HOUR).toISOString(), space_slots: [], dhw_slots: [], released_space: [], released_dhw: [] },
    wood_fuel: { cheaper: true, show_whatif: true, ready: true, slots: [{ start: short.space_plan.forecast[0].t, end: short.space_plan.forecast[4].t, source: "detected" }] },
    sensor_advisor: { basis: "history", candidates: [{ key: "buffer_tank_temp_entity", label: "Buffer tank temperature", spread_c: 4.13, parameters: ["buffer_cooling_rate"], priced: true }] } });
  if (z) { // as tests/card.mjs feeds a `plan.zone_groups` case; the series cut with the forecast rows
    const n = short.space_plan.forecast.length;
    Object.assign(st[DEFAULT_SPACE].attributes, { zones: z.zones,
      zone_forecast: Object.fromEntries(Object.entries(z.zone_forecast).map(([id, v]) => [id, v.slice(0, n)])) });
    st["sensor.heat_pump_optimizer_learning_model_status"] = { state: "learning", attributes: {
      heat_loss_w_per_k: 180, heat_loss: { observable: true, samples: 3 },
      learner_progress: { house: { phase: "counting", progress: 0.3, samples: 3 }, ...z.learner_progress } } };
  }
  for (const x of topo.slots || []) if (x.entity) st[x.entity] = /^(switch|binary_sensor|input_boolean)\./.test(x.entity) ? { state: "on", attributes: {} } : { state: "21.4", attributes: { unit_of_measurement: "°C" } };
  const c = buildCard(s.Card, st, { hours: 6, what_if: true }, { language: "en", locale: { language: "en" }, user: { is_admin: true },
    callService: async (...a) => { calls.push(a); return { response: {} }; }, callApi: async () => [] });
  const reached = VIEWS[view](c); await flushHistory(); calls.length = 0;
  return { c, calls, reached, els: walk(c.shadowRoot) };
}
const kindOf = (e) => ["data-tank", "data-plumbing"].find((a) => a.slice(5) in e.dataset) || `.${[...e.classList._s].filter((x) => x !== "on")[0] || e.tagName}`;
const jobs = [];
for (const [key, topo] of Object.entries(topos)) for (const view of Object.keys(VIEWS))
  if (BASES.includes(key) || ["setup", "process"].includes(view)) jobs.push([key, topo, view]);
// A backend without a layout catalog draws the tank buttons and no "Edit layout".
for (const key of BASES) jobs.push([`${key}|catalog=none`, { ...topos[key], catalog: [] }, "setup"]);
// A house of zone groups.
for (const [k, want] of [[2, "no_valve"], [3, "no_valve"], [5, "no_valve"], [32, "no_valve"], [3, "valve_upper_direct_slab"]]) {
  const z = plan.zone_groups.find((c) => c.k === k && c.want === want);
  if (!z) throw new Error(`no zone case ${k} ${want}`);
  for (const view of ["setup", "layout", "process", "picker"]) for (let c = 0; c < (k > 5 ? 16 : 1); c++) jobs.push([`zones|k=${k}|${want}`, z.setup_topology, view, z, k > 5 ? [c, 16] : null]);
}
// What a zone group's own box holds: the <g> around its `.setup-box` whose Configure chip names a zone.
const zoneBoxes = (els) => new Set(els.filter((g) => g.children.some((c) => c.classList._s.has("setup-box"))
  && walk(g).some((e) => (e.dataset.configure || "").startsWith("zone_"))).flatMap((g) => walk(g)));
const rows = [], unreached = [];
for (let j = Number(opt("shard")); j < jobs.length; j += 48) {
  const [key, topo, view, z, slice] = jobs[j], all = BASES.includes(key) && !argv.includes("--perturb");
  const first = []; for (const s of SIDES) first.push(await card(s, topo, view, z));
  if (!first[0].reached) { if (z) unreached.push(`${key} ${view}`); continue; }
  const uses = [], once = new Map(), inZone = z ? zoneBoxes(first[0].els) : new Set();
  first[0].els.forEach((e, i) => {
    const bound = (t) => first.some((f) => ((f.els[i] || {})._listeners || {})[t]?.length);
    // Tidy tries every order of a column's boxes: with 32 groups it ends in no memory, in the base card as well. It is pressed up to 5.
    if (z && z.k > 5 && kindOf(e) === ".layout-tidy") return;
    const k = kindOf(e), key3 = /^data-/.test(k) || k.startsWith(".layout-");
    const own = !!z && !argv.includes("--perturb") && (inZone.has(e) || k === ".setup-hit");
    if (!all && !key3 && (!z || argv.includes("--perturb"))) return;
    // One of a kind is enough for the drawings' many alike rows; the tank, plumbing and layout controls are all used.
    if (!key3 && !own && (once.set(k, (once.get(k) || 0) + 1).get(k) > 1)) return;
    for (const [t, keyName] of [["click"], ["change"], ["keydown", "Enter"], ["keydown", " "]]) if (bound(t)) uses.push([i, k, t, keyName]);
  });
  // The largest house has its gestures dealt over sixteen jobs: one process cannot hold them all.
  for (const [at, [i, k, t, keyName]] of uses.filter((_, u) => !slice || u % slice[1] === slice[0]).entries()) {
    if (at % 20 === 0) freshSides();
    const got = [];
    for (const s of SIDES) {
      const r = await card(s, topo, view, z); let how, threw = "";
      try { how = await fire(r.els[i], t, keyName); await flushHistory(); } catch (e) { threw = `${e && e.message}`; }
      got.push({ calls: JSON.stringify(r.calls), n: r.calls.length, open: r.c.layoutEditor.editing(), page: r.c.dialog.page, how, threw,
        draft: JSON.stringify(r.c.setup.plumbingDraft ?? null), shape: createHash("sha1").update(shape(r.c.shadowRoot)).digest("base64") });
    }
    const [a, b] = got, off = Object.keys(a).filter((x) => a[x] !== b[x]);
    const ruled = /^data-(plumbing|tank)$/.test(k) && a.open && !b.open && off.every((x) => x === "open" || x === "shape");
    rows.push({ name: `${key} ${view} #${i}`, view, zone: z ? 1 : 0, own: +inZone.has(first[0].els[i]), kind: `${k} ${t}${keyName ? ` '${keyName}'` : ""}`, openBase: +a.open, openPart: +b.open, calls: +(a.n > 0),
      threw: a.threw || b.threw, verdict: !off.length ? "same" : ruled ? "ruled" : "diff", why: off.map((x) => (x === "shape" ? "markup" : `${x}: ${a[x]} -> ${b[x]}`)).join("; ") });
  }
}
fs.writeFileSync(path.join(opt("dir"), `${opt("shard")}.json`), JSON.stringify({ rows, found, unreached }));
process.exit(0);
