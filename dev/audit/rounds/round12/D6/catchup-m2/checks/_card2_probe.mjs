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
import { layoutCatalogTopo } from "../../../../../../../tests/card_rig.mjs";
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


const ent = (suffix, state, attributes = {}, domain = "sensor") => ({ [`${domain}.heat_pump_optimizer${suffix}`]: { state: String(state), attributes, last_changed: iso(NOW) } });
const noa = (h) => h.replace(/<style[\s\S]*?<\/style>/g, "");
const text = (h) => noa(h).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const user = (admin) => ({ user: { is_admin: admin } });
const acts = (h) => [...h.matchAll(/data-act="(\w+)"/g)].map((m) => m[1]);
// ---- advisor
const gap = ent("_sensor_gap_advisor", 120, { top_slot: "lower_floor_temp_entity", gaps: [{ key: "lower_floor_temp_entity", label: "Lower floor" }] });
const dhwA = ent("_dhw_setpoint_advisor", 51, { current_setpoint: 55, recommended_setpoint: 50, candidates: [48, 50, 52, 54, 56].map((s) => ({ setpoint: s, cost_per_day: (s - 40) / 10 })) });
const valve = (mode) => ent("_valve_target_recommendation", 24, { configured_target: 22, mixing_valve_mode: mode, reason: "r" });
const tiles = (down, up) => ent("_plan_optimization_score", 80, { price_tiles: { target_minus_1: { monthly_cost_delta: down, horizon_days: 30, overrides: { target_temp: 20 } }, target_plus_1: { monthly_cost_delta: up, horizon_days: 30 } } });
const adv = (st, hx) => { const el = card({ ...base({ currency: "SEK" }), ...st }, {}, hx); return { el, h: c.ctx.advisorPageHtml(el) }; };
const all = adv({ ...gap, ...dhwA, ...valve("manual"), ...tiles(-100, 90) });
O.adv_order = [...noa(all.h).matchAll(/class="fact-text">([^<]+)<span/g)].map((m) => m[1]).slice(0, 4);
O.adv_dhw_value = c.ev("0") + (noa(all.h).match(/Hot-water setpoint[\s\S]*?class="fact-value">([^<]+)</) || [])[1];
O.adv_acts = acts(all.h);
O.adv_acts_user = acts(adv({ ...gap, ...dhwA, ...valve("manual"), ...tiles(-100, 90) }, user(false)).h);
O.adv_valve_smart = acts(adv(valve("smart_read")).h).includes("apply_valve");
O.adv_tiles_off = /Price of a degree/.test(adv({}).h);
O.adv_tiles_on = /Price of a degree/.test(adv(tiles(-100, 90)).h);
O.adv_unsettled = text(adv(tiles(10, 90)).h).includes("Not shown yet") && !/≈/.test(adv(tiles(10, 90)).h);
O.adv_nosave = adv(tiles(0, 90)).el.plan && !/try_degree/.test(adv(tiles(0, 90)).h);
O.adv_empty = text(adv({}).h).includes("Nothing to do: the plan is already as cheap as your settings allow.");
O.adv_unavail = text(adv(ent("_sensor_gap_advisor", "unavailable")).h).includes("This advice is unavailable right now");
O.adv_waiting = text(adv(ent("_dhw_setpoint_advisor", "unknown", { waiting_for: "draw data" })).h).includes("Still learning: draw data");
O.adv_every = text(adv({}).h).includes("Every optional temperature sensor on this system is already configured.");
const fb = ent("_sensor_gap_advisor", 0, { feedback_gaps: [{ class: "power", key: "heat_pump_power_entity" }, { class: "flow", key: "flow_meter_entity" }] });
const f1 = adv(fb).h;
O.fb_row = [acts(f1).slice(0, 2), /power \(heat_pump_power_entity\), water mass flow \(flow_meter_entity\)/.test(text(f1))];
c.ctx.dismissFeedback();
O.fb_dismissed = /data-advice="feedback"/.test(adv(fb).h);
const rank = { sensor_advisor: { basis: "config", candidates: [{ key: "a", label: "A", priced: true, spread_c: 0.5 }, { key: "b", label: "B", priced: false, reason: "weather_backed" }] } };
const rk = adv({}, undefined); const el_r = card(base(rank)); const rh = c.ctx.advisorPageHtml(el_r);
O.rank = [text(rh).includes("±0.50 °C estimated"), text(rh).includes("Not priced by this estimate"), rh.indexOf('data-key="a"') < rh.indexOf('data-key="b"'), text(rh).includes("configured defaults")];
el_r.hass = { ...el_r.hass };
O.rank_click = (() => { c.ctx.openSetupSlot(el_r, "a", { detail: 1 }); return [el_r.dialog.page, el_r.setup.pickerKey]; })();
// ---- health
const bin = (problems, ages) => ent("_input_problem", problems.length ? "on" : "off", { problems, input_ages_minutes: ages }, "binary_sensor");
const hs = (st, hx, f) => { const el = card({ ...base({}, {}, "x", f), ...st }, {}, hx); return { el, h: c.ctx.healthPageHtml(el) }; };
const prob = [{ input: "indoor_temp_entity", entity_id: "sensor.x", problem: "stale", age_minutes: 130, max_age_minutes: 60 }];
const h1 = hs(bin(prob, { indoor_temp_entity: 130, outdoor_temp_entity: 3 }));
O.h_inputs = text(h1.h).includes("2 h 10 min ago · limit 1 h");
O.h_fresh = text(h1.h).includes("3 min ago");
O.h_pill = text(c.ctx.healthPillHtml(h1.el.plan));
O.h_pill_none = c.ctx.healthPillHtml(card(base()).plan);
const lastAt = (min) => ({ "sensor.heat_pump_optimizer_last_optimization": { state: iso(NOW - min * 60000), attributes: {} },
  "sensor.heat_pump_optimizer_next_optimization": { state: iso(NOW + 18 * 60000), last_changed: iso(NOW - 12 * 60000), attributes: {} },
  ...ent("_optimization_status", "ok", { solve_time_ms: 1500, prices_available: 24, weather_forecast_available: 24 }) });
const h2 = hs(lastAt(12));
O.h_plan = [text(h2.h).includes("Solved 12 min ago"), text(h2.h).includes("Next solve in 18 min"), text(h2.h).includes("96 steps"), text(h2.h).includes("1.5 s")];
O.h_stale = text(hs(lastAt(95)).h).includes("Solved 1 h 35 min ago") && /tone-warn">Stale/.test(hs(lastAt(95)).h);
O.h_check = [...h2.h.matchAll(/data-check="(\w+)" data-done="(\w+)"/g)].map((m) => `${m[1]}:${m[2]}`);
const waits = { ...ent("_plan_monthly_savings", "unknown", { waiting_for: "x" }), ...ent("_prediction_accuracy", "unavailable"), ...ent("_learning_observed_cop", "unavailable"), ...ent("_plan_optimization_score", "unknown", { waiting_for: "first_scored_day", reasons: { overall: "first_scored_day" } }) };
O.h_learning = [...hs(waits).h.matchAll(/class="fact-text">([^<]+)<span/g)].map((m) => m[1]).filter((x) => /Savings|COP|accuracy|score/.test(x));
O.h_nolearning = /health-learning/.test(hs({}).h);
const model = (power, extra = {}) => ({ ...ent("_learning_model_status", "ok", { heat_loss_w_per_k: 142, heat_loss: { learned: true, samples: 50, scale: 1.08 }, solar_aperture: { scale: 1.15, samples: 3, needed: 30 }, lower_floor: { learned: true, ratio: 0.9, samples: 40 }, tank_cooling: { rate_c_per_h: 0.9, learned: false }, cop: { scale: 0.97 }, internal_gains_kw: Array.from({ length: 24 }, (_, i) => (i === 18 ? 0.8 : 0.1)), ...extra }),
  ...bin([], power ? { heat_pump_power_entity: 1 } : {}) });
const m1 = text(hs(model(true)).h), m0 = text(hs(model(false)).h);
O.h_model = [m1.includes("142 W/K"), m1.includes("8 % faster than the settings"), m0.includes("Not observable without a power meter."), m1.includes("0.9 °C per hour"), m1.includes("around 18:00"), m1.includes("Window scale 1.15")];
O.h_cop = [text(hs(model(true)).h).includes("Normal (COP scale 0.97)"), text(hs(model(true, { cop: { alarm: true, scale: 0.8 } })).h).includes("Below its own history")];
O.h_nomodel = /health-model/.test(hs({ ...ent("_learning_model_status", "unavailable") }).h);
O.h_admin = [/health-debug/.test(hs({}).h), /health-debug/.test(hs({}, user(false)).h)];
O.h_assign = [acts(hs(lastAt(1)).h).includes("assign"), acts(hs(lastAt(1), user(false)).h).includes("assign")];
O.debug_words = (() => { const el = card(base()); el._debugAt = NOW; el._debug = { final: true, rows: 5 }; const a = text(c.ctx.healthDebugHtml(el)); el._debugArmed = true; const b = text(c.ctx.healthDebugHtml(el)); el._debug = { active: true, rows: 7, started_at: iso(NOW - 2 * 864e5) }; const d = text(c.ctx.healthDebugHtml(el));
  return [a.includes("Finished with 5 records"), b.includes("Starting again discards"), d.includes("7 records so far, about 5 days left")]; })();
// ---- savings
const month = { month: "2025-12", baseline_sek: 100, actual_sek: 80, savings_sek: 20, savings_pct: 20 };
const rec = (extra = {}) => ({ month: "2025-12", total_sek: 90, basis: ["spot", "grid_fee", "capacity"], capacity_peak_kw: 4.2, compressor_starts: 12, lines: { spot: { sek: 60, kwh: 100 }, grid_fee: { sek: 20, kwh: 100 }, capacity: { sek: 10 } }, reasons: { cheap_price: { sek: 40 }, scheduled: { sek: 20 } }, ...extra });
const sav = (rows, attrs = {}) => { const el = card({ ...base({ currency: "EUR" }), ...ent("_plan_monthly_savings", 20, { unit_of_measurement: "SEK", savings_months: rows, ...attrs }) }, { currency: "NOK" }); return el._savingsPageHtml(); };
const s1 = sav([month], { receipts: [rec()] });
O.sv_receipt = [text(s1).includes("2025-12 · closed"), text(s1).includes("Compressor wear 12 starts not priced"), text(s1).includes("peak 4.2 kW"), text(s1).includes("Where the money went"), s1.indexOf("Cheapest hours") < s1.indexOf("Keeping the house at target"), text(s1).includes("Covers spot energy, grid energy fee, capacity charge.")];
O.sv_unit = /Baseline \(SEK\)/.test(text(s1));
O.sv_empty = text(sav([])).includes("No settled savings months yet.");
O.sv_badges = (() => { const t = text(sav([{ ...month, estimated: true }, { ...month, old_basis: true }, { ...month, below_meter_floor: true }, { ...month, saving_wood_cost: "not_counted" }])); return ["estimated", "old basis", "no saving stated", "firewood not counted"].map((w) => t.includes(w)); })();
O.sv_scen = (() => { const h = sav([{ ...month, scenario_savings_sek: 5, scenario_estimated: true, scenario_coverage: 0.7 }, { ...month, scenario_other_basis: true }, { ...month, scenario_coverage: 0.3, scenario_savings_sek: null, scenario_estimated: true }], { scenario_savings: { status: "ok", label: "flat", source: "external_integration" } }); const t = text(h); return [t.includes("Show scenario"), t.includes("partial (70%)"), t.includes("other scenario"), t.includes("—"), t.includes("ha-nuclear-whatif"), h.indexOf("Show scenario") < h.indexOf("<table")]; })();
O.sv_noscen = /Show scenario/.test(sav([month]));
O.sv_banner = ["entity_unavailable", "currency_mismatch"].map((s) => /savings-scenario-banner">[^<]+</.test(sav([month], { scenario_savings: { status: s } })));
const replay = { start: "2026-01-14T00:00:00", step_minutes: 60, room: Array(25).fill(21), cost: Array(25).fill(1), measured: { t: [1, 2], room: [21.5, 21.5] } };
const rp = sav([month], { plan_replay: replay });
O.sv_replay = [text(rp).includes("Yesterday: the plan against reality"), text(rp).includes("0.5 °C from the promise"), text(rp).includes("No power meter, so the cost was not measured."), /stroke-dasharray="6 4"/.test(rp)];
// ---- setup
const boxTopo = { ...qaTopologies().base };
boxTopo.slots = [...boxTopo.slots, { key: "heat_pump_power_entity", label: "Power", place: "heat_pump", entity: "sensor.p", domains: ["sensor"] }];
const setup = (hx, topo = boxTopo) => { const el = card({ ...base({ setup_topology: topo }), "sensor.p": { state: "1", attributes: {} }, "sensor.tank": { state: "47.5", attributes: {} }, "sensor.livingroom": { state: "21", attributes: {} } }, {}, hx); return { el, h: el._setupPageHtml() }; };
const sp = setup();
O.su_pages = [...new Set([...sp.h.matchAll(/Configure: ([^<"]+)/g)].map((m) => m[1].replace(/&amp;/g, "&")))].sort();
O.su_dest = text(sp.h).includes("Configure → Find a setting (or the matching group) → the page named on the button.");
O.su_rows = [/role="button"/.test(sp.h), sp.el.setup.openPicker("indoor_temp_entity", true)];
const su_user = setup(user(false));
O.su_user = [su_user.el.setup.openPicker("indoor_temp_entity", true), /asst-export/.test(su_user.h), /Edit layout/.test(su_user.h), /Click any sensor to assign it/.test(su_user.h)];
O.su_admin_asst = /AI setup assistant/.test(sp.h);
O.picker = (() => { const el = sp.el; el.setup.openPicker("indoor_temp_entity"); const h = el.setup.pickerHtml(boxTopo); const t = text(h); return [t.includes("(not configured)"), />Assign<\/button>/.test(h), />Cancel<\/button>/.test(h)]; })();
O.ai = (() => { const hass = { services: { ai_task: { generate_data: {} } }, states: { "ai_task.a": { attributes: { supported_features: 1 } }, "ai_task.b": { attributes: { supported_features: 0 } } } }; const el = card(base({ setup_topology: boxTopo }), {}, { services: hass.services }); el.hass = { ...el.hass, states: { ...el.hass.states, ...hass.states } }; const h = c.ctx.setupAssistantHtml(el); el._asstBusy = "asst-ask"; const b = c.ctx.setupAssistantHtml(el); return [c.ctx.aiTaskEntities(el.hass), /asst-ask/.test(h), [...b.matchAll(/<button/g)].length === [...b.matchAll(/<button[^>]*disabled/g)].length, /asst-ask/.test(c.ctx.setupAssistantHtml(card(base())))]; })();
O.asst_text = [c.ctx.assistantOutcomeText({ accepted: [1, 2], refused: [1] }), c.ctx.assistantOutcomeText({ refused: [1] }), c.ctx.assistantOutcomeText({ unchanged: ["a"] }), c.ctx.assistantOutcomeText({})];
// ---- manual plan
{
  const long = fc((i) => ({ space_power: i >= 8 && i < 16 ? 2 : 0, dhw_power: 0 }));
  const calls = [];
  const el = card(base({ manual_plan_window_hours: 20 }, {}, "x", long), {}, { callService: async (...a) => { calls.push(a); return { response: { applied: { e: { expires_at: iso(NOW + 20 * HOUR) } } } }; } });
  el.manual.apply(); await Promise.resolve();
  O.apply = [calls[0][1], Object.keys(calls[0][2]).sort(), (calls[0][2].space_slots || []).length];
  el.manual.set("space", []); const before = el.manual.draft().space.length; el.manual.reset(); O.undo = [before, el.manual.draft().space.length];
  const ov = (rel) => card(base({ manual_override: { active: true, expires_at: iso(NOW + HOUR), released_space: rel } })).manual.overrideHtml();
  O.override = [text(ov([])).startsWith("Your slots are pinned until"), text(ov([1])).includes("1 plan step was released"), text(ov([1, 2])).includes("2 plan steps were released")];
  const sec = el.manual.sectionHtml(20);
  O.section = [text(sec).includes("Applying pins them for the next 20 hours."), ["Apply this plan", "Undo my changes", "Back to automatic"].filter((w) => sec.includes(w))];
  O.floor = el.manual.editFloor() === NOW;
  const money = el.manual.costDelta(); O.cost0 = money.delta === 0;
}
// ---- schedule editor
{
  const q = base({ dhw_setpoint: 52, dhw_min_temperature_max: 49, silent_mode_power_fraction: 1, quiet_silent_not_enforced: true });
  const el = card(q);
  el.whatIf.draft().quietWindows = [{ action: "silent", start: "22:00", end: "06:00", days: "daily" }];
  const h = el.whatIf.html();
  O.wi = [h.includes("Simulate these slots"), h.includes("Save as my schedule"), text(h).includes("Capped at 49.0"), text(h).includes("3.0 °C band below the 52.0 °C setpoint"), text(h).includes("not enforced"), h.includes('class="wi-temp"')];
  el.whatIf.draft().dhwMin = 55; const h2 = el.whatIf.html();
  O.wi_clamp = [text(h2).includes("Your saved minimum of 55.0"), el.whatIf.draft().dhwMin];
  O.wi_user = card(q, {}, user(false)).whatIf.html().includes("Save as my schedule");
  O.wi_hidden = card(q, { what_if: false }).whatIf.html();
  const nd = card(base({ setup_topology: { dhw: false, slots: [] } })).whatIf.html();
  O.wi_nodhw = [/wi-windows|wi-dhw-min/.test(nd)];
  const sum = (r) => text(el.whatIf.summary(r));
  O.money = [sum({ monthly_steady_cost_delta: -10, monthly_steady_cost_delta_shifted: -30 }), sum({ monthly_steady_cost_delta: 0.2 }), sum({ monthly_steady_cost_delta: 12 }), sum({ min_room_temperature: 19 }), sum({ monthly_steady_cost_delta: 3, rate_limited: true }).includes("previous estimate")];
}

// ---- setConfig errors, word for word
{
  const msg = (x) => { try { c.ctx.parseConfig(x); return null; } catch (e) { return e.message; } };
  const t = { type: "t" };
  O.cfg_msgs = [null, { ...t, space_entity: 1 }, { ...t, dhw_entity: 1 }, { ...t, solar_entity: 1 }, { ...t, what_if: 1 }, { ...t, hours: 0 }, { ...t, title: 1 }, { ...t, series: 1 }, { ...t, series: { zzz: true } }, { ...t, series: { price: 1 } }, { ...t, show_stats: 1 }, { ...t, show_boost: 1 }, { ...t, show_scenario_savings: 1 }, { ...t, currency: "x" }].map(msg);
}
// ---- diagnose messages
{
  const d = (st) => card({ [S]: st }).plan.diagnose("space");
  O.diag = [d({ state: "unavailable", attributes: {} }), d({ state: "1", attributes: {} }), d({ state: "1", attributes: { forecast: [] } }), d({ state: "1", attributes: { forecast: [{ t: iso(NOW - 999 * HOUR), price: 1 }] } })].map((x) => x.replace(/<\/?code>/g, "").replace(/^Space heating: \S+ /, ""));
}
// ---- boost notes
{
  const on = (at = {}) => ({ state: "on", attributes: { started_at: iso(NOW - HOUR), finishes_at: iso(NOW + HOUR), ...at } });
  const off = { state: "off", attributes: {} };
  const sw = (m) => ({ ...base(), ...Object.fromEntries(Object.entries(m).map(([k, v]) => [`switch.heat_pump_optimizer_${k}`, v])) });
  const row = (m) => text(card(sw(m)).boostStrip.html(NOW));
  const a = row({ dhw_boost: off, boost_space: off, block_space: on({ cooling_not_blocked: true, block_release: "frost" }), block_dhw: on() });
  const b = row({ dhw_boost: off, boost_space: off, block_space: on(), block_dhw: off });
  const m = row({ dhw_boost: off, boost_space: off, block_space: off, block_dhw: off, optimizer_active: { state: "on", attributes: { mode: "boost" } } });
  const e = card(sw({ dhw_boost: on({ finishes_at: iso(NOW - 1000) }) })).boostStrip.html(NOW);
  O.boost_notes = [a.includes("Held off: frost"), a.includes("Cooling continues: no supply switch is configured"), b.includes("Hot water is not blocked"), b.includes("Hot water is blocked; a boost lifts the block") === false && b.includes("Space heating is blocked; a boost lifts the block"), m.includes("Boost mode is on for the whole plan"), text(e).includes("Ending…")];
}
// ---- tooltip lines and reasons
{
  const rows = [{ field: "space_power", value: 2, t: NOW, reason: "legionella" }, { field: "dhw_power", value: 1, t: NOW, reason: "pump_mode" }];
  O.shared = text(c.ctx.sharedTooltipHtml(rows));
  O.pumpmode = [text(c.ctx.reasonHtml([rows[1]])).startsWith("No hot water"), text(c.ctx.reasonHtml([{ field: "space_power", value: 0, t: NOW, reason: "pump_mode" }])).startsWith("No heating")];
  const f = fc((i) => ({ space_power: i < 8 ? 2 : i === 40 ? 2 : 0, price: i === 20 ? 9 : 1, pv_surplus: i > 50 && i < 56 ? 1.5 : 0, dhw_temp: 55 }));
  const t = Date.parse(f[20].t);
  const why = (field, ch) => text(c.ctx.idleWhyHtml([{ field, value: 0, t, reason: "idle" }], { [ch]: f, space: f, dhwMin: 45, priceUnit: "SEK/kWh" }));
  const w = why("space_power", "space");
  const fd = fc((i) => ({ dhw_power: i < 8 || i === 40 ? 2 : 0, dhw_temp: 55 }));
  const wd = text(c.ctx.idleWhyHtml([{ field: "dhw_power", value: 0, t, reason: "idle" }], { dhw: fd, space: f, dhwMin: 45, priceUnit: "SEK/kWh" }));
  O.why_lines = [w.includes("is among the most expensive 2 % of the plan"), w.includes("coasting on heat stored"), w.includes("the next heating run is at"), w.includes("solar surplus of up to 1.5 kW"), wd.includes("the tank was heated"), wd.includes("the next hot-water run"), wd.includes("above the 45 °C hot-water minimum")];
}
// ---- schedule save is two presses, errors
{
  const calls = [];
  const el = card(base(), {}, { callService: async (...a) => { calls.push(a[1]); return {}; } });
  const out = { textContent: "", className: "" }, btn = { textContent: "", disabled: false, classList: { add() {}, remove() {} } };
  Object.defineProperty(el, "shadowRoot", { value: { querySelector: (q) => (q === ".wi-result" ? out : q === ".wi-save" ? btn : null), querySelectorAll: () => [] } });
  el.whatIf.onSlotEdit = () => {};
  const ev = { stopPropagation() {}, preventDefault() {} };
  await el.whatIf.onSaveSchedule(ev); const first = [btn.textContent, out.textContent.includes("Press again to confirm."), calls.length];
  await el.whatIf.onSaveSchedule(ev); O.save = [...first, calls, out.textContent.startsWith("Saved.")];
  el.whatIf.draft().dayStart = 6; el.whatIf.draft().dayEnd = 6; await el.whatIf.onSaveSchedule(ev); O.save_eq = out.textContent.startsWith("The heating day starts and ends at the same hour");
}
// ---- layout editor
{
  const topo = layoutCatalogTopo();
  const el = card(base({ setup_topology: topo }));
  const le = el.layoutEditor;
  const bar0 = le.barHtml(topo);
  le.toggle(); const bar = le.barHtml(topo); const ev = le.evaluate();
  le.removeEdge(c.ctx.edgeKey ? "" : "buffer_tank>lower_zone");
  O.layout = [bar0.includes("Edit layout"), ["Save layout", "Undo", "Tidy up", "Done editing"].filter((w) => bar.includes(w)).length, text(le.barHtml(topo)).match(/No supported layout matches\. Closest: [^.]+\.|Matches [^.]+\./)?.[0] ?? null];
}
O.S = c.ev("STRINGS.en");
console.log("@@" + JSON.stringify(O));
process.exit(0);
