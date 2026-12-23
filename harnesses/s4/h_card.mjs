// Card-side checks. Run from the tree root: node <this file>
import { ctx, run, call, L, setLang, Card, NOW, rig } from "./common.mjs";
const out = (k, ...v) => console.log(k, "|", ...v.map((x) => typeof x === "string" ? x : JSON.stringify(x)));
const strip = (h) => String(h).replace(/<[^>]*>/g, " ").replace(/&#39;|&apos;/g, "'").replace(/&amp;/g, "&").replace(/\s+/g, " ").trim();
const guard = (k, f) => { try { const r = f(); if (r && r.then) return r.catch((e) => out(k, "HARNESS-ERR", e.message)); } catch (e) { out(k, "HARNESS-ERR", e.message); } };
run("planBinaryTwin = (plan) => plan.twin || null");
const plan = (o = {}) => ({
  twin: o.twin, hass: {}, currency: () => "SEK",
  statEntity: (s) => (o.stats || {})[s] || null,
  statNumber: () => null,
  attr: (k, d) => (k in (o.attrs || {}) ? o.attrs[k] : d),
  attrRaw: (k, d) => (k in (o.attrs || {}) ? o.attrs[k] : d),
  resolveEntity: (k) => k, stateOf: (id) => (o.states || {})[id] || null,
});
const sw = (slots) => ({ setup_topology: { slots: slots.map((key) => ({ key, entity: "x." + key })) } });

guard("charging", () => {
  const parts = [{ kind: "diverter" }, { kind: "heat_pump" }];
  const vals = { heat_pump_power_entity: 2 };
  const read = { num: (k) => vals[k] ?? null, temp: (k) => vals[k] ?? null, on: (k) => (k === "heat_pump_duty_entity" ? null : null), present: () => true, unit: () => "kW" };
  const r = call("processRunState", { parts }, read, { dhwActive: true });
  out("charging", "2 kW measured, plan says dhw, no supply probe (duty entity not read):", r, "title:", call("processStatus", { kind: "heat_pump" }, { run: r }, read).key);
  out("charging", "duty entity state 'space' -> processOn =", call("processOn", { state: "space" }));
});
guard("pill_ok", () => out("pill_ok", strip(call("healthPillHtml", plan({ twin: { state: "off", attributes: { problems: [] } } })))));
guard("savings_wait", () => {
  for (const c of ["below_meter_floor", "fuel_unpriced"]) out("savings_wait", c, call("healthWaitingWhy", plan({ stats: { _plan_monthly_savings: { attributes: { waiting_for: c } } } }), "savings"));
});
guard("learn_accuracy", () => out("learn_accuracy", "accuracy sensor unavailable ->", strip(call("healthLearningHtml", plan({ stats: { _prediction_accuracy: { state: "unavailable", attributes: {} } } })))));
const model = (attrs, slots) => strip(call("healthModelHtml", plan({ stats: { _learning_model_status: { state: "ok", attributes: attrs } }, attrs: sw(slots) })));
guard("model_rows", () => {
  for (const ratio of [1.2, 0.9, 1.0]) out("model_lower", "ratio", String(ratio), model({ lower_floor: { learned: true, ratio, samples: 50 } }, []).match(/(lower floor[^%]*?(estimated|%[^.]*)\.)/i)?.[0] || model({ lower_floor: { learned: true, ratio, samples: 50 } }, []));
  out("unobservable", "thermal power meter, no power meter, house learned ->", model({ heat_loss_w_per_k: 150, heat_loss: { learned: true, scale: 1.1, samples: 90 } }, ["heat_pump_thermal_power_entity"]));
});
guard("check_control", () => {
  const h = call("healthChecklistHtml", plan({ attrs: sw(["space_setpoint_entity"]) }), true);
  out("check_control", "space_setpoint assigned, no switch ->", h.match(/data-check="control" data-done="\w+"/)[0]);
});
guard("learner", () => {
  out("learner_frozen", "block freeze ->", call("learnerPhase", { phase: "frozen", waiting_for: "boost_space", frozen_until: new Date(NOW + 7200000).toISOString() }).text);
  out("learner_frozen_other", "ventilation ->", call("learnerPhase", { phase: "frozen", waiting_for: "ventilation" }).text);
  out("learner_eta", call("learnerPhase", { phase: "counting", progress: 0.3, eta_days: 4 }).text, "| at gate:", call("learnerPhase", { phase: "settling", progress: 0 }).text);
});
guard("cop", () => {
  const S = (c) => call("copState", c);
  for (const [n, c] of Object.entries({
    not_measurable: { cop_observability: "not_measurable" },
    sensor_estimate_off: { cop_observability: "sensor_estimate", cop_refusal: "cop_learning_off" },
    no_electric: { cop_observability: "no_electric_meter" },
    map_learns: { basis: "map", scale: 1, watched_buckets: 1, cop_observability: "heat_metered" },
    map_fixed: { basis: "map", scale: 1, cop_refusal: "cop_learning_off", cop_observability: "heat_metered" },
    duty_floor: { cop_refusal: "duty_floor", cop_observability: "heat_metered" },
    off_ask: { cop_refusal: "draw_off_ask", cop_observability: "heat_metered" },
    rollover: { cop_refusal: "counter_rollover", cop_observability: "heat_metered" },
  })) out("cop:" + n, S(c).reason);
});
guard("advisor_empty", () => {
  const host = { plan: plan(), hass: { user: { is_admin: true } } };
  const h = strip(call("advisorPageHtml", host));
  out("advisor.empty", "sensor_advisor attribute missing ->", String(h.includes(L("advisor.empty"))), "inbox_empty also:", String(h.includes(L("advisor.inbox_empty"))));
});
guard("inbox", () => {
  const host = { plan: plan({ stats: { _sensor_gap_advisor: { state: "unavailable" } } }), hass: {} };
  const h = strip(call("advisorInboxHtml", host));
  out("inbox_empty", "no advisor entities ->", String(h.includes(L("advisor.inbox_empty"))));
  const h2 = strip(call("advisorInboxHtml", { plan: plan({ attrs: sw(["wood_tank_top_entity"]) }), hass: {} }));
  out("optin", "wood already configured -> wood row under heading:", String(h2.includes(L("advisor.optin_wood"))), L("advisor.optin_heading"));
});
guard("dhw_row", () => {
  const st = { state: "60", attributes: { current_setpoint: 50, recommended_setpoint: 60, covers_heaviest_window: false, candidates: [] } };
  const rows = call("advisorRows", { plan: plan({ stats: { [run("ADVISOR_SUFFIXES.dhw")]: st } }) });
  out("dhw_detail", "covers_heaviest_window=false ->", rows.map((r) => r.detail));
});
guard("refit", () => {
  const rows = call("restartRows", plan({ stats: { [run("ADVISOR_SUFFIXES.restart")]: { state: "1", attributes: { drift_alarm: true, refit: { scale: null, required_days: 3, settled_days: 8.3 } } } } }));
  out("refit", rows.map((r) => r.detail || r.status));
});
guard("feedback", () => out("feedback", strip(call("feedbackRowHtml", [{ class: "power", key: "heat_pump_power_entity" }, { class: "energy", key: "heat_pump_energy_entity" }]))));
guard("assistant", () => out("assistant", call("assistantOutcomeText", { accepted: [], refused: [1], unchanged: [1, 2] })));
guard("savings_notes", () => out("savings_notes", L("savings.wood_note"), "||", L("savings.hybrid_note")));
guard("replay", () => {
  const mk = (cost) => ({ attributes: { plan_replay: { step_minutes: 60, start: "2026-01-14T00:00:00", room: Array(24).fill(21), cost: Array.from({ length: 24 }, (_, i) => i + 1), measured: { t: [1, 2], room: [21, 21], cost } } } });
  out("replay", "2 samples of 24:", strip(call("replayHtml", mk([1, 2]), "SEK")).match(/It cost[^.]*\.[^.]*promised\./)?.[0]);
  out("replay", "cost null:", String(strip(call("replayHtml", mk(null), "SEK")).includes(L("replay.no_meter"))));
});
guard("dhw_band", () => {
  const def = run('SERIES_DEFS.find((d) => d.key === "dhw_temp")');
  for (const f of [false, true]) out("band_note", call("lineNote", { ...def, dhwBandFloored: f }, { field: "dhw_temp_lo" }));
});
guard("space_blocked", () => out("space_blocked_text", L("plan.space_blocked")));
guard("shared", () => out("shared", strip(call("sharedTooltipHtml", [{ field: "space_power", t: NOW, value: 2 }, { field: "dhw_power", t: NOW, value: 1 }]))));
guard("why", () => out("why_other", call("L", run("IDLE_SUB_LINE.idle_other_channel"))));
guard("temps", () => {
  const card = rig.buildCard(Card, {
    [rig.DEFAULT_SPACE]: { state: "ok", attributes: { plan_kind: "space", forecast: [] } },
  }, { what_if: true });
  const all = rig.collect(card.shadowRoot).join("\n");
  const h = strip(all);
  out("whatif_hint", "no dhw setpoint/plan -> hint shown:", String(h.includes("hot water tank is allowed")), "dhw slider shown:", String(all.includes("wi-dhw-min")),
    "cap_no_setpoint shown:", h.match(/Capped at[^.]*\./)?.[0] || "no");
});
guard("clamped", () => {
  const P = run("WhatIfPanel.prototype");
  out("clamped", "dhwMin() seeds min(saved, ceiling):", String(P.currentDhwMin.call({ host: { plan: plan({ attrs: { dhw_min_temperature: 50, dhw_min_temperature_max: 45 } }) }, dhwMinCeiling: P.dhwMinCeiling })));
  out("clamped_src", run("WhatIfPanel.prototype.constructor.toString()").match(/clamped\s*=[^;]*;/g) || "none");
});
guard("summary", () => {
  const P = run("WhatIfPanel.prototype");
  const s = (r) => strip(P.summary.call({}, r));
  out("same", "delta 0, shifted +48 ->", s({ monthly_steady_cost_delta: 0, monthly_steady_cost_delta_shifted: 48 }));
  out("cheaper", "delta -24, shifted +24 ->", s({ monthly_steady_cost_delta: -24, monthly_steady_cost_delta_shifted: 24 }));
  out("dearer", "delta +3.04, shifted -18.24 ->", s({ monthly_steady_cost_delta: 3.04, monthly_steady_cost_delta_shifted: -18.24 }));
  out("min_dhw", "min_dhw_temperature null ->", s({ min_dhw_temperature: null, min_room_temperature: 20 }));
  out("rate", "rate_limited only ->", s({ rate_limited: true }));
});
guard("noplan", () => {
  const h = run("ManualPlan.prototype.deltaHtml").call({ costDelta: () => ({ planned: 0, edited: 0, delta: 0 }), host: { plan: plan() } });
  out("no_plan", "published plan with 0 planned & edited ->", strip(h));
});
guard("setup_click", () => {
  const SP = run("SetupPage.prototype");
  const r = SP.openPicker.call({ host: { hass: { user: { is_admin: false } } } }, "outdoor_temp_entity");
  out("click", "non-admin openPicker returns", String(r), "hint:", L("setup.assign_hint").slice(0, 45), "| title:", L("setup.click_to_assign_title", { label: "Outdoor" }));
});
guard("fold", () => {
  const unsetOpen = new Set(["a"]);
  const rows = ["a", "b"].map((k) => ({ slot: { key: k } }));
  const foldOpen = rows.some((r) => unsetOpen.has(r.slot.key));
  const src = run("SetupPage.prototype.attach.toString()");
  const opening = !["a", "b"].every((k) => unsetOpen.has(k));
  out("fold_hide", "one of 2 keys open: label", foldOpen ? L("setup.fold_hide", { n: 2 }) : "show", "| click opens(true)/closes(false):", String(opening), "toggle uses every():", String(src.includes("keys.every")));
});
guard("score_title", () => out("score_title", L("headline.score_title")));
guard("drivers", () => {
  out("typical", "dear_hours -0, cheap 0 ->", call("scoreDrivers", "operation", [{ code: "cheap_hours", points: 0 }, { code: "dear_hours", points: -0 }]));
});
guard("narr", () => {
  const h = strip(call("narrativeParts", plan(), { items: [{ kwh: 2, sek: 2 }] }, ["line"]).summary || JSON.stringify(call("narrativeParts", plan(), { items: [{ kwh: 2, sek: 2 }] }, ["line"])));
  out("narr", h);
});
guard("pill", () => {
  const states = { space: { state: "no plan", attributes: {} }, dhw: { state: "no plan", attributes: {} } };
  const p = call("statusPill", plan({ states }), NOW);
  out("fallback", "both 'no plan', marker expired ->", p && p.text, "|", p && p.title);
  const pe = plan({ states: { space: { state: "ok", attributes: {} } }, twin: { state: "on", attributes: {} } });
  const q = call("statusPill", pe, NOW);
  out("extheat_pill", q && q.key, q && q.title);
});
guard("lane", () => {
  const M = run("SlotModel");
  const runs = [{ start: 0, end: 100 }];
  out("lane", "slot covers middle: indexAt(mid)=", String(M.indexAt(runs, 50)), "-> menu offers remove only; aria:", L("slots.lane_aria", { lane: "Heating" }));
});
guard("actions", () => {
  const h = run("HistorySource.prototype.actionRuns").call({ actionLog: [{ t: 0, mode: "heating" }, { t: 3600000, mode: null }], fetchedThrough: 7200000 });
  out("actions", "band from recorded action mode:", h);
});
await guard("history", async () => {
  const H = run("HistorySource");
  const src = run("HistorySource.prototype.fetchChunk.toString()");
  out("history", "catch -> unavailable:", String(/catch[\s\S]*this\.unavailable = true/.test(src)), "note:", L("plan.history_unavailable"));
  const host = { hass: { callApi: () => Promise.reject(new Error("500")) }, render() {}, plan: plan(), config: {} };
  const h = new H(host);
  h.entityIds = () => ({ indoor: "sensor.indoor" });
  await h.fetchChunk(41000, false);
  out("history", "recorder answers HTTP 500 -> unavailable=", String(h.unavailable), "note:", strip(h.noteHtml()));
});
