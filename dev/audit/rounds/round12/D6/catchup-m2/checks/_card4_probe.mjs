import fs from "fs";
import vm from "vm";
import { makeCardContext, loadCard, buildCard, planStates, collect, frozenDateClass, qaTopologies,
  withActuals, DEFAULT_SPACE as S, DEFAULT_DHW as D, SOLAR_ID, HOUR, CARD_PATH } from "../../../../../../../tests/card_rig.mjs";
const src = fs.readFileSync(CARD_PATH, "utf8");
const NOW = Date.parse("2026-01-15T12:00:00Z");
function mk(opts) {
  const c = makeCardContext(opts);
  const Card = loadCard(c.ctx, src);
  c.ctx.Date = frozenDateClass(Date, NOW);
  c.Card = Card;
  c.ev = (e) => vm.runInContext(e, c.ctx);
  return c;
}
const c = mk();
const O = {};
import { execFileSync } from "node:child_process";
import { historyApi, historyFixture, flushHistory, HISTORY_IDS } from "../../../../../../../tests/card_rig.mjs";
const iso = (ms) => new Date(ms).toISOString();
const fc = (over = () => ({})) => Array.from({ length: 96 }, (_, i) => ({
  t: iso(NOW + i * 900000), price: 0.5 + (i % 10) / 10, outdoor: 1, room: 21, space_power: i < 8 ? 2 : 0,
  dhw_power: 0, dhw_temp: 50, price_known: true, reason: i < 8 ? "cheap_price" : "idle", ...over(i) }));
const solar = { [SOLAR_ID]: { state: "1", attributes: { plan_kind: "solar", forecast: fc().map((p) => ({ t: p.t, ghi: 100 })) } } };
const base = (spAttr = {}, dhwAttr = {}, state = "3 slots planned", f = fc()) => ({
  ...solar,
  [S]: { state, attributes: { plan_kind: "space", forecast: f, active_now: false, ...spAttr } },
  [D]: { state, attributes: { plan_kind: "dhw", forecast: f, active_now: false, ...dhwAttr } },
});
const card = (states, cfg, hx) => buildCard(c.Card, states, cfg, hx);
const html = (el) => collect(el.shadowRoot).join("\n");
const g = (n) => c.ev(n);


const noa = (h) => h.replace(/<style[\s\S]*?<\/style>/g, "");
const text = (h) => noa(h).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const ent = (suffix, state, attributes = {}) => ({ [`sensor.heat_pump_optimizer${suffix}`]: { state: String(state), attributes, last_changed: iso(NOW) } });
// ---- tank band overlay
{
  const f = fc((i) => ({ dhw_temp: 46, dhw_temp_lo: 40, dhw_temp_hi: 52 }));
  const at = (h) => Math.round((h - 12) * 4);
  const out = c.ctx.overlayDhwDisplay(f, { probe: 48.5, now: NOW, windowMin: 45, windowsSpec: "18:00-20:00" });
  const t = (hh) => out.find((p) => new Date(p.t).getHours() === hh && new Date(p.t).getMinutes() === 0);
  O.overlay = [out[0].dhw_temp, out[0].dhw_temp_lo, t(19).dhw_temp_lo, t(15).dhw_temp_lo, f[at(19)].dhw_temp_lo];
  const el = card(base({}, {}, "x", f));
  const h = el.legend.html(el._series, "");
  O.band_title = [/Hot water, expected error/.test(h), /model&#39;s expected error|model's expected error/.test(h)];
  const el0 = card(base({}, {}, "x", fc(() => ({ dhw_temp: 46, dhw_temp_lo: 46, dhw_temp_hi: 46 }))));
  O.zero_band = /expected error/.test(el0.legend.html(el0._series, ""));
}
// ---- lower floor modelled
O.modelled = [card(base({ setup_topology: { slots: [{ key: "lower_floor_temp_entity", entity: null }] } })).plan.lowerFloorModelled(), card(base({ setup_topology: { slots: [{ key: "lower_floor_temp_entity", entity: "sensor.l" }] } })).plan.lowerFloorModelled()];
// ---- wrong entity warning
{
  const el = card({ ...base(), "sensor.other": { state: "1", attributes: {} } }, { space_entity: "sensor.other" });
  O.wrong = text(el.plan.entityMismatchAlertsHtml(["space"]));
}
// ---- headline, narrative, why-now, score
{
  const items = [{ reason: "cheap_price", kwh: 3, sek: 2, hours: 1 }, { reason: "scheduled", kwh: 1, sek: 1, hours: 1 }, { reason: "idle", kwh: 0, sek: 0, hours: 5 }];
  const st = { ...base({ why_now: { drivers: [{ code: "forecast", direction: "run", weight: 20 }, { code: "price_rank", direction: "idle", weight: -60 }, { code: "away", direction: "neutral", weight: 0 }] } }),
    ...ent("_plan_predicted_savings", 12, { unit_of_measurement: "SEK" }), ...ent("_plan_savings_percentage", 8, {}), ...ent("_plan_optimization_score", 70, { machine: null, reasons: { machine: "cop_watch_learning" }, envelope: 55, operation: 40, machine_evidence: { required: 20, bands: [{ outdoor_c: 0, samples: 4, hot_water: false }], refused_frozen: 2 } }),
    ...ent("_plan_narrative", "a", { items, lines: ["a", "b", "c"], narrative: ["a", "b", "c"] }) };
  const el = card(st);
  el._folds.narrative = true; el._folds.whynow = true; el._scoreOpen = true;
  const h = c.ctx.headlineHtml(el.plan, el.config, { folds: el._folds, scoreOpen: true });
  const np = c.ctx.narrativeParts(el.plan, st["sensor.heat_pump_optimizer_plan_narrative"], ["a", "b", "c"]);
  O.narr = [np.summary, text(np.rows)];
  const wn = c.ctx.whyNowParts(el.plan);
  O.why = [wn.summary, text(wn.body)];
  O.score_parts = c.ctx.scoreParts(el.plan).map((p) => [p.label, p.value, p.reason, p.drivers]);
  O.head = text(h).slice(0, 60);
  O.why_none = c.ctx.whyNowParts(card(base()).plan).summary;
}
// ---- planned heating tile
{
  const el = card(base({ total_energy_kwh: 3, total_cost: 4 }, { total_energy_kwh: 1, total_cost: 1 }));
  const h = noa(html(el));
  O.tiles = [/4(\.0)?\s*kWh/.test(text(h)), /5(\.00)?\s*SEK/.test(text(h))];
}
// ---- duplicate load
{
  const c4 = mk(); const errs = [];
  c4.ctx.console = { ...console, error: (...a) => errs.push(a.join(" ")), info() {}, log() {} };
  vm.runInContext(src.replace('const CARD_VERSION = "', 'const CARD_VERSION = "0.0.0-').replace(/^/, "{") + "\n}", c4.ctx);
  O.dup = [errs.length, /v0\.0\.0-[\d.]+ was loaded but v[\d.]+ is already registered/.test(errs[0] || "")];
  O.no_deps = !/^\s*import\s|require\(|cdn\.|chart\.js|apexcharts/im.test(src);
}
// ---- history pan
{
  const run = async (api) => {
    const st = withActuals(base());
    const el = card(st, {}, api ? { callApi: api.callApi } : {});
    return el;
  };
  const none = await run(null);
  O.hist_none = none.histSource.leftBound();
  const api = historyApi(historyFixture(NOW));
  const el = await run(api);
  O.hist_left = (NOW - el.histSource.leftBound()) / 3600000;
  el.histSource.ensure(NOW - 3600000, NOW); await flushHistory();
  const q = api.calls[0] || "";
  const m = /history\/period\/([^?]+)\?.*end_time=([^&]+)/.exec(q);
  O.hist_chunk = [api.calls.length, m ? (Date.parse(decodeURIComponent(m[2])) - Date.parse(decodeURIComponent(m[1]))) / 3600000 : q];
  const empty = historyApi({});
  const el2 = await run(empty);
  el2.histSource.ensure(NOW - 3600000, NOW); await flushHistory();
  O.hist_empty = [el2.histSource.unavailable, text(el2.histSource.noteHtml()).startsWith("No recorded history for these sensors"), el2.histSource.leftBound()];
  const el3 = await run(historyApi({}));
  el3.histSource.absorb({ action: [{ state: "hot_water", last_updated: iso(NOW - 3600000), attributes: { power_kw: 2 } }, { state: "comfort", last_updated: iso(NOW - 1800000), attributes: { power_kw: 3 } }] });
  O.hist_split = [el3.histSource.log.dhw_power.map((r) => r.v), el3.histSource.log.space_power.map((r) => r.v)];
}

// ---- what the backend emits, through the card's words
{
  const py = JSON.parse(execFileSync("python3", ["-c",
    "import sys,json;sys.path[:0]=['custom_components','tests','tests/hastub']\n"
    + "from datetime import datetime,timezone\n"
    + "from heatpump_optimizer import learner_progress as lp, payload as P, accuracy as A\n"
    + "I=lp.LearnerInputs\n"
    + "g=lambda n:n>=100\n"
    + "r={}\n"
    + "for k,b in (('colder','colder'),('darker','darker'),('sunnier','sunnier'),('other',None)):\n"
    + "  r['wait_'+k]=lp.learner_progress(I(True,25,g,None,b or 'zz',None))\n"
    + "r['count']=lp.learner_progress(I(True,25,g,None,None,25.0))\n"
    + "r['settle']=lp.learner_progress(I(True,200,g,lambda n:0.4,None,None))\n"
    + "r['settle_any']=lp.learner_progress(I(True,200,g,None,None,None))\n"
    + "u=datetime(2026,1,16,1,0,tzinfo=timezone.utc)\n"
    + "r['boost']=lp.learner_progress(I(True,25,g,None,None,None),('boost_space',u))\n"
    + "r['boost_any']=lp.learner_progress(I(True,25,g,None,None,None),('boost_space',None))\n"
    + "r['held']=lp.learner_progress(I(True,25,g,None,None,None),('ventilation',None))\n"
    + "reasons={k:getattr(P,k) for k in dir(P) if k.startswith('REASON_')}\n"
    + "cop={k:getattr(A,k) for k in dir(A) if k.startswith('COP_REFUSED_')}\n"
    + "print(json.dumps({'progress':r,'reasons':reasons,'cop':cop}))"], { cwd: process.cwd(), encoding: "utf8" }));
  O.learner = Object.fromEntries(Object.entries(py.progress).map(([k, v]) => [k, c.ctx.learnerPhase(v)?.text ?? null]));
  O.reason_words = Object.fromEntries(Object.entries(py.reasons).map(([k, v]) => [v, text(c.ctx.reasonHtml([{ field: "space_power", value: 2, t: NOW, reason: v }]))]));
  O.cop_words = Object.fromEntries(Object.values(py.cop).map((v) => [v, c.ctx.copState({ cop_refusal: v, scale: 1 }).reason]));
}
console.log("@@" + JSON.stringify(O));
process.exit(0);
