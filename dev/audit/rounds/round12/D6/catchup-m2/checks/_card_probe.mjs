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

// status pill
const pill = (states) => { const p = c.ctx.statusPill(card(states).plan, NOW); return p ? p.text : null; };
const last = (min) => ({
  "sensor.heat_pump_optimizer_last_optimization": { state: iso(NOW - min * 60000), attributes: { device_class: "timestamp" } },
  "sensor.heat_pump_optimizer_next_optimization": { state: iso(NOW + 60 * 60000), last_changed: iso(NOW - 0), attributes: { device_class: "timestamp" } } });
O.pill_manual = pill(base({ manual_override: { active: true, expires_at: iso(NOW + HOUR) } }, {}, "no plan", []))?.startsWith("Manual plan until");
O.pill_fallback = pill(base({}, {}, "no plan", []));
O.pill_planning = pill(base({ first_solve_pending_since: iso(NOW), first_solve_pending_bound_s: 1800 }, {}, "no plan", []));
O.pill_planning_after = pill(base({ first_solve_pending_since: iso(NOW - 3600000), first_solve_pending_bound_s: 1800 }, {}, "no plan", []));
const nxt = (ageMin, intervalMin) => ({ ...base(),
  "sensor.heat_pump_optimizer_last_optimization": { state: iso(NOW - ageMin * 60000), attributes: {} },
  "sensor.heat_pump_optimizer_next_optimization": { state: iso(NOW + intervalMin * 60000), last_changed: iso(NOW), attributes: {} } });
O.stale = [pill(nxt(89, 10)), pill(nxt(91, 10)), pill(nxt(179, 60)), pill(nxt(181, 60))];
O.pill_ext = pill({ ...base(), "binary_sensor.heat_pump_optimizer_external_heat_source": { state: "on", attributes: {} } });
O.pill_heat = [pill(base({ active_now: true })), pill(base({}, { active_now: true })), pill(base({ active_now: true }, { active_now: true })), pill(base())];
O.pill_noplan_sensor = pill({ ...solar });

// boost row
const sw = (id, state, at = {}) => ({ [id]: { state, attributes: at } });
const boostStates = { ...base(), ...sw("switch.heat_pump_optimizer_dhw_boost", "off"), ...sw("switch.heat_pump_optimizer_boost_space", "on", { started_at: iso(NOW - HOUR), finishes_at: iso(NOW + 6.5 * HOUR) }),
  ...sw("switch.heat_pump_optimizer_block_space", "off"), ...sw("switch.heat_pump_optimizer_block_dhw", "off") };
{
  const calls = [];
  const el = card(boostStates, {}, { callService: async (...a) => { calls.push(a); }, callWS: async () => ({ config_entry_id: "E1" }), entities: { [S]: { device_id: "d", config_entry_id: "E1" } } });
  const h = el.boostStrip.html(NOW);
  const dhwRow = h.split('data-boost-row="dhw"')[1].split('data-boost-row=')[0];
  O.boost_pills = [...dhwRow.matchAll(/data-boost-minutes="(\d+)"/g)].map((m) => +m[1] / 60);
  O.boost_labels = [...h.matchAll(/class="boost-label"[^>]*>([^<]+)</g)].map((m) => m[1]);
  O.boost_extend_disabled = /data-boost-extend="space" disabled/.test(h);
  O.boost_left = (h.match(/data-boost-left="space">([^<]+)/) || [])[1];
  const el2 = card(base(), {});
  O.boost_none = el2.boostStrip.html(NOW) === "";
  O.boost_hidden = !/boost-strip/.test(html(card(boostStates, { show_boost: false })).replace(/<style[\s\S]*?<\/style>/g, "")) ;
  el.plan.hass.callService = async (...a) => { calls.push(a); };
  c.ctx.__el = el;
  await el.boostStrip.press("block", { duration: 120 });
  await el.boostStrip.press("dhw", { duration: 240 });
  O.calls = calls.map((a) => [a[1], a[2]?.channel, a[2]?.block ?? null, a[2]?.duration, a[2]?.entry_id ?? null]);
  el.boostStrip.disconnect();
}

// config parsing
const tryCfg = (x) => { try { const k = c.ctx.parseConfig({ type: "x", ...x }); return k; } catch (e) { return "ERR"; } };
O.hours = [0.5, 1, 168, 169].map((h) => tryCfg({ hours: h }) !== "ERR");
O.cur = [tryCfg({ currency: "eur" }).currency, tryCfg({ currency: "EURO" }) === "ERR"];
O.defaults = (({ hours, what_if, show_stats, show_boost, space_entity, dhw_entity, solar_entity }) => [hours, what_if, show_stats, show_boost, space_entity, dhw_entity, solar_entity])(tryCfg({}));
O.invalid = [{ hours: 0 }, { space_entity: 3 }, { dhw_entity: 3 }, { title: 3 }, { what_if: "y" }, { show_stats: 1 }, { series: { price: "y" } }, { series: { zzz: true } }].map((x) => tryCfg(x) === "ERR");
O.series_keys = g("SERIES_DEFS.map(d=>d.key)");
O.series_hidden = g("SERIES_DEFS.filter(d=>d.hiddenByDefault).map(d=>d.key)");
O.title = ["en", "sv", "de"].map((l) => { c.ctx.setLanguage(l); return c.ctx.L("header.default_title"); });
c.ctx.setLanguage("sv-SE"); const a1 = g("ACTIVE_LANG"); c.ctx.setLanguage("de-CH"); const a2 = g("ACTIVE_LANG");
c.ctx.setLanguage("nb-NO"); const a3 = g("ACTIVE_LANG"); c.ctx.setLanguage("fr"); O.lang = [a1, a2, a3, g("ACTIVE_LANG")];
c.ctx.setLanguage("en");
const keys = g("Object.fromEntries(Object.entries(STRINGS).map(([k,v])=>[k,Object.keys(v)]))");
O.langs = Object.keys(keys);
O.missing = Object.values(keys).reduce((n, k) => n + keys.en.filter((x) => !k.includes(x)).length, 0);
O.title_empty = (() => { const el = card(base(), { title: "" }); return el._title(); })();

// editor
{
  const Ed = c.ctx.customElements.get("heatpump-optimizer-card-editor");
  const emit = (prior, value) => { const ed = new Ed(); let got; ed.dispatchEvent = (e) => { got = e.detail.config; return true; }; ed._config = prior; ed._onValueChanged({ stopPropagation() {}, detail: { value } }); return got; };
  const ed = new Ed(); ed._config = {};
  const data = ed._data();
  O.ed_leanest = emit({}, data);
  const series = { ...data.series, price: false, heat_dhw: true };
  O.ed_series = emit({}, { ...data, series }).series;
  O.ed_title = "title" in emit({ title: "" }, { ...data, title: "", hours: 12 });
  ed.hass = { states: {} };
  const sch = ed._schema();
  O.ed_fields = sch.map((f) => f.name);
  O.ed_hours = (({ min, max, step }) => [min, max, step])(sch.find((f) => f.name === "hours").selector.number);
  O.ed_currency_custom = sch.find((f) => f.name === "currency").selector.select.custom_value;
}

// storage key
{
  const el = card(base(), { title: "T", hours: 48 });
  O.skey = el.legend.storageKey(el.config);
}
// discovery order
{
  const f = fc();
  const mkp = (kind) => ({ state: "1", attributes: kind ? { plan_kind: kind, forecast: f } : { forecast: f } });
  const res = (states, cfg) => card(states, cfg).plan.resolveEntity("space");
  O.disc = [
    res({ "sensor.a": mkp(null), "sensor.b": mkp("space") }, { space_entity: "sensor.a" }),
    res({ "sensor.b": mkp("space"), "sensor.x_plan_space_heating": mkp(null) }),
    res({ "sensor.x_space_heating_plan": mkp(null) }),
    res({ "sensor.x_plan_space_heating": mkp(null) })];
}
// currency order
{
  const cur = (attr, cfg, hassCur, own) => card(base(attr ? { currency: attr } : {}), cfg ? { currency: cfg } : {}, hassCur ? { config: { currency: hassCur } } : {}).plan.currency(own);
  O.currency = [cur("EUR", "NOK", "DKK", "GBP"), cur("EUR", "NOK", "DKK"), cur(null, "NOK", "DKK"), cur(null, null, "DKK"), cur(null, null, null)];
}
// edit ceiling 20h
{
  const long = Array.from({ length: 192 }, (_, i) => ({ t: iso(NOW + i * 900000), price: 1, space_power: 0, dhw_power: 0 }));
  const el = card(base({ manual_plan_window_hours: 20 }, {}, "x", long), { hours: 48 });
  el.manual.host.geomAt = () => null;
  O.ceil = (el.manual.editCeiling() - NOW) / HOUR;
  const el2 = card(base({ manual_plan_window_hours: 7 }, {}, "x", long), { hours: 48 }); el2.manual.host.geomAt = () => null;
  O.ceil2 = (el2.manual.editCeiling() - NOW) / HOUR;
}
// idle why
const why = (space, reason, extra = {}) => {
  const f = fc((i) => ({ space_power: i < 8 ? 2 : space, reason: i < 8 ? "cheap_price" : reason, ...extra }));
  const t = Date.parse(f[20].t);
  const rows = [{ field: "space_power", value: space, t, reason }];
  return c.ctx.idleWhyHtml(rows, { space: f, dhw: [], dhwMin: null, priceUnit: "SEK/kWh" });
};
O.why_small = why(0.04, "idle_coasting").includes("tt-why");
O.why_mid = why(0.07, "idle_coasting").includes("tt-why");
O.why_head = Object.fromEntries(["idle_other_channel", "idle_fuse", "idle_silent_mode", "idle_capacity", "idle_solar", "idle_dearer", "idle_coasting"].map((r) => [r, [...why(0, r).matchAll(/<li>([^<]+)<\/li>/g)].map((m) => m[1]).join()]));
O.why_likely = why(0, "idle").includes("Likely because");
// legend / chips and notes
{
  const el = card(base({ currency: "SEK" }, {}, "x", fc(() => ({ heat_price: 0.3 }))), { series: { heat_space: true } });
  const h = html(el);
  O.heat_title = (h.match(/data-key="heat_space"[^>]*title="([^"]+)"/) || [])[1] || null;
  O.chips = [...new Set([...h.matchAll(/data-key="(\w+)"/g)].map((m) => m[1]))];
}

// zoom / wheel
{
  const el = card(base());
  const v = el.view;
  v.adjustable = () => true;
  const log = [];
  v.zoom = () => log.push("zoom"); v.panBy = () => log.push("pan"); v.span = () => 1000;
  const run = (e) => { log.length = 0; let prevented = false; v.onWheel.call(v, { currentTarget: { getBoundingClientRect: () => ({ left: 0, width: 900 }) }, clientX: 10, deltaX: 0, deltaY: 0, preventDefault: () => { prevented = true; }, stopPropagation() {}, ...e }); return [log[0] || null, prevented]; };
  O.wheel = [run({ deltaY: 50 }), run({ deltaY: 50, ctrlKey: true }), run({ deltaY: 50, shiftKey: true }), run({ deltaX: 50 })];
  delete v.adjustable;
  const h = card(base()).view.controlsHtml();
  O.ctl = [/vc-reset[^>]*disabled/.test(h), [...h.matchAll(/class="vc-(\w+)"/g)].map((m) => m[1]), [...h.matchAll(/aria-label="([^"]+)"/g)].map((m) => m[1])];
}
// legend direct
{
  const el = card(base({ currency: "SEK" }, {}, "x", fc(() => ({ heat_price: 0.3 }))), { series: { heat_space: true } });
  const h = el.legend.html(el._series, "");
  O.heat_title = (h.match(/data-key="heat_space"[\s\S]*?title="([^"]+)"/) || [])[1] || null;
  O.quiet_chip_absent = !/quiet_/.test(h);
  const h2 = card(base({}, {}, "x", fc())).legend;
  const el3 = card(base({}, {}, "x", fc((i) => ({ dhw_temp: undefined }))));
  O.nodata_chip = /class="chip nodata"[^>]*data-key="dhw_temp"|class="chip[^"]*nodata[^"]*" data-key="dhw_temp"/.test(el3.legend.html(el3._series, ""));
}
// headline / folds
{
  const stats = (prefix, sfx) => Object.fromEntries(sfx.map((s) => [`sensor.${prefix}${s}`, { state: "12", attributes: { unit_of_measurement: "SEK", lines: ["x"] } }]));
  const pick = (states, s) => !!card({ ...base(), ...states }).plan.statEntity(s);
  O.hl_derived = pick(stats("heat_pump_optimizer", ["_plan_predicted_savings"]), "_plan_predicted_savings");
  O.hl_legacy = pick(stats("heat_pump_optimizer", ["_predicted_savings", "_savings_percentage", "_optimization_score"]), "_plan_optimization_score");
  O.hl_scan = pick(stats("renamed", ["_plan_narrative"]), "_plan_narrative");
  const el = card(base());
  O.folds = [el._folds.narrative, el._folds.whynow, el._scoreOpen];
}
// show_stats false
{
  const st = base({ total_cost: 3, total_energy_kwh: 2 }, { total_cost: 1, total_energy_kwh: 1 });
  const strip = (cfg) => collect(card(st, cfg).shadowRoot).join("").replace(/<style[\s\S]*?<\/style>/g, "");
  O.tiles_on = /class="tiles/.test(strip({}));
  O.tiles_off = /class="tiles/.test(strip({ show_stats: false }));
}
// diagnose
{
  const el = card({ ...solar });
  O.diag_missing = el.plan.diagnose("space");
  O.msg_missing = /no-plan|empty/.test(collect(el.shadowRoot).join(""));
}

{
  O.consts = g("[VIEW_W, VIEW_H, FONT_BASE, SOLAR_PANEL_SHARE, TIME_LABEL_STEPS, HISTORY_SPAN_MS/HOUR_, HISTORY_CHUNK_MS/HOUR_]".replace(/HOUR_/g, "3600000"));
  O.panels = g("CHART_PANELS.map(p=>p.key)");
  O.panel_of = g("Object.fromEntries(SERIES_DEFS.map(d=>[d.key,[d.panel,d.style,d.axis]]))");
  O.health_words = g("['stale','p_unavailable','p_missing_entity','p_not_numeric','p_implausible','p_unknown_value','p_not_boolean'].map(k=>STRINGS.en['health.'+k])");
  O.pills = [c.ctx.L("health.pill_ok"), c.ctx.L("health.pill_one"), c.ctx.L("health.pill_other", { n: 3 })];
  O.tabs = ["plan", "setup", "savings", "advisor", "health"].map((k) => c.ctx.L(`header.tab_${k}`));
  const el = card(base(), {});
  const d = el.dialog.html({ title: "x", legend: "", body: "", pill: "" });
  O.dlg_tabs = [...d.matchAll(/role="tab"[^>]*>\s*([^<]+?)\s*</g)].map((m) => m[1]);
  O.dlg_showmodal = [/<dialog/.test(d), /role="tablist"/.test(d), /aria-selected="true"/.test(d)];
  const q = el.whatIf.quietGroupHtml({ quietWindows: [{ action: "silent", start: "22:00", end: "06:00", days: "daily" }] });
  const r = q.match(/class="wi-quiet-frac" min="([\d.]+)" max="([\d.]+)"/);
  O.quiet_slider = r ? [+r[1], +r[2]] : null;
  const q0 = el.whatIf.quietGroupHtml({ quietWindows: [{ action: "off", start: "22:00", end: "06:00", days: "daily" }] });
  O.quiet_slider_off = /wi-quiet-frac/.test(q0);
  O.clash = [c.ctx.quietOverlapProblem("", "07:00-09:00", "06:00-08:00") !== "" && c.ctx.quietOverlapProblem("", "07:00-09:00", "06:00-08:00") !== null,
    !!c.ctx.quietOverlapProblem("07:00-09:00", "", "06:00-08:00"), !!c.ctx.quietOverlapProblem("07:00-09:00", "08:00-10:00", "")];
  const wm = card(base({ dhw_windows_spec: "Tu-Fr 06:00-08:00" }), {});
  O.spec_roundtrip = c.ctx.formatWindows(c.ctx.parseWindows("Tu-Fr 06:00-08:00"));
  const rows = [{ field: "space_power", value: 2, t: NOW, reason: "scheduled" }];
  O.reason_sched = c.ctx.reasonHtml(rows).includes("Keeping the house at target");
  O.est = c.ctx.reasonHtml([{ field: "space_power", value: 0, t: NOW, priceKnown: false }]).includes("Price is estimated");
  O.heatunit = el.plan.seriesUnit(g("SERIES_DEFS.find(d=>d.key==='heat_space')"));
  O.cardtag = g("CARD_TAG");
  O.hdr_order = pill(base({ manual_override: { active: true, expires_at: iso(NOW + HOUR) }, active_now: true }));
}

{
  const np = (state, spAttr) => { const el = card(spAttr === undefined ? { ...solar } : base(spAttr, {}, state, []), {}, state === "starting" ? { config: { state: "STARTING" } } : {}); return el.plan.noPlanHtml(); };
  O.startmsg = [np("starting").includes("Home Assistant is starting…"),
    np("no plan", { first_solve_pending_since: iso(NOW), first_solve_pending_bound_s: 1800 }).includes("Calculating the first plan…"),
    np("no plan", { first_solve_pending_since: iso(NOW - 3600000), first_solve_pending_bound_s: 1800 }).includes("No plan data available yet.")];
  c.ctx.setLanguage("sv");
  O.cfg_sv = (() => { try { c.ctx.parseConfig({ hours: 0 }); } catch (e) { return e.message.includes("måste"); } })();
  c.ctx.setLanguage("en");
  const k = "heatpump-optimizer-card:sensor.heat_pump_optimizer_plan_space_heating:sensor.heat_pump_optimizer_plan_dhw_heating";
  const c2 = mk({ store: { [k]: JSON.stringify({ price: true }) } });
  const el = buildCard(c2.Card, base(), {});
  O.legacy_read = el.legend.hidden.price === true;
  el.legend.save();
  O.full_write = Object.keys(c2.store).includes(k + "::24");
  const c3 = mk({ store: { [k + "::24"]: JSON.stringify({ price: false }) } });
  O.store_wins = buildCard(c3.Card, base(), { series: { price: false } }).legend.hidden.price === false
    && buildCard(c3.Card, base(), { series: { price: false } }).legend.load({ ...tryCfg({ series: { price: false } }) }).price === false;
  const e4 = card(base({ setup_topology: { dhw: false, slots: [] } }));
  O.nodhw = [e4.plan.hotWaterAbsent(), Object.keys(e4.whatIf.hotWaterFields({ dhwMin: 45, dhwWindows: [] })).length, e4.manual.laneSpecs().map((x) => x.channel)];
  const e5 = card(base());
  O.lanes = e5.manual.laneSpecs().map((x) => x.channel);
  O.whatif_off = card(base(), { what_if: false }).manual.enabled();
}
// strings
O.S = g("STRINGS.en");
console.log("@@" + JSON.stringify(O));
process.exit(0);
