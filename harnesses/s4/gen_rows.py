"""Writes rows.tsv and votes.json beside this file from the verdict table below; every quoted
sentence is asserted present (that key's value in that language's STRINGS table) in the card of the
tree it is run from. Run from the baseline tree root: python3 <this file> <main tree root>"""
import json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).parent
CARD = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
JS = """const fs=require("fs"),vm=require("vm");const s=fs.readFileSync(process.argv[1],"utf8");const c={};vm.createContext(c);
vm.runInContext(s.slice(s.indexOf("const STRINGS = {"),s.indexOf("\\nlet ACTIVE_LANG"))+"\\nglobalThis.S=STRINGS;",c);console.log(JSON.stringify(c.S));"""
def table(root):
    return json.loads(subprocess.run(["node", "-e", JS, str(pathlib.Path(root) / CARD)], capture_output=True, text=True, check=True).stdout)
here, main = table("."), table(sys.argv[1])
src = pathlib.Path(CARD).read_text()
rep = pathlib.Path("dev/audit/rounds/round12/D6/s4/REPORT.md").read_text()
listed = [("en", k) for k in re.findall(r"^\| `([\w.]+)` \|", rep, re.M)] + re.findall(r"^\| (sv|de|fi|nb|da) \| `([\w.]+)` \|", rep, re.M)

# key -> (verdict, evidence)
EN = """
process.charging_hot_water|H|processRunState: 2 kW, plan dhwActive, no supply probe -> title charging_hot_water; duty entity state 'space' parses to null
process.pump_dhw_circulation|H|base: _add_dhw with no VVC pump -> parts include pump_dhw; main: absent (fixed)
health.pill_ok|H|stove/valve/wood entity unavailable -> input_problems [] (indoor control: 1); pill reads All inputs fresh
health.savings_wait_below_meter_floor|H|meterless settlements book planned kWh as actual (60 kWh) -> below_meter_floor; text says metered
health.savings_wait_fuel_unpriced|H|wood enabled after first settlement: reason fuel_unpriced, no unpriced meta; control (from start) None
health.learn_accuracy_why|H|healthLearningHtml with accuracy sensor unavailable -> Waiting for the first scored interval
health.model_faster|H|scale .8 ratio 1.2: executed effective/configured 0.96; row says 20 % faster
health.model_slower|H|scale 1.2 ratio 0.9: effective 1.08 (faster); row says 10 % slower
health.model_as_set|H|scale .8 ratio 1.0: effective 0.80; row says as estimated
health.check_control|H|space_setpoint_entity assigned, no switch -> data-done=false
health.learner_frozen|H|space Block only (no boost): space_learning_frozen True, reason boost_space; text Paused after a boost
health.learner_frozen_other|H|learner_progress frozen on ventilation -> text says inputs unusable
health.learner_eta|H|eta 4 d is to the count gate; at the gate phase settling progress 0.0
health.model_unobservable|H|thermal meter, no power meter: replay_freeze(unmetered)->None (learns); card still says not observable
health.cop_reason_not_measurable|H|power+heat energy meter -> cop_observability no_electric_meter
health.cop_reason_sensor_estimate|H|cop_learning_off: fold calls 0, card still says It still trains
health.cop_map_learns|H|map without defrost: derate 0.8 prices 3.0 -> 2.4, a second learned factor
health.cop_map_fixed|H|cop_learning_enabled False: 40 _settle_defrost calls move defrost factor 1.0 -> 0.737
health.cop_reason_no_electric_meter|H|shown for power+heat energy (has power) and energy-only (has energy)
health.cop_reason_duty_floor|H|judge_floor(asked 0, drawn 2.0) -> duty_floor
health.cop_reason_draw_off_ask|H|judge_floor(experiment, asked=drawn=2) -> draw_off_ask
health.cop_reason_counter_rollover|H|_close step +1000 kWh -> counter_rollover; a negative (wrapped) step -> counter_reset
advisor.empty|H|sensor_advisor attribute missing -> card says every sensor configured; candidates are 6 slots only
advisor.inbox_empty|H|advisor entities absent -> plan already as cheap as your settings allow
advisor.optin_heading|H|wood tank configured -> wood row still listed under once turned on
advisor.dhw_detail|H|covers_heaviest_window False -> card still says covers your heaviest draw
advisor.refit_wait_detail|H|_clipped_refit_scale(days 8.3, pairs 10) None; card: needs 3 settled days; 8.3 so far
advisor.feedback_title|H|weak: energy is offered, but energy only gives measured power None (title is advice, not assertion)
advisor.feedback_detail|H|Any one is enough lists energy; energy only: measured_power False, coordinator power None
setup.assistant_none_usable|H|accepted 0 refused 1 unchanged 2 -> all 1 were refused
savings.wood_note|H|wood added after first settlement, all priced: not_counted -> note blames price or sensors
savings.hybrid_note|H|hybrid added after first settlement: not_counted, nothing missing
replay.summary_cost|H|samples at h1 and h12 only: It cost 2.00 against 13.00 promised (unrecorded hours counted on one side)
replay.no_meter|H|measured_since with no recorded sample -> cost None -> No power meter
series.heat_note|H|partload derate 0.3 at max power: divisor 2.8, not 4.0 (only when derate > 0; default 0)
series.dhw_band_note|N|sigma is a step per lead bucket; narrowing further out needs non-monotone data (shown only with made-up sigmas); fair generalisation
series.dhw_band_note_floored|N|same as series.dhw_band_note
plan.space_blocked|H|solve with space_blocked: planned space 0.0 kWh (unblocked 36.26); trace is the no-heat prediction
plan.history_unavailable|H|callApi rejects (HTTP 500) -> unavailable True, note says recorder off or past never recorded
plan.shared_step_tooltip|H|leg_rule with stop (0.5,0) -> space first
plan.shared_band_title|H|leg_rule with stop (0.5,0) -> space first
reasons.preheat_weather|H|windy first 8 steps then calm, flat temperature: steps 0-2 labelled preheat_weather
why.sub_other|H|tank 55 over floor 45, space 0.3 kW under 5 kW cap -> idle_other_channel
slots.pinned_result|H|forced-on pin with ceiling 0 -> bounds (0,0); full solve blocked+pinned 0.0 kWh, released list empty
whatif.temperatures_hint|H|topology dhw False: hint names hot water tank and Both, slider absent
whatif.cap_no_setpoint|H|weak: space sensor unavailable, dhw setpoint 45: Capped at 45, far enough below setpoint
whatif.clamped_warning|H|saved 42, dragged 48, ceiling drops to 45: Your saved minimum of 48
whatif.same_cost|H|delta 0 shifted +48 -> About the same cost
whatif.cheaper_per_month|H|delta -24 shifted +24 -> 24 less per month
whatif.dearer_per_month|H|delta +3.04 shifted -18.24 (schedule_figure) -> 3-18 more per month
whatif.basis_schedule|H|range's second end is priced at the plan's own realised price (-18.24 vs 3.04), not the average
whatif.min_dhw_temp|H|min_dhw_temperature null -> Lowest tank temperature: 0.0 C
whatif.rate_limited|H|limited_answer with empty answer -> only rate_limited; card says previous estimate
stats.no_plan_to_compare|N|planned=edited=0 means nothing scheduled to compare; fair reading
setup.assign_hint|H|non-admin openPicker returns False; hint shown regardless
setup.wood_caption|H|no valve: 8 kW wood leaves buffer 30.0 unchanged, slab 21.67 -> 24.47 (with valve buffer charges)
setup.dhw_coil_none_why|H|weak: combi with valve: wood charges the buffer that makes hot water (23.3 -> 39.3); box says wood heat only
setup.click_to_assign_title|H|non-admin openPicker returns False
setup.fold_hide|H|one of two keys open (label Hide): click opens both instead of hiding
headline.score_title|H|compose_scores(house 5, 100, 100) overall 100
score.part_machine|H|COP sensor + power, no heat meter: cop_measured True
score.reason_cop_unmeasurable|H|heat energy meter + power -> cop_measured False; COP sensor route not named
score.driver_cheap_hours|H|falling day buys at 13-18 vs day mean 12.5: all 6 kWh booked cheap
score.driver_dear_hours|H|rising day buys 6 cheapest hours: kwh_lo 0, all booked dear_hours
score.driver_typical_operation|H|bought 22.5 vs mean 12.5: grade 0, drivers 0 -> flat mean price
fold.narrative_total|H|group_by_reason takes import prices only; PV solve predicted_cost 4.6 vs import sum 45.97
tiles.cost_title|H|plan view total_cost = sum(kW*import price); PV solve 45.97 vs planned cost 4.6
status.external_heat_title|H|flue on, no valve/tank sensors, no DHW: suppressing True, free heat 0, solve kWh 39.764 either way
status.fallback|H|comfort mode: no solve, plan none, switch.turn_on written; pill says pump's own curve
status.fallback_title|H|same executed state as status.fallback
slots.lane_aria|H|slot covering the middle: indexAt >= 0 so Enter offers remove, not add
editor.price_help|H|_fee_series 0.5 added to plan prices: not the spot price with a grid fee
editor.actioned_help|H|band is the recorded action mode (commanded), no measured draw
"""
TR = {}
for l in ("sv", "de", "fi", "nb", "da"):
    for k in ("series.heat_source", "series.heat_source_note", "editor.heat_source_help"):
        TR[l, k] = ("H", "says external source; options page names it second/extra heat source, and External Heat Source is another entity (the stove)")
for k in """cop_reason_heat_metered cop_reason_estimated_inputs cop_reason_no_heat_reading cop_reason_sensor_estimate
 cop_reason_unaligned_meters cop_reason_counter_reset cop_reason_counter_rollover cop_reason_counter_resolution""".split():
    TR["fi", "health." + k] = ("H", "lampomittari is Finnish for thermometer; options page meter field is lampoenergiamittari (some fi.json help texts repeat the slip)")
TR["fi", "score.part_machine"] = TR["fi", "health.cop_reason_heat_metered"]
for l in ("sv", "de", "fi"):
    TR[l, "boost.cooling_continues"] = ("H", "names a flow/supply-water switch; the entity is the heat pump on/off switch (options page)")
for l in ("sv", "fi", "nb"):
    TR[l, "reasons.room_floor"] = ("N", "literal calque of English floor; same wording as that language's own plan_narrative state; loose, not false")
for k in ("errors.diag_wrong_entity", "errors.diag_wrong_entity_fallback"):
    TR["fi", k] = ("H", "says set to the value {key}; key is the option name space_entity etc.")
TR["da", "advisor.restore_detail"] = ("H", "driften reads as operation, not model drift")
TR["de", "plan.shared_band_title"] = ("H", "Deine (your) for their combined power")
V = {("en", a): (b, c) for a, b, c in (ln.split("|", 2) for ln in EN.strip().splitlines())}
V.update(TR)
assert len(listed) == 107 and set(listed) == set(V), set(listed) ^ set(V)

rows, not_hold, hold_main = [], [], 0
for l, k in listed:
    quote = here[l][k]
    assert f'"{k}":' in src and quote
    v, ev = V[l, k]
    same = main[l].get(k) == quote
    at_main = v == "H" and same and k != "process.pump_dhw_circulation"
    hold_main += at_main
    where = f"card {l}:{k}"
    rows.append("\t".join(["D6-s4-01", where, "HOLDS" if v == "H" else "NOT", ev, "yes" if at_main else "no", quote]))
    if v == "N":
        not_hold.append({"where": where, "quote": quote, "why": ev})
(HERE / "rows.tsv").write_text("finding\twhere\tverdict\tevidence\tat_main\tsentence\n" + "\n".join(rows) + "\n")

CARDM = "www/heatpump-optimizer-card.js"
B = [  # keys, owning module, severity, what the code does
 ("whatif.cheaper_per_month whatif.dearer_per_month whatif.same_cost", CARDM + " WhatIfPanel.summary", "high", "mixed-sign cost range shown as one direction or as no change"),
 ("whatif.min_dhw_temp", CARDM + " WhatIfPanel.summary", "high", "null tank minimum printed as 0.0 C"),
 ("health.model_faster health.model_slower health.model_as_set", CARDM + " healthModelHtml", "high", "lower-floor percentage ignores the house scale"),
 ("tiles.cost_title fold.narrative_total", "coordinator.py plan view, narrative.py group_by_reason", "high", "PV surplus priced at import price (PV installs)"),
 ("replay.summary_cost", "accuracy.py measured_since, " + CARDM + " replayHtml", "medium", "partial measured cost against full-day promise"),
 ("health.pill_ok", "coordinator.py _update_external_heat_detection", "medium", "unavailable inputs never published as a problem"),
 ("health.savings_wait_fuel_unpriced savings.wood_note savings.hybrid_note", "ledger.py fuel-basis stamp", "medium", "source added mid-month withholds the month's saving"),
 ("advisor.dhw_detail", CARDM + " advisorRows (flag from coordinator.py)", "medium", "non-covering setpoint recommended without saying so"),
 ("score.driver_cheap_hours score.driver_dear_hours", "driving_grade.py tally", "medium", "split on running mean, not day mean"),
 ("status.fallback status.fallback_title", CARDM + " statusPill", "medium", "says pump on own curve while comfort/boost writes it"),
 ("slots.pinned_result", "optimizer.py _apply_pins_to_bounds", "medium", "forced-on pins dropped and not reported"),
 ("health.model_unobservable", CARDM + " healthModelHtml", "medium", "learned value hidden on thermal-meter installs"),
 ("process.charging_hot_water", CARDM + " processRunState", "medium", "duty entity's space/hot-water answer ignored"),
 ("plan.history_unavailable", CARDM + " HistorySource.fetchChunk", "medium", "one failed call disables history for the session"),
 ("process.pump_dhw_circulation", "process_plant.py (fixed at main)", "low", "draws a pump that is not there"),
 ("health.check_control", CARDM + " healthChecklistHtml", "low", "set-point control not counted"),
 ("advisor.optin_heading", CARDM + " advisorInboxHtml", "low", "offers configured features as off"),
 ("advisor.empty", CARDM + " advisorPageHtml", "low", "missing ranking read as nothing to add"),
 ("setup.fold_hide", CARDM + " SetupPage.attach", "low", "Hide opens instead"),
 ("whatif.rate_limited", CARDM + " WhatIfPanel.summary", "low", "announces an estimate that is not there"),
 ("whatif.clamped_warning whatif.cap_no_setpoint", CARDM + " WhatIfPanel.html", "low", "unsaved draft called saved; missing setpoint still described"),
 ("score.driver_typical_operation", CARDM + " scoreDrivers", "low", "clipped zero grade described as paying the mean"),
]
behaviour = [{"keys": k.split(), "owner_module": o, "severity": s, "what": w} for k, o, s, w in B]
n_beh = sum(len(b["keys"]) for b in behaviour)
votes = [{
 "id": "D6-s4-01", "seat": "s4", "vote": "weaken", "severity": "medium",
 "severity_note": "medium for the grouped text finding; 9 behaviour rows are high on their own (wrong published value)",
 "finder_number": 107,
 "my_number": 107 - len(not_hold),
 "metric_definition": "(language, key) card sentences from the finder's list that my own executed card/backend state (translations: the options page of that language) contradicts for a normal reader",
 "method": "h_health.py, h_plan.py (production python), h_card.mjs, h_card2.mjs (card in node), h_tr.py (options pages), gen_rows.py (presence assertion, table); run on base and main",
 "rerun": {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/run_probes.py [--perturb]",
           "result": "base: contradicted=107 (73 en, 34 tr), control_misleads=0, unmatched=0, load1=4.88, thread_factor=1.43; main: 106 (72, 34), unmatched=1",
           "perturbation_result": "105 (72 en, 33 tr), load1=3.89, thread_factor=1.03: moved down as stated"},
 "attacks": [
  {"attack": "contention", "outcome": "a count; immune (load1 3.9-5.7)"},
  {"attack": "null control", "outcome": "finder control_misleads=0; my controls (indoor unavailable, wood from month start, unblocked solve) behave as expected, not one per row"},
  {"attack": "reach in real Home Assistant", "outcome": "production functions and card methods; no FakeHass executor semantics relied on; weak/rare states: cap_no_setpoint, dhw_coil_none_why, feedback_title, clamped_warning, below_meter_floor; nothing checked in live HA or a browser"},
  {"attack": "pedantry and loose translation", "outcome": "6 rows rejected"},
  {"attack": "severity", "outcome": "most rows are narrow-state wording; a few publish wrong numbers"}],
 "sentences_total": 107, "sentences_hold": 107 - len(not_hold), "sentences_not_hold": not_hold, "sentences_not_checked": [],
 "still_at_main": "partly",
 "still_at_main_detail": f"all 107 texts unchanged at main; my harness outputs differ only for pump_dhw; {hold_main} of {107-len(not_hold)} held rows still hold",
 "kind": "both", "behaviour_rows": behaviour, "behaviour_row_count": n_beh,
 "owner_module": "custom_components/heatpump_optimizer/" + CARDM + " (string tables); behaviour owners per behaviour_rows"}]
(HERE / "votes.json").write_text(json.dumps(votes, indent=1, ensure_ascii=False) + "\n")
print("hold", 107 - len(not_hold), "main", hold_main, "behaviour keys", n_beh, "high", sum(len(b["keys"]) for b in behaviour if b["severity"] == "high"))
