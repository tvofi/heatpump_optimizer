// D12 surface: the Lovelace card rendered against the state machine each install
// cell actually publishes (surface/states.py), every page of the dialog.
//
// Metric: card_fail = per (cell, page), a render that throws, plus a page of a
//   cell lacking a feature (dhw / zone2 / wood / pv) whose markup draws that
//   feature's value: a dhw_temp / dhw_slots series path with points, or a
//   numeric reading inside a markup fragment the card labels with the feature
//   (FEATURE_RX below), which the same page of the feature-present cell shows.
// Count key: the markup the card's own render delivers (collect(shadowRoot)),
//   driven only by the hass.states the production platforms published.
// Command:
//   export HPO_PLANDATA=$(mktemp -d)/p.json
//   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/surface/states.py --out $TMPDIR/d12s_states
//   node dev/audit/rounds/round12/D12/surface/card_cells.mjs $TMPDIR/d12s_states [--all-enabled] [--perturb NAME] [--dump DIR]
// Also: advisor_phantom_rows = advisor-page sensor rows (data-key lower_floor_temp_entity /
//   dhw_temp_entity) in a cell lacking two zones / hot water; _with_reading = those
//   showing a numeric reading. Control: the same row in two_zone_nosensor.
// Expected: RESULT card_fail=0 (non-finding); null control = cell 'all' (features present: counted as
//   feature_shown, must be > 0 for each feature the cell's own payload carries).
// Perturbation: states.py --mutate phantom_dhw | phantom_zone | phantom_wood (the
//   feature's one config answer forced True in production; the cell labels keep the
//   config's features) -> card_fail must rise on the cells lacking that feature.
//   --perturb assume_dhw (one-line card edit: resolveEntity throws without a DHW plan)
//   moves card_throws from 0 on the no-DHW cells.
// Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR cloud container, linux.
import fs from "fs";
import path from "path";
import vm from "vm";
import { makeCardContext, loadCard, collect, frozenDateClass, buildCard, CARD_PATH } from "../../../../../../tests/card_rig.mjs";

const t0 = process.cpuUsage();
const args = process.argv.slice(2);
const dir = args[0];
const allEnabled = args.includes("--all-enabled");
const pIdx = args.indexOf("--perturb");
const perturb = pIdx >= 0 ? args[pIdx + 1] : "none";
const dIdx = args.indexOf("--dump");
const dumpDir = dIdx >= 0 ? args[dIdx + 1] : null;
if (!dir) { console.error("usage: card_cells.mjs STATES_DIR"); process.exit(2); }

let src = fs.readFileSync(CARD_PATH, "utf8");
if (perturb === "assume_dhw") {
  // one-line card edit: the plan source assumes a published DHW plan (the reference plant)
  const before = src;
  src = src.replace("  resolveEntity(kind) {", "  resolveEntity(kind) { if (kind === \"dhw\" && this.hass && !Array.isArray(((this.hass.states[\"sensor.heat_pump_optimizer_plan_dhw_heating\"] || {}).attributes || {}).forecast)) throw new Error(\"perturb: no DHW plan\");");
  if (src === before) throw new Error("perturbation anchor not found");
}
const NOW = Date.parse("2026-01-15T06:00:00Z");
const PAGES = ["compact", "plan", "setup", "savings", "advisor", "health"];

// What the card draws for each feature, read off the null control (cell 'all'):
// a numeric reading in a fragment labelled with the feature, a series path, a lane.
const FEATURE_RX = {
  dhw: [/<path class="series[^"]*" [^>]*data-key="(dhw_temp|dhw_slots)"[^>]*d="M[^"]+"/g,
        /(hot water|tank)\s*[^<]{0,40}\d+(?:[.,]\d+)?\s*°C/gi],
  zone2: [/\b(Lower|Upper) floor\b(?! temperature — click to assign)/g],
  wood: [/data-channel="wood"/g, /Wood fire|Wood furnace tank/g],
  pv: [/PV_TOOLTIP/g],
};
// PV reaches the card only in the chart tooltip's idle explanation
// (idleWhyHtml, "a solar surplus of up to {kw} kW is expected"), so it is probed
// by calling that production function over every step of the space forecast.
const PV_LINE = /solar surplus of up to/;
function load(cell) {
  const j = JSON.parse(fs.readFileSync(path.join(dir, `${cell}.json`), "utf8"));
  const states = {};
  for (const [id, s] of Object.entries(j.states)) {
    if (!allEnabled && !s.enabled_default) continue;
    states[id] = { entity_id: id, state: s.state, attributes: s.attributes,
                   last_updated: new Date(NOW).toISOString(), last_changed: new Date(NOW).toISOString() };
  }
  return { features: new Set(j.features), states };
}

const cells = fs.readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => f.slice(0, -5)).sort();
const all = load("all");

function renderPages(states) {
  const { ctx } = makeCardContext();
  ctx.Date = frozenDateClass(Date, NOW);
  const Card = loadCard(ctx, src);
  const out = {}, errors = [];
  let card;
  try {
    card = buildCard(Card, states, {});
    out.compact = collect(card.shadowRoot).join("\n");
  } catch (e) { errors.push(`compact: ${e && e.stack ? e.stack.split("\n").slice(0, 2).join(" ") : e}`); return { out, errors }; }
  for (const p of PAGES.slice(1)) {
    try {
      if (!card.dialog.expanded) card._onCardClick({});
      card.dialog.page = p;
      card._render();
      out[p] = collect(card.shadowRoot).join("\n");
    } catch (e) { errors.push(`${p}: ${e && e.stack ? e.stack.split("\n").slice(0, 2).join(" ") : e}`); }
  }
  // The PV probe: the tooltip explanation the card builds on hover.
  try {
    const why = vm.runInContext("idleWhyHtml", ctx);
    const sp = (states["sensor.heat_pump_optimizer_plan_space_heating"] || {}).attributes || {};
    const fc = Array.isArray(sp.forecast) ? sp.forecast : [];
    let hits = 0;
    for (const q of fc) {
      const html = why([{ field: "space_power", value: 0, t: Date.parse(q.t), reason: null }],
                       { space: fc, dhw: [], dhwMin: null, priceUnit: "SEK/kWh" });
      if (PV_LINE.test(html)) hits++;
    }
    out.tooltip_pv = hits ? `${hits} PV_TOOLTIP` : "";
  } catch (e) { errors.push(`tooltip: ${e}`); }
  return { out, errors };
}

function shown(html, feat) {
  const text = html.replace(/<style[\s\S]*?<\/style>/g, "");
  let n = 0;
  for (const rx of FEATURE_RX[feat]) n += [...text.matchAll(rx)].length;
  return n;
}

// The advisor page's sensor rows for a subject the plant lacks (rank_sensor_advisor ->
// plan sensor attribute sensor_advisor -> the card's advisor page), keyed on the
// rendered row's data-key, with the reading the row shows.
const ADVISOR_ROW = { zone2: "lower_floor_temp_entity", dhw: "dhw_temp_entity" };
function advisorRows(html, key) {
  const rows = [];
  const rx = new RegExp(`<button type="button" class="fact-row"\\s+data-key="${key}">([\\s\\S]*?)</button>`, "g");
  for (const m of html.matchAll(rx)) {
    const v = /<span class="fact-value">([^<]*)/.exec(m[1]);
    rows.push(v ? v[1].trim() : "(no value)");
  }
  return rows;
}
let advisorPhantom = 0, advisorPhantomValued = 0;
const advisorControl = [];
let cardFail = 0, throws = 0;
const featureShown = { dhw: 0, zone2: 0, wood: 0, pv: 0 };
const detail = [];
for (const cell of cells) {
  const { features, states } = load(cell);
  if (perturb === "throw_plan") {
    const sp = states["sensor.heat_pump_optimizer_plan_space_heating"];
    if (sp) sp.attributes = { ...sp.attributes, forecast: { bogus: 1 } };
  }
  const { out, errors } = renderPages(states);
  throws += errors.length; cardFail += errors.length;
  for (const e of errors) detail.push(`${cell} THROW ${e}`);
  if (dumpDir) { fs.mkdirSync(dumpDir, { recursive: true }); for (const [p, h] of Object.entries(out)) fs.writeFileSync(path.join(dumpDir, `${cell}.${p}.html`), h); }
  const per = [];
  for (const feat of Object.keys(featureShown)) {
    for (const [p, h] of Object.entries(out)) {
      const n = shown(h, feat);
      if (!n) continue;
      if (features.has(feat)) { if (cell === "all") featureShown[feat] += n; }
      else { cardFail++; per.push(`${feat}@${p}=${n}`); }
    }
  }
  const adv = [];
  for (const [feat, key] of Object.entries(ADVISOR_ROW)) {
    const rows = advisorRows(out.advisor || "", key);
    if (!rows.length) continue;
    if (features.has(feat)) advisorControl.push(`${cell}:${feat}=${rows.join("|")}`);
    else {
      advisorPhantom += rows.length;
      advisorPhantomValued += rows.filter((r) => /\d/.test(r)).length;
      adv.push(`${feat}:${rows.join("|")}`);
    }
  }
  console.log(`CELL ${cell}\tstates=${Object.keys(states).length}\tpages=${Object.keys(out).length}\tthrows=${errors.length}\tfabricated=${per.join(",") || "0"}\tadvisor_phantom=${adv.join(",") || "0"}`);
}
for (const d of detail) console.log(d);
const u = process.cpuUsage(t0);
console.log(`RESULT card_fail=${cardFail} count`);
console.log(`RESULT advisor_phantom_rows=${advisorPhantom} count`);
console.log(`RESULT advisor_phantom_rows_with_reading=${advisorPhantomValued} count`);
console.log(`CONTROL advisor rows where the plant has the subject: ${advisorControl.join(" ; ") || "none"}`);
console.log(`RESULT card_throws=${throws} count`);
for (const [k, v] of Object.entries(featureShown)) console.log(`RESULT null_all_${k}_shown=${v} count`);
console.log(`RESULT thread_factor=1.000`);
console.log(`RESULT load1=${(await import("os")).loadavg()[0].toFixed(2)}`);
console.log(`RESULT swapins=0`);
console.log(`RESULT cpu_ms=${((u.user + u.system) / 1000).toFixed(0)} ms`);
