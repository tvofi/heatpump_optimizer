// D4-k2 cell C2: the dashboard card's configuration side (step M2, setup
// ergonomics) -- setConfig validation, getStubConfig, the visual editor
// (getConfigElement -> heatpump-optimizer-card-editor), and what the card says
// when it is misconfigured. Plotted states are out of scope.
//
// Metrics (one line each; all are counts, tolerance 0):
//   malformed_accepted      probes of a DOCUMENTED key with a wrong-typed value
//                           that setConfig accepts without an error AND whose raw
//                           value then appears in the rendered card (key: the
//                           card's rendered innerHTML, via the real parseConfig
//                           and render). Universe: TYPE_PROBES below.
//   malformed_rejected_named   probes rejected with a message quoting the key
//   wrong_entity_silent     plan kinds (space, dhw, solar) where configuring an
//                           EXISTING integration sensor that is not that kind's
//                           plan sensor (one the editor's own picker offers)
//                           drops series the default config draws (key:
//                           card._series[].hasData) while no rendered text names
//                           `<kind>_entity` (key: rendered innerHTML)
//   editor_fields / editor_fields_term_no_helper   ha-form fields the editor
//                           builds (schema walked, expandable children included),
//                           and those whose English label holds a unit, an
//                           acronym or a physics term (TERM regex) yet the form
//                           has no helper text for them (key: the live
//                           editor._form.computeHelper(field) result)
//   editor_label_raw_keys   labels that come back as a raw `editor.*` key, per
//                           language
//   editor_roundtrip_rejects   configs the editor emits that setConfig refuses
//   cfg_error_untranslated  cfg_* errors whose text in a non-English language is
//                           the English text, or that fail to quote their key
//   stub_ok                 1 when getStubConfig passes setConfig
//   stub_preview_names_key  1 when the stub's empty-house render names space_entity
//
// Run (from the repository root; writes nothing but a temp dir):
//   T=$(mktemp -d); export HPO_PLANDATA=$T/plandata.json; \
//   PYTHONPATH=tests/hastub python3 tests/plan_view.py >/dev/null && \
//   node dev/audit/rounds/r12pre/D4-k2/C/card_config.mjs
// Optional: CARD=<path> runs against another copy of the card (perturbations).
// Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared Linux sandbox.
// Instrumented symbols: heatpump-optimizer-card.js parseConfig (via setConfig),
// PlanSource.resolveEntity / diagnose (via render), HeatpumpOptimizerCardEditor
// _schema/_upgrade/_onValueChanged.
import fs from "fs";
import {
  CARD_PATH, EDITOR_TAG, makeCardContext, loadCard, collect, buildCard,
  planStates, frozenDateClass,
} from "../../../../../../tests/card_rig.mjs";

const t0cpu = process.cpuUsage();
if (!process.env.HPO_PLANDATA || !fs.existsSync(process.env.HPO_PLANDATA)) {
  console.error("set HPO_PLANDATA to a private path and run tests/plan_view.py first");
  process.exit(2);
}
const plan = JSON.parse(fs.readFileSync(process.env.HPO_PLANDATA, "utf8"));
const src = fs.readFileSync(process.env.CARD || CARD_PATH, "utf8");
const origInfo = console.info;
console.info = () => {};
const consoleErrors = [];

function mk() {
  const c = makeCardContext();
  const now = Date.parse(plan.space_plan.forecast[0].t) + 3600e3;
  c.ctx.Date = frozenDateClass(Date, now);
  c.ctx.console = { ...console, error: (...a) => consoleErrors.push(a.join(" ")), warn: () => {} };
  return { c, Card: loadCard(c.ctx, src) };
}
const htmlOf = (card) => collect(card.shadowRoot).join("\n");
const textOf = (h) => h.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ");
const R = {};
const DETAIL = [];

// ---- 1. wrong-typed values of documented keys -------------------------------
const TYPE_PROBES = [
  ["title", 5], ["space_entity", 5], ["dhw_entity", true], ["solar_entity", {}],
  ["hours", "abc"], ["hours", 0], ["what_if", "yes"], ["show_stats", 1],
  ["show_boost", "no"], ["show_scenario_savings", "x"], ["series", "price"],
  ["series", { pricee: true }], ["series", { price: "on" }],
  ["currency", 5], ["currency", {}], ["currency", ["EUR"]],
];
const rendered = (v) => (typeof v === "object" ? String(v) : String(v));
R.malformed_accepted = 0; R.malformed_rejected_named = 0; R.malformed_rejected_unnamed = 0;
for (const [k, v] of TYPE_PROBES) {
  const { Card } = mk();
  try {
    const card = buildCard(Card, planStates(plan), { [k]: v });
    const h = textOf(htmlOf(card));
    const raw = rendered(v);
    const shown = h.includes(`${raw}/kWh`) || h.includes(`${raw} `) && raw === "[object Object]";
    if (shown || h.includes("[object Object]")) {
      R.malformed_accepted++;
      const m = h.match(new RegExp(`.{0,30}${raw.replace(/[[\]]/g, "\\$&")}/kWh.{0,10}`));
      DETAIL.push(`malformed_accepted: ${k}=${JSON.stringify(v)} rendered "${m ? m[0].trim() : raw}"`);
    } else {
      DETAIL.push(`accepted_not_shown: ${k}=${JSON.stringify(v)}`);
    }
  } catch (e) {
    if (e.message.includes(`'${k}'`) || /'series'|series '/.test(e.message)) R.malformed_rejected_named++;
    else { R.malformed_rejected_unnamed++; DETAIL.push(`rejected_unnamed: ${k} -> ${e.message}`); }
  }
}
// Unknown (typo) keys: counted, not a finding by themselves.
R.typo_keys_accepted_silently = 0;
for (const k of ["space_entitiy", "hour", "show_stat", "serie"]) {
  const { Card } = mk();
  try { buildCard(Card, planStates(plan), { [k]: 6 }); R.typo_keys_accepted_silently++; } catch (e) { /* refused */ }
}

// ---- 2. an existing but wrong entity per plan kind --------------------------
const WRONG = "sensor.heat_pump_optimizer_cost_current_electricity_price";
const withWrong = () => ({ ...planStates(plan),
  [WRONG]: { state: "0.81", attributes: { unit_of_measurement: "SEK/kWh", friendly_name: "Cost Electricity Price (now)" } } });
const dataKeys = (card) => new Set((card._series || []).filter((s) => s.hasData).map((s) => s.key));
const { Card: C0 } = mk();
const base = buildCard(C0, withWrong(), {});
const baseKeys = dataKeys(base);
R.default_series_with_data = baseKeys.size;
R.wrong_entity_silent = 0;
for (const kind of ["space", "dhw", "solar"]) {
  const { Card } = mk();
  const card = buildCard(Card, withWrong(), { [`${kind}_entity`]: WRONG });
  const keys = dataKeys(card);
  const lost = [...baseKeys].filter((k) => !keys.has(k));
  const h = htmlOf(card);
  const named = h.includes(`${kind}_entity`) || h.includes(WRONG);
  R[`wrong_${kind}_series_lost`] = lost.length;
  if (lost.length && !named) {
    R.wrong_entity_silent++;
    DETAIL.push(`wrong_entity_silent: ${kind}_entity=${WRONG} lost [${lost.join(",")}], no text names ${kind}_entity`);
  }
}

// ---- 3. the visual editor ----------------------------------------------------
const TERM = /\b(DHW|COP|PV|irradiance|power|temperature|price|hours?|currency|kWh|kW)\b/i;
const LANGS = ["en", "sv", "de", "fi", "nb", "da"];
function editorFor(lang, config) {
  const { c, Card } = mk();
  // getConfigElement returns document.createElement(EDITOR_TAG); the rig's DOM
  // stub does not upgrade custom elements, so construct the registered class.
  const Editor = c.ctx.customElements.get(EDITOR_TAG);
  const ed = new Editor();
  ed.hass = { language: lang, states: planStates(plan) };
  ed.setConfig(config || Card.getStubConfig());
  return { c, Card, ed };
}
function walk(schema, out = []) {
  for (const f of schema) { out.push(f); if (f.schema) walk(f.schema, out); }
  return out;
}
{
  const { ed } = editorFor("en");
  const fields = walk(ed._form.schema);
  R.editor_fields = fields.length;
  R.editor_fields_term = 0; R.editor_fields_term_no_helper = 0;
  const helper = ed._form.computeHelper;
  for (const f of fields) {
    const label = ed._form.computeLabel(f);
    if (!TERM.test(label)) continue;
    R.editor_fields_term++;
    const h = typeof helper === "function" ? helper(f) : undefined;
    if (!h || h === label) {
      R.editor_fields_term_no_helper++;
      DETAIL.push(`term_no_helper: ${f.name} "${label}"`);
    }
  }
}
R.editor_label_raw_keys = 0; R.editor_label_english_fallback = 0;
const enLabels = {};
for (const lang of LANGS) {
  const { ed } = editorFor(lang);
  for (const f of walk(ed._form.schema)) {
    const label = ed._form.computeLabel(f);
    if (/^editor\./.test(label) || /^series\./.test(label)) { R.editor_label_raw_keys++; DETAIL.push(`raw_label: ${lang} ${label}`); }
    if (lang === "en") enLabels[f.name] = label;
    else if (enLabels[f.name] === label && !/^[A-Z]{2,}$/.test(label)) {
      R.editor_label_english_fallback++; DETAIL.push(`english_fallback: ${lang} ${f.name} "${label}"`);
    }
  }
}
// round trip: change each field once, feed the emitted config back to the card
R.editor_roundtrip_rejects = 0; R.editor_roundtrip_cases = 0;
{
  const changes = [
    { title: "X" }, { title: "" }, { space_entity: "" }, { dhw_entity: "sensor.heat_pump_optimizer_plan_dhw_heating" },
    { solar_entity: "" }, { hours: 168 }, { hours: 1 }, { what_if: false }, { show_stats: false },
    { show_boost: false }, { currency: "EUR" }, { currency: "" }, { series: { price: false, heat_space: true } },
  ];
  for (const ch of changes) {
    const { Card, ed } = editorFor("en");
    let emitted = null;
    ed.dispatchEvent = (ev) => { emitted = ev.detail.config; };
    const data = ed._form.data;
    ed._onValueChanged({ stopPropagation() {}, detail: { value: { ...data, ...ch, series: { ...data.series, ...(ch.series || {}) } } } });
    R.editor_roundtrip_cases++;
    try { new Card().setConfig(emitted); } catch (e) { R.editor_roundtrip_rejects++; DETAIL.push(`roundtrip_reject: ${JSON.stringify(ch)} -> ${e.message}`); }
  }
}

// ---- 4. setConfig error strings per language ---------------------------------
const ERR_PROBES = [["space_entity", 5], ["dhw_entity", 5], ["solar_entity", 5], ["what_if", 1],
  ["show_stats", 1], ["show_boost", 1], ["show_scenario_savings", 1], ["hours", 0], ["title", 5],
  ["series", 5], ["series", { nope: true }], ["series", { price: 1 }]];
R.cfg_error_probes = 0; R.cfg_error_untranslated = 0; R.cfg_error_unquoted = 0;
const enMsg = {};
for (const lang of LANGS) {
  for (const [k, v] of ERR_PROBES) {
    const { Card } = mk();
    const card = new Card();
    card.hass = { language: lang, states: {} };
    let msg = null;
    try { card.setConfig({ type: "custom:heatpump-optimizer-card", [k]: v }); } catch (e) { msg = e.message; }
    R.cfg_error_probes++;
    const id = `${k}:${JSON.stringify(v)}`;
    if (msg === null) { R.cfg_error_untranslated++; DETAIL.push(`no_error: ${lang} ${id}`); continue; }
    if (!msg.includes(`'${k}'`) && !/'series'|series '|serie[n]* '|Serie '|sarjan '/.test(msg)) { R.cfg_error_unquoted++; DETAIL.push(`unquoted: ${lang} ${id} ${msg}`); }
    if (lang === "en") enMsg[id] = msg;
    else if (enMsg[id] === msg) { R.cfg_error_untranslated++; DETAIL.push(`untranslated: ${lang} ${id}`); }
  }
}

// ---- 5. stub config -----------------------------------------------------------
{
  const { Card } = mk();
  const stub = Card.getStubConfig();
  try { new Card().setConfig(stub); R.stub_ok = 1; } catch (e) { R.stub_ok = 0; }
  const card = buildCard(Card, {}, stub);
  R.stub_preview_names_key = htmlOf(card).includes("space_entity") ? 1 : 0;
}

for (const d of DETAIL) console.log("DETAIL", d);
for (const [k, v] of Object.entries(R)) console.log(`RESULT ${k}=${v} count`);
console.log(`RESULT console_errors=${consoleErrors.length} count`);
const u = process.cpuUsage(t0cpu);
console.log("RESULT thread_factor=1.000");
console.log(`RESULT cpu_ms=${Math.round((u.user + u.system) / 1000)} ms`);
const os = await import("os");
console.log(`RESULT load1=${os.loadavg()[0].toFixed(2)}`);
let sw = "n/a";
try { sw = fs.readFileSync("/proc/vmstat", "utf8").match(/^pswpin (\d+)/m)[1]; } catch (e) { /* none */ }
console.log(`RESULT swapins=${sw}`);
console.info = origInfo;
