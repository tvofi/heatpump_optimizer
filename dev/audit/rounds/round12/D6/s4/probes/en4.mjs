// en4: does the card show a batch-4 English string in a state where the fact behind it is otherwise?
// Run from the export root: PYTHONPATH=tests/hastub node dev/audit/rounds/round12/D6/s4/probes/en4.mjs
// Expected: 4 keys, 8 lines; every arm=false misleads=1, every arm=control misleads=0.
// With argument "render" it is the card-side helper of en4.py (JSON requests on stdin).
// Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
import fs from "fs";
import vm from "vm";
import path from "path";
const rig = await import(path.resolve("tests/card_rig.mjs"));
const {
  makeCardContext, loadCard, buildCard, frozenDateClass, historyApi, flushHistory, collect,
  CARD_PATH, DEFAULT_SPACE, DEFAULT_DHW, HOUR,
} = rig;

const NOW = Date.parse("2026-01-15T00:00:00Z");
const { ctx } = makeCardContext();
const Card = loadCard(ctx, fs.readFileSync(CARD_PATH, "utf8"));
ctx.Date = frozenDateClass(Date, NOW);
const run = (code) => vm.runInContext(code, ctx);
const call = (name, ...args) => run(name)(...args);
const L = (key, vars) => call("L", key, vars);
const esc = (s) => call("esc", s);
const shownIn = (html, key, vars) => html.includes(L(key, vars)) || html.includes(esc(L(key, vars)));

const forecast = (extra = {}) => Array.from({ length: 96 }, (_, i) => ({
  t: new Date(NOW + i * HOUR / 4).toISOString(), price: 1, price_known: true,
  power: 1, space_power: 1, dhw_power: i % 8 ? 0 : 1, room_temp: 21, dhw_temp: 50, ...extra,
}));
const states = (spaceAttrs = {}) => ({
  [DEFAULT_SPACE]: { state: "ok", attributes: { plan_kind: "space", forecast: forecast(), ...spaceAttrs } },
  [DEFAULT_DHW]: { state: "ok", attributes: { plan_kind: "dhw", forecast: forecast() } },
});

// --- helper for en4.py -------------------------------------------------------
async function render(req) {
  if (req.fn === "bandNote") {
    const def = run('SERIES_DEFS.find((d) => d.key === "dhw_temp")');
    const d = req.floored ? { ...def, dhwBandFloored: true } : def;
    const text = call("lineNote", d, { field: "dhw_temp_lo" });
    return { shown: text === L(req.key) };
  }
  if (req.fn === "spaceBlocked") {
    const card = buildCard(Card, states({ space_blocked: req.blocked }), {});
    return { shown: collect(card.shadowRoot).some((h) => shownIn(h, "plan.space_blocked")) };
  }
  if (req.fn === "shared") {
    const t = NOW;
    const tip = call("sharedTooltipHtml", [
      { field: "space_power", t, value: req.space }, { field: "dhw_power", t, value: req.dhw }]);
    const series = ["space_power", "dhw_power"].map((field) => ({
      field, visible: true, hasData: true,
      lines: [{ field, points: [0, 1].map((i) => ({ t: t + i * HOUR / 4, v: field === "space_power" ? req.space : req.dhw })) }],
    }));
    const band = call("sharedSpanBands", series, (x) => (x - t) / HOUR, 0, 10, 0, 10, () => "p1");
    return {
      tooltip: tip.includes(L("plan.shared_step_tooltip", { kw: call("fmtTick", req.space + req.dhw) })),
      title: shownIn(band, "plan.shared_band_title"),
    };
  }
  if (req.fn === "reason") {
    const html = call("reasonHtml", [{ field: "space_power", reason: req.reason, priceKnown: true }]);
    return { shown: shownIn(html, req.key) };
  }
  if (req.fn === "why") {
    const t = NOW;
    const fc = forecast().map((p) => ({ ...p, dhw_power: 0, dhw_temp: req.tank, price: 1 }));
    const html = call("idleWhyHtml",
      [{ field: "dhw_power", t, value: 0, reason: req.reason }],
      { space: forecast(), dhw: fc, dhwMin: req.min, priceUnit: "SEK/kWh" });
    return { shown: shownIn(html, "why.sub_other") };
  }
  if (req.fn === "pinned") {
    const card = buildCard(Card, states(), { what_if: true }, {
      callService: () => Promise.resolve({ response: { applied: { e: { expires_at: new Date(NOW + 20 * HOUR).toISOString() } } } }),
    });
    const said = [];
    card.manual.slotResult = (m) => said.push(m);
    card.manual.apply();
    await flushHistory();
    const prefix = L("slots.pinned_result", { until: "\u0000" }).split("\u0000")[1];
    return { shown: said.some((m) => m.includes(prefix.trim().slice(-60))) };
  }
  throw new Error(req.fn);
}

// --- card-only keys ------------------------------------------------------------
const line = (key, arm, misleads, facts) =>
  console.log(`PROBE ${key} arm=${arm} misleads=${misleads ? 1 : 0} ${facts}`);

async function historyArm(arm, fail) {
  const id = "sensor.heat_pump_optimizer_indoor_temperature_optimizer";
  const rows = arm === "false" ? [{ t: NOW - 2 * HOUR, state: "21.0" }] : [];
  const api = historyApi({ [id]: rows }, { fail });
  const s = { ...states(), [id]: { state: "21", attributes: { device_class: "temperature" } } };
  const card = buildCard(Card, s, {}, { callApi: api.callApi });
  card.histSource.ensure(NOW - 3 * HOUR, NOW);
  await flushHistory();
  const shown = shownIn(card.histSource.noteHtml(), "plan.history_unavailable");
  line("plan.history_unavailable", arm, shown && rows.length > 0,
    `shown=${shown} recorded_rows=${rows.length} api_throws=${fail} retried_bound=${card.histSource.leftBound()}`);
}

function panel(s) {
  const card = buildCard(Card, s, { what_if: true });
  return { card, html: () => card.whatIf.html() };
}

function hintArm(arm, dhw) {
  const html = panel(states({ setup_topology: { dhw } })).html();
  const shown = shownIn(html, "whatif.temperatures_hint");
  const slider = html.includes("wi-dhw-min");
  line("whatif.temperatures_hint", arm, shown && !slider, `shown=${shown} topology_dhw=${dhw} hot_water_slider=${slider}`);
}

function clampArm(arm, edited) {
  const saved = edited ? 42 : 50;
  const attrs = (setpoint) => ({ dhw_setpoint: setpoint, dhw_min_temperature_max: setpoint - 5, dhw_min_temperature: saved });
  const { card, html } = panel(states(attrs(55)));
  html();
  if (edited) card.whatIf.onInput({ stopPropagation() {}, preventDefault() {}, target: { value: "50", classList: { contains: (c) => c === "wi-dhw-min" } } });
  if (edited && card.whatIf.draft().dhwMin !== 50) card.whatIf.draft().dhwMin = 50;
  card.hass = { states: states(attrs(50)) };
  const out = html();
  const shown = shownIn(out, "whatif.clamped_warning", { a: call("fmtTemp", 50), b: call("fmtTemp", 45) });
  line("whatif.clamped_warning", arm, shown && saved !== 50, `shown=${shown} said_saved=50 stored_minimum=${saved} limit=45`);
}

function capArm(arm, setpoint) {
  // The space plan sensor is unavailable (no attributes); the hot-water one still reports.
  const s = states();
  s[DEFAULT_SPACE] = { state: "unavailable", attributes: {} };
  const card = buildCard(Card, s, { what_if: true });
  const root = collect(card.shadowRoot).join("");
  const html = card.whatIf.html();
  const cap = call("fmtTemp", card.whatIf.dhwMinCeiling());
  const shown = shownIn(html, "whatif.cap_no_setpoint", { t: cap });
  const limit = setpoint - 5;
  line("whatif.cap_no_setpoint", arm, shown && card.whatIf.dhwMinCeiling() > limit,
    `shown=${shown} card_cap=${card.whatIf.dhwMinCeiling()} setpoint=${setpoint} backend_limit=${limit} chart_drawn=${root.includes("chartwrap")}`);
}

if (process.argv[2] === "render") {
  const reqs = JSON.parse(fs.readFileSync(0, "utf8"));
  const out = [];
  for (const r of reqs) out.push(await render(r));
  console.log(JSON.stringify(out));
} else {
  await historyArm("false", true);
  await historyArm("control", false);
  hintArm("false", false);
  hintArm("control", true);
  clampArm("false", true);
  clampArm("control", false);
  capArm("false", 45);
  capArm("control", 55);
}
process.exit(0);
