/*
 * heatpump-optimizer-card
 *
 * A self-contained Lovelace custom card that plots the Heat Pump Cost
 * Optimizer planning series (electricity price, heating power, temperatures)
 * on a single shared time axis with per-series legend toggles.
 *
 * No build step, no npm, no external dependencies. The chart is drawn as
 * hand-written inline SVG inside a shadow root.
 */

const CARD_TAG = "heatpump-optimizer-card";
const EDITOR_TAG = "heatpump-optimizer-card-editor";
const CARD_VERSION = "10.4.14";

// Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
// card — too light for text or for white label text on a filled button.
// Used wherever the accent must be readable, not merely visible as a border
// or chart stroke (D4-05). #0277bd cleared card.mjs but measured 4.38:1 in
// Chromium's bgOf walk; #026aa8 clears the 4.5:1 browser witness.
const ACCENT_READABLE = "#026aa8";

// The savings table's in-cell magnitude bar, as an opacity over currentColor.
// Bounded both ways, and both bounds swept rather than argued: below 0.133 the
// bar stops clearing the 1.3:1 perceptibility floor (the light card binds;
// 0.105 on dark), and above 0.368 the figure drawn over it stops clearing
// 4.5:1 (the dark card binds; 0.538 on light).
const SV_MAG_ALPHA = 0.16;

// The de-duplication key `BAND_TRACE_KEY` files a confidence band's two
// edges under, so the pair counts as the one named trace it is. A Symbol
// so it can never collide with a series field name.
const BAND_TRACE_KEY = Symbol("band");

// ---- i18n ------------------------------------------------------------------
//
// Every user-visible string lives here, keyed, with an English source text and
// a Swedish and a German translation, each key-for-key with `en`.
// `L(key, vars)` looks the key up in the active language, falls back to
// English for anything untranslated, and interpolates `{name}` placeholders.
// The active language follows `hass.language` ("sv-SE" -> "sv", "de-DE" ->
// "de"); anything without a dictionary renders in English.
//
// Deliberately NOT translated: entity ids, config keys, service and attribute
// names, CSS classes, data-* attributes, wire enums (reason codes, place ids,
// channels), and console messages -- those are contracts, not prose.
const STRINGS = {
  en: {
    // header / card chrome
    "header.default_title": "Heat pump plan",
    "header.enlarge": "Enlarge",
    "header.enlarge_chart": "Enlarge chart",
    "header.tab_plan": "Plan",
    "header.tab_setup": "Setup",
    "header.tab_savings": "Savings",
    "header.tab_advisor": "Advisor",
    "header.tab_health": "Health",
    // The Health page (R9-UX-3): input freshness, the plan's age, what is
    // still learning, and the first-plan checklist.
    "health.inputs": "Inputs",
    "health.plan": "Plan",
    "health.learning": "Still learning",
    "health.checklist": "First-plan checklist",
    "health.fresh": "Fresh",
    "health.stale": "Stale",
    "health.p_unavailable": "Unavailable",
    "health.p_missing_entity": "Entity not found",
    "health.p_not_numeric": "Not a number",
    "health.p_implausible": "Out of range",
    "health.p_unknown_value": "Unrecognised state",
    "health.p_not_boolean": "Not a yes/no flag",
    "health.p_unknown_unit": "Unknown unit",
    "health.p_no_flow": "No flow while running",
    "health.p_not_configured": "Not set up",
    "health.ago": "{age} ago",
    "health.limit": "limit {limit}",
    "health.no_age": "no reading",
    "health.pill_ok": "All inputs fresh",
    "health.pill_one": "1 input problem",
    "health.pill_other": "{n} input problems",
    "health.solved": "Solved {age} ago",
    "health.next_solve": "Next solve in {age}",
    "health.next_due": "Next solve due now",
    "health.steps": "{n} steps",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Away indicator",
    "health.input_buffer_room_temp_entity": "Buffer room temperature sensor",
    "health.input_buffer_tank_temp_entity": "Buffer tank temperature sensor",
    "health.input_buffer_tank_temp_entity_system_water": "System water temperature sensor",
    "health.input_compressor_freq_entity": "Compressor frequency entity",
    "health.input_dhw_disinfection_switch_entity": "Pump's disinfection switch",
    "health.input_dhw_inlet_entity": "Cold water inlet sensor",
    "health.input_dhw_setpoint_entity": "Heat pump DHW set-point entity",
    "health.input_dhw_temp_entity": "Hot water tank temperature sensor",
    "health.input_external_heat_entity": "Stove or flue sensor",
    "health.input_hybrid_source_cost_entity": "Cost entity",
    "health.input_hybrid_source_availability_entity": "Season switch",
    "health.input_floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
    "health.input_floor_return_temp_entity_floor": "Floor heating return temperature sensor",
    "health.input_floor_return_temp_entity_radiators": "Radiator loop return temperature sensor",
    "health.input_flow_meter_entity": "Water flow sensor",
    "health.input_house_flow_meter_entity": "House circuit flow sensor",
    "health.input_house_supply_temp_entity": "House circuit supply temperature",
    "health.input_house_return_temp_entity": "House circuit return temperature",
    "health.input_grid_fee_entity": "Live fee sensor",
    "health.input_heat_pump_backup_heater_entity": "Space backup heater",
    "health.input_heat_pump_duty_entity": "Duty under way",
    "health.input_heat_pump_capacity_limited_entity": "Capacity limited (night mode)",
    "health.input_heat_pump_cop_entity": "Heat pump COP sensor",
    "health.input_heat_pump_defrost_entity": "Defrosting",
    "health.input_heat_pump_dhw_booster_entity": "Hot water tank booster",
    "health.input_heat_pump_energy_entity": "Heat pump energy meter",
    "health.input_heat_pump_fault_entity": "Fault alarm",
    "health.input_heat_pump_heat_energy_entity": "Heat pump heat energy meter",
    "health.input_heat_pump_mode_entity": "Heat pump operating mode",
    "health.input_space_hysteresis_entity": "Heating start hysteresis",
    "health.input_dhw_hysteresis_entity": "Hot water start hysteresis",
    "health.input_heat_pump_online_entity": "Pump online",
    "health.input_heat_pump_power_entity": "Heat pump power meter",
    "health.input_heat_pump_return_temp_entity": "Return water temperature",
    "health.input_heat_pump_supply_temp_entity": "Supply (flow) water temperature",
    "health.input_heat_pump_switch_entity": "Heat pump on/off switch",
    "health.input_heat_pump_thermal_power_entity": "Heat pump thermal power meter",
    "health.input_holiday_calendar_entity": "Holiday-profile calendar",
    "health.input_house_power_entity": "Whole-house power meter",
    "health.input_indoor_humidity_entity": "Indoor humidity sensor",
    "health.input_indoor_temp_entity": "Indoor temperature sensor",
    "health.input_lower_floor_temp_entity": "Lower floor temperature sensor",
    "health.input_mixing_valve_target_entity": "Valve target sensor",
    "health.input_mixing_valve_write_entity": "Valve control entity",
    "health.input_heat_curve_displace_entity": "Heat-curve offset entity",
    "health.input_outdoor_temp_entity": "Outdoor temperature sensor",
    "health.input_price_entity": "Price sensor (Nord Pool or similar)",
    "health.input_pv_export_price_entity": "Export compensation entity",
    "health.input_pv_production_entity": "Solar production sensor",
    "health.input_solar_radiation_entity": "Solar radiation sensor",
    "health.input_space_circulation_pump_entity": "Heating circulation pump switch",
    "health.input_space_setpoint_entity": "Space-heating set-point entity",
    "health.input_space_setpoint_high_limit_entity": "Controller's maximum set-point sensor",
    "health.input_space_setpoint_low_limit_entity": "Controller's minimum set-point sensor",
    "health.input_valve_outlet_temp_entity": "Temperature after the wood/heat-pump mixing valve",
    "health.input_vvc_pump_entity": "Hot water circulation pump switch",
    "health.input_weather_entity": "Weather forecast",
    "health.input_wood_tank_bottom_entity": "Wood tank bottom sensor",
    "health.input_wood_tank_top_entity": "Wood tank top sensor",
    "health.learn_savings": "Savings this month",
    "health.learn_savings_why": "Waiting for the first month with a booked saving",
    "health.learn_cop": "Heat pump COP",
    "health.learn_accuracy": "Prediction accuracy",
    "health.learn_accuracy_why": "Waiting for the first scored interval",
    "health.learn_score": "Optimization score",
    "health.model": "What the model has learned",
    "health.model_heat_loss": "House heat loss",
    "health.model_solar": "Solar gain",
    "health.model_lower": "Lower floor",
    "health.model_tank": "Hot-water tank cooling",
    "health.model_cop": "Heat pump efficiency",
    "health.model_gains": "Internal gains by hour",
    "health.model_house": "The house",
    "health.model_lower_floor": "The lower floor",
    "health.model_from": "Learned from {n} samples.",
    "health.model_estimate": "Still the settings' estimate: no samples yet.",
    "health.model_default": "Still the settings' rate: no samples yet.",
    "health.model_learning": "Learning: {n} of about {need} samples.",
    "health.model_faster": "{what} loses heat {pct} % faster than the settings estimated.",
    "health.model_slower": "{what} loses heat {pct} % slower than the settings estimated.",
    "health.model_as_set": "{what} loses heat as the settings estimated.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Window scale {v}",
    "health.model_share": "{v} % of the house-wide estimate",
    "health.model_per_hour": "{v} °C per hour",
    "health.model_cop_normal": "Normal (COP scale {v})",
    "health.model_cop_low": "Below its own history",
    "health.model_cop_fine": "No sign of degradation.",
    "health.model_cop_alarm": "It delivers less heat per kWh than it used to; check filters, defrost and flow.",
    "health.model_gains_peak": "People, cooking and appliances add up to {kw} kW around {hh}:00.",
    "health.support_title": "Something looks wrong?",
    "health.support_detail":
      "Download diagnostics saves a file for a bug report: " +
      "it holds the last diagnosis, input states, the current plan and what the model has learned, " +
      "with tokens, names, people, calendars and locations removed.",
    "health.act_diagnostics": "Download diagnostics",
    "health.check_price": "Price source connected",
    "health.check_weather": "Weather forecast available",
    "health.check_indoor": "Indoor temperature sensor",
    "health.check_control": "Heat pump control connected",
    "health.check_power": "Power meter on the heat pump: makes savings measured instead of modelled",
    "health.check_insight": "Some insight sensors are off by default; Show lists this integration's entities, disabled ones included, where you can turn them on",
    "health.act_assign": "Assign",
    "health.act_show": "Show",
    "health.input_other": "Input",
    "health.learner_waiting": "Waiting: {why}.",
    "health.learner_wait_colder": "it learns when it is cold enough outside",
    "health.learner_wait_darker": "it learns in the dark hours",
    "health.learner_wait_sunnier": "it learns in sunshine",
    "health.learner_frozen": "Paused after a boost until {time}.",
    "health.learner_frozen_any": "Paused while a boost runs.",
    "health.learner_frozen_other": "Paused until its inputs are usable again.",
    "health.learner_waiting_any": "Waiting for conditions it can learn in.",
    "health.learner_counting": "Learning: {pct} % of the samples it needs.",
    "health.learner_eta": "About {d} days until learned.",
    "health.learner_settling": "Settling on its value: {pct} %.",
    "health.learner_settling_any": "Settling on its value.",
    "health.model_unobservable": "Not observable without a power meter.",
    "health.cop_measured": "Measured {age} ago.",
    "health.cop_reason_heat_metered": "Measured by the heat meter.",
    "health.cop_reason_not_measurable": "COP cannot be measured on this install: it has no heat reading, and without one the efficiency shown is the model's own. A heat energy meter or a thermal power meter covering the heating circuit, hot water included, would measure it.",
    "health.cop_reason_estimated_inputs": "COP cannot be measured on this install: its power or heat reading is the pump's own estimate, so heat over power is the vendor model's COP. A real heat meter and power meter, the hot-water circuit included, would measure it.",
    "health.cop_reason_no_heat_reading": "The heat meter gave no usable reading in the interval.",
    "health.cop_reason_sensor": "Measured by the COP sensor.",
    "health.cop_reason_sensor_estimate": "COP cannot be measured on this install: the COP sensor is marked as the pump's own estimate. It still trains the efficiency correction. A COP computed from a real heat meter and power meter would measure it.",
    "health.cop_reason_no_cop_reading": "The COP sensor gave no usable reading in the interval.",
    "health.cop_reason_cop_learning_off": "Learning the COP correction is turned off in the options.",
    "health.model_cop_map": "Your map (COP scale {v})",
    "health.cop_map_learns": "A performance map is in force: what is learned is one correction factor on it, the COP scale.",
    "health.cop_map_fixed": "Learning is turned off: the plan reads the COP from your performance map at the configured COP scale, and nothing is learned.",
    "health.cop_reason_awaiting_draw_evidence": "Waiting to see whether the power draw follows the plan.",
    "health.cop_reason_no_electric_meter": "Needs a power or energy meter on the heat pump.",
    "health.cop_reason_no_measured_power": "Waiting for a power reading from the heat pump.",
    "health.cop_reason_learners_frozen": "Learning is paused.",
    "health.cop_reason_duty_floor": "The heat pump ran too little in the interval to judge.",
    "health.cop_reason_frost_band": "Skipped in the frost band, where defrosting distorts the reading.",
    "health.cop_reason_draw_distorted": "The power draw was distorted by something else in the interval.",
    "health.cop_reason_tracking_gate": "The pump's power draw against the plan moved more than 30 % away from its recent average in the interval.",
    "health.cop_reason_draw_off_ask": "The power draw departed from what the plan asked for.",
    "health.cop_reason_blended_duty": "Space heating and hot water shared the interval, so neither can be judged.",
    "health.cop_reason_modelled_cop": "The model's own efficiency for the interval was unusable (0.1 or lower), so there was nothing to compare against.",
    "health.cop_reason_observed_cop": "The measured efficiency was outside the plausible range.",
    "health.cop_reason_span_open": "Waiting for the meter span to close.",
    "health.cop_reason_unaligned_meters": "The heat and power meters were not read at the same moments.",
    "health.cop_reason_counter_reset": "The heat meter's counter was reset.",
    "health.cop_reason_counter_rollover": "The heat meter's counter rolled over.",
    "health.cop_reason_counter_resolution": "The heat meter's counter is too coarse for the interval.",
    "health.cop_reason_span_too_long": "The meter span ran too long to use.",
    "health.metric_heat_loss": "How fast the house loses heat, in watts per degree of difference between inside and outside. Higher is a leakier house; with no samples it is the settings' estimate.",
    "health.metric_solar": "How much of the sun's heat the windows let in, against the settings. Above 1 lets in more; with no samples it is the settings' value.",
    "health.metric_lower": "The lower floor's heat loss as a share of the house-wide estimate for it: the settings' value with the whole house's learned correction. Above 100 % loses more; with no samples it is 100 %.",
    "health.metric_tank": "How fast the hot-water tank cools when the pump is off, in °C per hour. Lower is better insulated; with no samples it is the rate set in the settings.",
    "health.metric_cop": "Whether the heat pump still delivers as much heat per kWh as it used to. A dash means it is not yet watched.",
    "health.metric_gains": "Heat from people, cooking and appliances by hour of day, in kW, which the plan counts as free heating. Higher bars are more free heat; with no samples the plan counts the flat internal-gains setting.",
    "health.debug_title": "Debug collection",
    "health.debug_off": "Off. When a bug report asks for one, Start records a week of cycles into the diagnostics file.",
    "health.debug_active": "Collecting: {rows} records so far, about {days} days left.",
    "health.debug_final": "Finished with {rows} records. Download diagnostics to keep them.",
    "health.debug_confirm": "Starting again discards the finished collection. Download diagnostics first to keep it, then press Start again.",
    "health.act_debug_start": "Start",
    // The sensor advisor page (#1269): the backend's ranking of which
    // UNCONFIGURED optional temperature sensors would tighten the thermal
    // model most. Every quantified row is an estimate and says so.
    "advisor.heading": "Sensors that would tighten the model",
    "advisor.empty":
      "Every optional temperature sensor on this system is already configured.",
    "advisor.estimated": "estimated",
    "advisor.basis_history": "Estimate from a replay driven by this install's measured power draw.",
    "advisor.basis_config": "Estimate from a replay driven by configured defaults — no measured power draw yet.",
    "advisor.spread_note":
      "How far apart the model's own temperature predictions can sit until "
      + "this sensor pins them down.",
    "advisor.unpriced_heading": "Not priced by this estimate",
    "advisor.reason_weather_backed":
      "Outdoor temperature already arrives from the weather entity; this "
      + "estimate cannot price a local probe's added accuracy.",
    "advisor.reason_state_estimate":
      "Feeds a state estimate, not a learned model parameter.",
    "advisor.reason_no_clamped_parameter":
      "Its learners fit quantities this estimate has no measurement band for.",
    "advisor.act_hint": "Choose a sensor to assign it on the Setup page.",
    // The advisor inbox (R9-UX-2, #1795): ranked by monthly value.
    "advisor.inbox_heading": "Worth doing",
    "advisor.inbox_empty":
      "Nothing to do: the plan is already as cheap as your settings allow.",
    "advisor.optin_heading": "More advice, once turned on",
    "advisor.value_month": "≈ {value} {currency}/month",
    "advisor.no_value": "no estimate",
    "advisor.waiting": "Still learning: {reason}",
    "advisor.unavailable": "This advice is unavailable right now",
    "advisor.gap_title": "Add a {label} sensor",
    "advisor.gap_detail": "The model prices the missing sensor.",
    "advisor.act_assign": "Assign sensor",
    "advisor.dhw_title": "Hot-water setpoint {from} → {to} °C",
    "advisor.dhw_detail": "Cheapest setpoint that still covers your heaviest draw.",
    "advisor.valve_title": "Valve target {to} °C",
    "advisor.valve_detail": "Now {from} °C. {reason}",
    "advisor.act_apply": "Apply",
    "advisor.act_settings": "Open settings",
    "advisor.degree_title": "Keeping the house a degree cooler is cheaper",
    "advisor.degree_detail": "Keeping it a degree warmer costs {up} {currency}/month more (a {days}-day average).",
    "advisor.degree_unsettled":
      "Not shown yet: over the last {days} days a degree cooler and a degree warmer did not price in the order heating does.",
    "advisor.act_degree": "Try in what-if",
    "advisor.optin_degree": "Price of a degree",
    "advisor.applied": "Valve target set to {to} °C.",
    "advisor.applied_setpoint": "Hot-water setpoint set to {to} °C.",
    "advisor.apply_failed": "Could not apply: {error}",
    // The drift alarm's restart points (R9-DIAG-2S, #1936).
    "advisor.refit_title": "Restart the heat-loss model at {to} (now {from})",
    "advisor.refit_detail":
      "Refitted from {days} settled days ({pairs} intervals) since the last boost or restore; about ±{band} % uncertain. Nothing changes until you accept.",
    "advisor.refit_wait_title": "Heat-loss refit pending",
    "advisor.refit_wait_detail":
      "Predictions are drifting. A refit needs {need} settled days of evidence; {days} so far.",
    "advisor.restore_title": "Restore the model from {when}",
    "advisor.restore_detail": "The last known-good learned state, captured before the drift began.",
    "advisor.act_adopt": "Adopt refit",
    "advisor.act_restore": "Restore",
    "advisor.restarted": "Learned model restarted.",
    "advisor.optin_wood": "Wood-stove timing",
    "advisor.optin_fuse": "Fuse size",
    "advisor.optin_frequency": "Compressor frequency",
    "advisor.optin_sensor_off": "then turn on its sensor in the entity settings: it is off by default",
    // The options-flow step each opt-in is turned on in (ADVISOR_OPT_IN_STEP).
    "advisor.step_tuning": "Configure → Savings, grid & solar → Savings vs comfort",
    "advisor.step_building": "Configure → Heating system & building → Heating system and heat storage",
    "advisor.step_grid": "Configure → Savings, grid & solar → Grid tariffs & fuse protection → Grid peak tariff, then Savings, grid & solar → Grid tariffs & fuse protection → Fuse and peak guards",
    "advisor.step_metering": "Configure → Sensors & heat pump → Power and solar sensors",
    // The feedback-sensor recommendation (R9-UX-9, #1956).
    "advisor.feedback_title": "Add a heat pump power, energy, frequency or flow sensor",
    "advisor.feedback_detail":
      "Without one the planner cannot see what the pump really draws, and no reliable estimate exists without it. Any one is enough: {list}.",
    "advisor.feedback_power": "power",
    "advisor.feedback_energy": "energy",
    "advisor.feedback_frequency": "compressor frequency",
    "advisor.feedback_flow": "water mass flow",
    "advisor.act_dismiss": "Dismiss",
    "setup.assistant_title": "AI setup assistant",
    "setup.assistant_disclaimer": "Suggestions may be wrong. You review every change on the settings page before anything is saved. When copying and pasting, only the anonymized setup brief leaves Home Assistant to whichever assistant you paste it into; comfort and hot-water temperatures are never proposed.",
    "setup.assistant_btn_export": "Show what is sent",
    "setup.assistant_answer_ph": "Paste the assistant's hpo-suggest/1 JSON reply here...",
    "setup.assistant_btn_validate": "Validate",
    "setup.assistant_btn_apply": "Apply",
    "setup.assistant_stage_hint": "Apply stages the proposal for 5 minutes and opens the integration settings — press Configure to review and save. Single-use; a proposal not opened within 5 minutes or opened elsewhere must be applied again.",
    "setup.assistant_col_setting": "Setting",
    "setup.assistant_col_current": "Current",
    "setup.assistant_col_proposed": "Proposed",
    "setup.assistant_col_reason": "Reason",
    "setup.assistant_refused_head": "Refused",
    "setup.assistant_unchanged_head": "Already at suggested value",
    "setup.assistant_empty": "No changes to apply.",
    "setup.assistant_applied": "Proposal staged for 5 minutes. Opening settings — press Configure to review and save.",
    "setup.assistant_err": "Could not run assistant action: {err}",
    "savings.col_month": "Month",
    "savings.col_baseline": "Baseline",
    "savings.col_actual": "Actual",
    "savings.col_savings": "Savings",
    "savings.col_pct": "%",
    "savings.estimated": "estimated",
    "savings.old_basis": "old basis",
    "savings.below_meter_floor": "no saving stated",
    "savings.wood_not_counted": "firewood not counted",
    "savings.meter_floor_note": "No saving is stated for a month whose baseline used under half the energy the meter recorded: a baseline that low is a fault, not a saving.",
    "savings.wood_note": "The saving includes heat from wood. Firewood's cost is not counted: its price or the sensors that estimate it are missing.",
    "savings.wood_estimated": "The saving subtracts an estimated firewood cost.",
    "savings.hybrid_not_counted": "second source not counted",
    "savings.hybrid_note": "The saving includes heat from the second heat source. Its cost is not counted: the price or the interval's modelled heat is missing.",
    "savings.hybrid_estimated": "The saving subtracts the second heat source's fuel cost.",
    "savings.empty": "No settled savings months yet.",
    "receipt.closed": "{month} \u00b7 closed",
    "receipt.saved": "Saved {amount} {unit} ({pct}) against a plain thermostat",
    "receipt.col_line": "Line",
    "receipt.col_basis": "Basis",
    "receipt.col_cost": "Cost",
    "receipt.line_spot": "Spot energy",
    "receipt.line_grid_fee": "Grid energy fee",
    "receipt.line_capacity": "Capacity charge",
    "receipt.line_immersion": "Immersion heater",
    "receipt.line_dhw_booster": "Tank booster heater",
    "receipt.line_backup_heater": "Backup heater",
    "receipt.line_wear": "Compressor wear",
    "receipt.total": "Total",
    "receipt.not_priced": "not priced",
    "receipt.peak": "peak {kw} kW",
    "receipt.starts": "{n} starts",
    "receipt.covers": "Covers {lines}. The savings figure compares only the spot price and the per-kWh grid fee.",
    "receipt.by_reason": "Where the money went",
    "replay.title": "Yesterday: the plan against reality",
    "replay.promised": "Promised by the plan at {time}",
    "replay.measured": "Measured",
    "replay.indoor": "Indoor temperature",
    "replay.cost": "Cost",
    "replay.cost_unit": "{unit}, cumulative",
    "replay.summary_temp": "Indoor was {dev} \u00b0C from the promise on average.",
    "replay.summary_cost": "It cost {measured} {unit} against {promised} {unit} promised.",
    "replay.no_meter": "No power meter, so the cost was not measured.",
    "header.close": "Close",

    // legend / series
    "series.price": "Electricity price",
    "series.dhw_slots": "DHW heating",
    "series.space_slots": "Space heating",
    "series.actioned": "Actioned power",
    "series.quiet_silent": "Silent window",
    "series.quiet_off": "Off window",
    "tooltip.actioned": "Actioned",
    "series.outdoor": "Outdoor temperature",
    "series.dhw_temp": "DHW tank temperature",
    "series.house_temp": "House temperature",
    "series.solar": "Solar irradiance",
    "series.heat_space": "Heat price, heating",
    "series.heat_dhw": "Heat price, hot water",
    "series.heat_source": "Heat price, second source",
    "series.heat_note": "Electricity price ÷ planned COP at the start of the step, before part-load losses.",
    "series.heat_source_note": "Second heat source's fuel cost per kWh of heat delivered.",
    "series.heat_unit": "/kWh heat",
    "wood.alert":
      "Burning wood is cheaper than at least one remaining heat-pump hour.",
    "away.toggle": "Away",
    "away.return": "Return",
    "away.status_presence": "Away (presence)",
    "boost.dhw": "Hot water boost",
    "boost.space": "Heating boost",
    "boost.pill": "{hours} h",
    "boost.start_dhw": "Boost hot water for {hours} hours",
    "boost.start_space": "Boost heating for {hours} hours",
    "boost.starting": "Starting…",
    "boost.left": "{left} left · until {time}",
    "boost.ending": "Ending…",
    "boost.running": "Running",
    "boost.extend": "+1 h",
    "boost.stop": "Stop",
    "boost.blocked_dhw": "Hot water is blocked; a boost lifts the block",
    "boost.blocked_space": "Space heating is blocked; a boost lifts the block",
    "boost.mode_on": "Boost mode is on for the whole plan",
    "boost.block": "Block",
    "boost.block_sub": "Heating, cooling and hot water",
    "boost.block_sub_nodhw": "Heating and cooling",
    "boost.start_block": "Block for {hours} hours",
    "boost.free_dhw": "Hot water is not blocked",
    "boost.free_space": "Heating is not blocked",
    "boost.held": "Held off: {reason}",
    "boost.cooling_continues": "Cooling continues: no supply switch is configured",
    "boost.no_entry": "This card cannot tell which heat pump it belongs to, so it sent no boost; reload the page and try again",
    "setup.tanks": "Tanks",
    "setup.tank_dhw": "DHW tank",
    "setup.tank_wood": "Wood tank",
    // The extra traces inside the house-temperature series. They are drawn
    // dashed in the same colour, and before v5.1.7 nothing named them: one
    // legend chip and one tooltip row said "House temperature" for all
    // three, so hovering the upper or lower zone reported the room's value.
    "series.upper_floor": "Upper floor",
    "series.lower_floor": "Lower floor",
    // No lower-floor thermometer: the trace is the model's own prediction,
    // running open-loop with nothing to correct it. Worth saying, because it
    // can drift from the real downstairs over a few hours.
    "series.lower_floor_modelled": "Lower floor (modelled)",
    // One chip stands for the whole series, extra traces included: every
    // chip carries the series' `data-key`, which is the only granularity
    // the visibility model has, so a chip per trace was three controls
    // doing one job. The chip's title says what else rides on its line;
    // the chart's tooltip is where an individual trace is read.
    "legend.multi_trace_title":
      "{label} ({unit}) — also drawn: {names}. " +
      "Hover the chart to read each trace.",
    // The hot-water band. One name for the pair, because the pair is one
    // thing: dhw_temp ∓ the model's own expected error at that lead. The
    // room's dashed traces above are two real predicted temperatures and
    // are named individually; this one is an envelope and is stated as a
    // single ± figure, so the chart never implies the two are alike.
    "series.dhw_band": "Hot water, expected error",
    "series.dhw_band_note":
      "Dashed: the model's expected error, which widens further ahead. " +
      "Absent until there is enough history.",
    "series.dhw_band_note_floored":
      "Dashed: the model's expected error, which widens further ahead. " +
      "Inside a demand window the lower edge is floored at the window minimum. " +
      "Absent until there is enough history.",

    // chart / plan annotations
    "plan.now": "now",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "No space heating in the pump's current mode: the house trace is the plan's promise, not what the pump is executing.",
    "plan.estimated_prices": "estimated prices",
    "plan.zoom_out": "Zoom out",
    "plan.zoom_in": "Zoom in",
    "plan.show_whole_plan": "Show the whole plan",
    "plan.history_loading": "Loading history…",
    "plan.history_unavailable":
      "No recorded history for these sensors — the recorder may be off, " +
      "or the past was never recorded.",
    "plan.price_estimated": "Price is estimated, not published yet",
    "plan.shared_step_tooltip":
      "Shared step: the pump alternates circuits — hot water first. " +
      "Combined {kw} kW stays under the pump's maximum.",
    "plan.shared_band_title":
      "Space heating and hot water share these quarter hours: the pump " +
      "alternates circuits within each step, hot water first. Their " +
      "combined power never exceeds the heat pump's maximum — this is " +
      "time-sharing, not double-booking.",

    // plan reason codes
    "reasons.comfort_floor": "Holding the minimum temperature",
    "reasons.room_floor": "Lifting the floor for a room below its target",
    "reasons.cheap_price": "Cheapest hours",
    "reasons.preheat_weather": "Pre-heating before colder weather",
    "reasons.scheduled": "Keeping the house at target",
    "reasons.terminal_value": "Leaving the house warm past the horizon",
    "reasons.solar_surplus": "Using solar surplus",
    "reasons.dhw_window": "Charging the tank inside a hot water window",
    "reasons.dhw_ready": "Getting the tank ready for a demand window",
    "reasons.dhw_preheat": "Charging the tank outside the hot water windows",
    "reasons.legionella": "Anti-legionella cycle",
    "reasons.manual_plan": "You scheduled this",
    // The generic fallback; the channel-aware variants below are what a
    // user actually sees. The mode is the setting on the physical unit
    // (heat / hot-water-only / cool), not anything this integration
    // controls -- which is the whole point of the label: the optimizer
    // is not choosing to skip the channel, the pump cannot serve it.
    "reasons.pump_mode":
      "Paused by the pump's operating mode (set on the unit itself)",
    "reasons.pump_mode_dhw":
      "No hot water: the pump's operating mode -- set on the unit -- " +
      "cannot heat water (heat-only or cooling). Switch the unit to a " +
      "mode that includes hot water.",
    "reasons.pump_mode_space":
      "No heating: the pump's operating mode -- set on the unit -- " +
      "cannot heat rooms (hot-water-only or cooling). Switch the unit " +
      "to a heating mode.",
    "reasons.idle": "Not heating",
    "reasons.boost": "A boost you turned on",
    "reasons.block": "A block you turned on",
    "reasons.comfort_mode": "Comfort mode you selected",
    "reasons.system_identification": "Measuring the house (step-response test)",
    "reasons.untagged": "No plan step to attribute it to",
    // R9-UX-1: why an idle step is idle, inferred from the published fields.
    "why.space_off": "Space heating off",
    "why.dhw_off": "Hot water off",
    "why.both_off": "Space heating and hot water off",
    "why.likely": "Likely because:",
    "why.because": "Because:",
    "why.sub_other": "the other channel has the capacity",
    "why.sub_fuse": "the fuse limit caps heating",
    "why.sub_solar": "the plan is waiting for solar",
    "why.sub_dearer": "this hour is pricier than the hours the plan uses",
    "why.sub_coasting": "the temperature is above the floor, so the plan is coasting",
    "why.price_rank":
      "{price} {unit} is among the most expensive {pct} % of the plan " +
      "(cheapest {min})",
    "why.coast_space": "the house is coasting on heat stored {from}\u2013{to}",
    "why.coast_dhw": "the tank was heated {from}\u2013{to}",
    "why.next_space": "the next heating run is at {time} at {price} {unit}",
    "why.next_dhw": "the next hot-water run is at {time} at {price} {unit}",
    "why.tank_above":
      "the tank is at {temp} \u00b0C, above the {min} \u00b0C hot-water minimum",
    "why.solar_ahead":
      "a solar surplus of up to {kw} kW is expected from {time}",

    // slot lanes and the slot menu
    "slots.lane_dhw": "Hot water",
    "slots.lane_space": "Heating",
    "slots.lane_wood": "Wood",
    "menu.remove_slot_dhw": "Remove this hot water slot",
    "menu.remove_slot_space": "Remove this heating slot",
    "menu.add_slot_dhw": "Add a hot water slot here",
    "menu.add_slot_space": "Add a heating slot here",
    "menu.remove_slot_at_dhw": "Remove the hot water slot {start}–{end}",
    "menu.remove_slot_at_space": "Remove the heating slot {start}–{end}",
    "slots.no_plan_to_pin": "No plan to pin yet.",
    "slots.applying": "Applying…",
    "slots.until_suffix": " until {expiry}",
    "slots.pinned_result":
      "Pinned{until}. These slots will be kept unless doing so would take " +
      "the house or the tank below its limits.",
    "slots.clearing": "Clearing…",
    "slots.back_to_auto_result": "Back to automatic planning.",
    "slots.released_one": "{n} plan step was released to protect the house or the tank.",
    "slots.released_other": "{n} plan steps were released to protect the house or the tank.",
    "slots.pinned_status": "Your slots are pinned{until}.",

    // what-if panel
    "whatif.todays_slots": "Today's slots",
    "whatif.slots_hint":
      "Drag a slot along its lane at the bottom of the chart to move it, " +
      "drag either edge to resize it, or right-click a lane to add and " +
      "remove slots. Applying pins them for the next {hours} hours.",
    "whatif.zoom_limit_hint":
      "Zoomed in — editing stops at the visible edge. Drag a slot against " +
      "the edge to pan, or {button}.",
    "whatif.show_whole_plan_button": "show the whole plan",
    "whatif.apply_plan": "Apply this plan",
    "whatif.undo_changes": "Undo my changes",
    "whatif.back_to_auto": "Back to automatic",
    "whatif.usual_schedule": "My usual schedule",
    "whatif.schedule_hint":
      "These are the recurring hours the optimizer plans against every " +
      "day, not just today.",
    "whatif.heating_hours": "Heating hours",
    "whatif.day_from": "Day from",
    "whatif.day_start_aria": "Heating day starts",
    "whatif.day_to": "to",
    "whatif.day_end_aria": "Heating day ends",
    "whatif.setback_hint": "Outside these hours the night setback applies.",
    "whatif.dhw_windows": "Hot water windows",
    "whatif.window_start_aria": "Window {n} start",
    "whatif.window_end_aria": "Window {n} end",
    "whatif.remove": "Remove",
    "whatif.remove_window_aria": "Remove window {n}",
    "whatif.window_days_aria": "Window {n} days",
    "whatif.days_daily": "Every day",
    "whatif.days_weekdays": "Weekdays",
    "whatif.days_weekend": "Weekend",
    "whatif.days_monday": "Monday",
    "whatif.days_tuesday": "Tuesday",
    "whatif.days_wednesday": "Wednesday",
    "whatif.days_thursday": "Thursday",
    "whatif.days_friday": "Friday",
    "whatif.days_saturday": "Saturday",
    "whatif.days_sunday": "Sunday",
    "whatif.no_windows_hint": "No windows: the optimizer plans hot water from your learned usage pattern, or keeps it ready around the clock when the hot water schedule is turned off.",
    "whatif.add_window": "+ Add window",
    "whatif.quiet_windows": "Silent windows",
    "whatif.quiet_hint":
      "Silent caps the compressor in those hours. Off means the plan " +
      "schedules no space heating and no hot water in the window — " +
      "nothing extra is written.",
    "whatif.quiet_action_silent": "Silent",
    "whatif.quiet_action_off": "Off",
    "whatif.quiet_action_aria": "Window {n} action",
    "whatif.quiet_not_enforced": "not enforced",
    "whatif.quiet_frac": "Power kept in silent mode",
    "whatif.quiet_frac_note": "The power fraction is still 1.0, so silent rows cap nothing until you lower it, unless a power or compressor frequency reading sets the cap.",
    "whatif.add_quiet": "+ Add window",
    "whatif.no_quiet_hint": "No silent or off windows.",
    "whatif.wood": "Wood fire",
    "whatif.wood_liters": "Liters",
    "whatif.add_wood_slot": "Add a wood slot",
    "whatif.simulate": "Simulate these slots",
    "whatif.save_schedule": "Save as my schedule",
    "whatif.reset": "Reset",
    "whatif.idle_status":
      "Change a setting to see what it would cost. Simulating changes " +
      "nothing; saving replaces your configured schedule.",
    "whatif.temperatures": "Temperatures",
    "whatif.temperatures_hint":
      "How warm the house is kept during the heating day, and how cool " +
      "the hot water tank is allowed to get inside a demand window. Both " +
      "are priced the same way as the schedule above.",
    "whatif.comfort_temp": "Comfort temperature",
    "whatif.dhw_min": "Minimum hot water",
    "whatif.dhw_min_aria": "Minimum hot water temperature",
    "whatif.cap_no_setpoint":
      "Capped at {t}&nbsp;°C, far enough below the hot water setpoint to " +
      "leave the tank a band to work in.",
    "whatif.cap_with_setpoint":
      "Capped at {t}&nbsp;°C: a {band}&nbsp;°C band below the " +
      "{setpoint}&nbsp;°C setpoint, so the tank has room to work in " +
      "instead of chasing its target.",
    "whatif.clamped_warning":
      "Your saved minimum of {a}&nbsp;°C is above that limit, so the " +
      "slider shows {b}&nbsp;°C. Saving will store the lower value.",
    "whatif.confirm_overwrite": "Confirm: overwrite my schedule",
    "whatif.confirm_hint":
      "This replaces your configured heating hours, hot water windows and " +
      "temperatures, and reloads the integration. Press again to confirm.",
    "whatif.saving": "Saving…",
    "whatif.saved_result":
      "Saved. The optimizer is reloading and will plan against the new " +
      "schedule.",
    "whatif.simulating": "Working out what that would cost…",
    "whatif.same_cost":
      "<b>About the same cost</b> as the current plan, {basis}.",
    "whatif.cheaper_per_month":
      '<b class="cheaper">{amount} less per month</b> than the current plan, ' +
      "{basis}.",
    "whatif.dearer_per_month":
      '<b class="dearer">{amount} more per month</b> than the current plan, ' +
      "{basis}.",
    "whatif.basis_plans": "in steady state",
    "whatif.basis_schedule":
      "an estimate at the day's average weather and price that leaves out " +
      "the optimizer's load shifting",
    "whatif.min_room_temp": "Coldest the house gets: {t} °C",
    "whatif.min_dhw_temp": "Lowest tank temperature: {t} °C",
    "whatif.compressor_starts_one": "{n} compressor start",
    "whatif.compressor_starts_other": "{n} compressor starts",
    "whatif.rate_limited":
      "<i>(previous estimate; simulations are rate-limited)</i>",

    // cost delta row
    "stats.no_plan_to_compare": "No plan data to compare against yet.",
    "stats.cheaper": "cheaper",
    "stats.dearer": "pricier",
    "stats.the_same": "the same",
    "stats.delta_detail":
      "{verdict} than the saved plan ({planned} → {edited}&nbsp;{currency}, " +
      "estimated)",
    "stats.delta_detail_same":
      "the same as the saved plan ({planned} → {edited}&nbsp;{currency}, " +
      "estimated)",

    // expiry prose
    "time.tomorrow": "{time} tomorrow",
    "time.on_weekday": "{time} on {weekday}",

    // setup page
    "setup.not_published":
      "The setup description has not been published yet. It appears with " +
      "the plan sensors after the integration loads.",
    "setup.editing_hint":
      "Drag a box to move it, drag a port to connect two boxes, or click " +
      "a pipe to remove it. Only a drawing that matches a supported " +
      "layout can be saved.",
    "setup.assign_hint":
      "Click any sensor to assign it, or to clear it. An empty slot is a " +
      "sensor this setup could use and does not have; it is shown on " +
      "purpose.",
    "setup.done_editing": "Done editing",
    "setup.edit_layout": "Edit layout",
    "setup.save_layout": "Save layout",
    "setup.undo_layout": "Undo",
    "setup.undo_layout_aria":
      "Undo the changes and go back to the layout in use, staying in the " +
      "editor",
    "setup.tidy_layout": "Tidy up",
    "setup.tidy_layout_aria":
      "Arrange the boxes neatly in their columns again",
    "setup.verdict_match": "Matches {label}.",
    "setup.verdict_req": "{label} — {requirement}.",
    "setup.verdict_not_modelled":
      "{label} — known but not modelled yet, so it cannot be selected.",
    "setup.verdict_needs": "{label} — needs {requirement}.",
    "setup.verdict_cannot_store":
      "{label} — the current configuration cannot store this layout.",
    "setup.no_catalog": "No layout catalog was published for this system.",
    "setup.verdict_no_match": "No supported layout matches. Closest: {label}.",
    "setup.verdict_extra_edges": "Not in it: {edges}.",
    "setup.verdict_missing_edges": "Missing: {edges}.",
    "setup.saved_reloading": "Saved {label}. Reloading…",
    "setup.svg_aria": "Configured system",
    "setup.pipe_remove_aria": "{label} — press Enter or Delete to remove this connection",
    "setup.box_move_aria":
      "{label} — arrow keys move this box, Enter starts a connection to " +
      "another box",
    "setup.box_connect_from_aria":
      "{label} — connecting; press Enter on another box to connect it, " +
      "Escape to cancel",

    // place labels (layout editor rejection lines)
    "places.heat_pump": "Heat pump",
    "places.buffer_tank": "Buffer tank",
    "places.mixing_valve": "Mixing valve",
    "places.upper_zone": "Upper floor",
    "places.lower_zone": "Lower floor",
    "places.wood_tank": "Wood tank",
    "places.wood_valve": "Wood mixing valve",
    "places.dhw_tank": "Hot water tank",
    "places.slab_shunt": "Slab shunt",

    // setup diagram boxes and captions
    "setup.box_hp_tank": "Heat pump tank",
    "setup.box_buffer_tank": "Buffer tank",
    "setup.box_system_water": "System water",
    "setup.box_4way_valve": "4-way mixing valve",
    "setup.box_mixing_valve": "Mixing valve",
    "setup.box_outside": "Outside",
    "setup.box_heat_pump": "Heat pump",
    "setup.box_wood_tank": "Wood furnace tank ({v} L)",
    "setup.wood_caption": "modelled as heat into the heat-pump tank",
    "setup.buffer_stores": "stores up to {t} °C",
    "setup.buffer_too_small": "too small to store",
    "setup.no_valve_caption": "no mixing valve: delivery is not throttled",
    "setup.box_dhw_tank": "Hot water tank",
    "setup.dhw_combi_caption": "made in the buffer tank (combi)",
    "setup.dhw_coil_caption": "refilled through a wood tank coil",
    "setup.dhw_coil_preheats": "preheats the mains water",
    "setup.dhw_coil_off": "coil configured, not modelled",
    "setup.dhw_coil_off_why": "needs the two-tank layout",
    "setup.dhw_coil_none": "no hot-water coil",
    "setup.dhw_coil_none_why": "wood heat only",
    "setup.box_upper_floor": "Upper floor",
    "setup.box_house": "House",
    "setup.box_lower_floor": "Lower floor (slab)",
    "setup.box_lower_floor_radiators": "Lower floor (radiators)",

    // setup slot rows / live values
    "setup.unavailable": "unavailable",
    "setup.source_weather": "weather forecast",
    "setup.not_configured": "not configured",
    "setup.click_to_assign_title": "{label} — click to assign",

    // the folded unset-inputs block (R10-UX-SETUP) and the options pages its
    // Configure control names. Those four names are the options menu labels
    // config_flow.py publishes; tests/card.mjs pins them against
    // translations/en.json so the card cannot point at a step it misnames.
    "setup.unset_count": "{n} optional inputs not set",
    "setup.unset_count_one": "1 optional input not set",
    "setup.fold_show": "Show the {n} unset inputs",
    "setup.fold_hide": "Hide the {n} unset inputs",
    "setup.configure": "Configure",
    "setup.configure_page": "Configure: {page}",
    "setup.configure_dest":
      "Configure opens this integration in Settings → Devices & services. " +
      "Home Assistant has no link into an options page, so from there " +
      "choose Configure → {find} (or the matching group) → the page named on the button.",
    "setup.page_find_setting": "Find a setting",
    "setup.type_outside": "outside air",
    "setup.type_heat_source": "heat source",
    "setup.type_valve": "mixing valve",
    "setup.type_store": "heat store",
    "setup.type_hot_water": "hot water store",
    "setup.type_coil": "heat store with a hot-water coil",
    "setup.type_coil_off": "heat store with a hot-water coil that is not modelled",
    "setup.type_radiator": "radiator circuit",
    "setup.type_slab": "underfloor slab circuit",
    "setup.page_entities": "Sensors and entities",
    "setup.page_entities_pump": "Heat pump telemetry",
    "setup.page_building": "Heating system and heat storage",
    "setup.page_hot_water_tank": "Hot water tank and inlet",

    // entity picker
    "setup.picker_aria": "Entity for {slot}",
    "setup.picker_none": "(not configured)",
    "setup.assign": "Assign",
    "setup.cancel": "Cancel",
    "setup.picker_count": "{n} matching {domains} entities.",
    "setup.picker_filter_placeholder": "Type to narrow the list…",
    "setup.picker_filter_aria": "Filter entities for {slot}",
    "setup.picker_showing": "Showing {n} of {total} — type to narrow.",
    "setup.picker_no_match": "Nothing matches \"{q}\".",
    "setup.picker_missing": "not available right now",
    "setup.confirm_clear": "Confirm: clear this sensor",
    "setup.confirm_clear_hint":
      "This removes {entity} from \"{label}\" and reloads the integration. " +
      "Press Assign again to confirm.",
    "setup.assigned_reloading": "Assigned {entity}. Reloading…",
    "setup.cleared_reloading": "Cleared. Reloading…",
    "setup.manual_setpoint": "Manual setpoint (°C)",
    "setup.manual_setpoint_aria": "Manual valve setpoint in degrees Celsius",
    "setup.manual_setpoint_hint":
      "Used when no target sensor is assigned. 0 uses the comfort-band top.",
    "setup.setpoint_reloading": "Setpoint {n} °C. Reloading…",

    // errors and diagnostics
    "errors.not_connected": "Not connected to Home Assistant.",
    "errors.invalid_window_time": "The window \"{window}\" is not a valid time.",
    "errors.day_start_equals_end":
      "The heating day starts and ends at the same hour, which would " +
      "leave no comfort period at all.",
    "errors.could_not_apply": "Could not apply: {err}",
    "errors.could_not_clear": "Could not clear: {err}",
    "errors.could_not_save": "Could not save: {err}",
    "errors.could_not_simulate": "Could not simulate: {err}",
    "errors.no_answer": "No answer from the optimizer.",
    "errors.could_not_save_layout": "Could not save the layout: {err}",
    "errors.could_not_assign": "Could not assign: {err}",
    "errors.diag_space": "Space heating",
    "errors.diag_dhw": "DHW",
    "errors.no_plan_data": "No plan data available yet.",
    "errors.diag_not_found":
      "{label}: no entity found. Looked for <code>{id}</code>. Check the " +
      "entity id in Developer Tools &gt; States and set " +
      "<code>{kind}_entity</code> in the card config.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> is {state}.",
    "errors.diag_no_forecast":
      "{label}: <code>{id}</code> has no forecast attribute yet. It " +
      "appears after the first optimization run.",
    "errors.diag_empty_forecast":
      "{label}: <code>{id}</code> published an empty forecast.",
    "errors.diag_out_of_window":
      "{label}: <code>{id}</code> has {n} points, but none fall in the " +
      "selected window.",

    // setConfig errors (the literal prefix and quoted config keys are part
    // of the contract and stay untranslated inside each message)
    "errors.cfg_not_object":
      "heatpump-optimizer-card: configuration must be an object",
    "errors.cfg_space_entity":
      "heatpump-optimizer-card: 'space_entity' must be an entity id string",
    "errors.cfg_dhw_entity":
      "heatpump-optimizer-card: 'dhw_entity' must be an entity id string",
    "errors.cfg_solar_entity":
      "heatpump-optimizer-card: 'solar_entity' must be an entity id string",
    "errors.cfg_what_if":
      "heatpump-optimizer-card: 'what_if' must be true or false",
    "errors.cfg_hours":
      "heatpump-optimizer-card: 'hours' must be a number between 1 and 168",
    "errors.cfg_title": "heatpump-optimizer-card: 'title' must be a string",
    "errors.cfg_series": "heatpump-optimizer-card: 'series' must be a map",
    "errors.cfg_series_unknown":
      "heatpump-optimizer-card: unknown series '{k}' in 'series'",
    "errors.cfg_series_visibility":
      "heatpump-optimizer-card: series '{k}' visibility must be true or false",
    "errors.cfg_show_stats":
      "heatpump-optimizer-card: 'show_stats' must be true or false",
    "errors.cfg_show_boost":
      "heatpump-optimizer-card: 'show_boost' must be true or false",

    // headline stats row
    "headline.savings": "Projected savings",
    "headline.savings_title":
      "Estimated saving of the current plan against unoptimized heating.",
    "headline.savings_caveat": "vs. unoptimized heating",
    "headline.score": "Optimization score",
    "headline.score_title":
      "How well the whole installation is set up and running, 0–100.",
    "headline.score_click_hint": "Click for what makes up the score.",
    // The per-score explanations: one line each of what it measures and
    // what a low value points at. Written for an owner staring at a 5/100
    // and wanting to know where the 95 went.
    "score.part_overall": "The average of the heat pump and driving scores, whichever have evidence. The house score is shown but not averaged in. Not a score of its own.",
    "score.part_envelope":
      "House: the envelope's heat loss in W/K, corrected for thermal mass, " +
      "against what is typical for the configured house type and building " +
      "era. 50 is typical for that type and era; above is tighter, below " +
      "leakier. Never 0 — that is only for no data.",
    "score.part_machine":
      "Heat pump: the measured COP — heat delivered per kWh of electricity, " +
      "from a heat meter over a power meter, neither an estimate — in each " +
      "3 °C outdoor band, against the pump's own history in that band. 100 " +
      "is matching its history; each point below is a lasting COP shortfall " +
      "(see the COP health diagnostics). A band is watched once it holds 20 " +
      "samples; no grade yet means no band does — not a zero. Without a " +
      "metered heat reading there is no grade at all.",
    "score.part_operation":
      "Driving: whether the plan buys at the cheap hours. Each day's " +
      "energy is priced against that day's flat mean spot price — buying " +
      "20% below flat scores 100, at or above flat scores 0 — and the grade " +
      "averages recent days. No grade means no priced day scored yet — not a zero.",
    "score.no_evidence": "No evidence yet — not a zero.",
    // Why a score has no grade: one line per code the coordinator
    // publishes in the score sensor's `reasons` (#2258).
    "score.reason_no_house_model":
      "No house model: thermal mass or heat loss is not configured.",
    "score.reason_heat_loss_learning": "Still learning the house's heat loss.",
    "score.reason_heat_loss_refit_disagrees":
      "The learned heat loss disagrees with recent days; a refit is on offer.",
    "score.reason_cop_watch_learning": "Not enough COP data yet to watch the heat pump.",
    "score.reason_cop_unmeasurable": "COP cannot be measured on this install, so the heat pump is not graded: it needs a heat energy meter or a thermal power meter covering the heating circuit and a power meter, neither an estimate.",
    "score.reason_no_scored_day": "Waiting for the first scored day.",
    "score.reason_free_price_reset":
      "Reset after a run of free-price days; waiting for a priced day.",
    "score.reason_first_scored_day": "Waiting for the first scored day.",
    // Short names for the breakdown rows; the explanations follow below.
    "score.label_envelope": "House",
    // What moves the house grade off 50, one per code the coordinator
    // publishes in `envelope_drivers` (#2816), with its signed points.
    "score.driver_loss_vs_typical": "configured heat loss vs typical for the type and era",
    "score.driver_learned_heat_loss": "learned heat loss vs configured",
    "score.driver_thermal_mass": "thermal-mass correction",
    "score.driver_typical": "typical for its type and era",
    // The heat-pump and Driving grades' drivers (`machine_drivers`,
    // `operation_drivers`), and their lines when none moves a point.
    "score.driver_cop_shortfall": "COP below its own history",
    "score.driver_cheap_hours": "energy bought below the day's mean price",
    "score.driver_dear_hours": "energy bought above the day's mean price",
    "score.driver_earlier_days": "days scored before these drivers were kept",
    "score.driver_typical_machine": "matches its own COP history",
    "score.driver_typical_operation": "bought at the day's flat mean price",
    // What an ungraded heat pump waits on (`machine_evidence`).
    "score.evidence_bands": "samples per outdoor band, {required} needed: {bands}",
    "score.evidence_band": "{lo} to {hi} °C: {n} samples",
    "score.evidence_band_dhw": "{lo} to {hi} °C hot water: {n} samples",
    "score.evidence_empty": "no COP samples yet",
    "score.evidence_frozen": "{n} refused while learning was frozen",
    "score.label_machine": "Heat pump",
    "score.label_operation": "Driving",
    // The percent is a template because the spacing is orthographic:
    // English sets "(8%)", Swedish "(8 %)".
    "headline.savings_pct": "({pct}%)",
    // R10-CARD-COLLAPSE: the headline's two folds. The why-now fold reuses
    // its own "whynow.title"; the narrative fold's rows total in one line.
    "fold.narrative_title": "Plan by reason",
    "fold.narrative_total": "{kwh} kWh · {cost} in total",
    "fold.hint": "Click to show or hide the details.",
    "whynow.title": "Why now",
    "whynow.metric":
      "The reasons weighing on this hour's plan. Each row is one reason: the arrow shows whether it pushes the heat pump to run or to idle, and the percentage is its share of the total push this hour. A high share means that reason pushes hardest; the plan weighs the whole day's hours together, so the heat pump can still do the opposite this hour. No data means the optimizer has no plan for this hour yet, for example before the first solve or while the price forecast is missing.",
    "whynow.no_data": "No data",
    "whynow.all_neutral": "No effect now from any reason.",
    "whynow.dir_run": "pushes toward running",
    "whynow.dir_idle": "pushes toward idle",
    "whynow.dir_neutral": "no effect now",
    "whynow.weight": "{sign}{w}%",
    "whynow.driver_price_rank": "Price rank",
    "whynow.explain_price_rank":
      "How cheap this slot is against the rest of the plan: the cheapest slot pushes fully toward running, the most expensive toward idle.",
    "whynow.driver_comfort_floor": "Comfort floor",
    "whynow.explain_comfort_floor":
      "How far the room is from the middle of its comfort band, above the comfort floor: below the middle pushes toward running, above it toward idle.",
    "whynow.driver_room_lift": "Room lift",
    "whynow.explain_room_lift":
      "How far a room below its target lifts the comfort floor in this slot; it only ever pushes toward running.",
    "whynow.driver_mold_guard": "Mold guard",
    "whynow.explain_mold_guard":
      "How far the mold guard lifts the lowest allowed temperature above the comfort minimum in this slot; it only ever pushes toward running.",
    "whynow.driver_away": "Away",
    "whynow.explain_away":
      "How far away mode or the holiday schedule lowers the lowest allowed temperature; it only ever pushes toward idle.",
    "whynow.driver_forecast": "Forecast",
    "whynow.explain_forecast":
      "This slot's weather against the next 8 hours: colder, windier or wetter ahead pushes toward running now, more sun ahead toward idle.",
    // The tile row and the header's status pill (R9-UI-3, #1791).
    "tiles.price_now": "Price now",
    "tiles.planned": "Planned heating",
    "tiles.planned_title":
      "Electricity the current plan uses for heating over its horizon.",
    "tiles.cost": "Plan cost",
    "tiles.cost_title":
      "What the current plan's electricity costs over its horizon.",
    "tiles.indoor": "Indoor",
    "status.heating_space": "Heating space",
    "status.heating_dhw": "Heating DHW",
    "status.heating_both": "Heating space+DHW",
    "status.external_heat": "External heat detected",
    "status.external_heat_title":
      "Something other than the heat pump is warming the tanks. Planned " +
      "heating is held back while they stay warm enough.",
    "status.idle": "Idle",
    "status.stale": "Plan stale",
    "status.stale_title":
      "No new plan for more than {minutes} min. In auto and economy mode " +
      "the pump runs on its own curve until a solve succeeds.",
    "status.fallback": "Fallback: pump's own curve",
    "status.fallback_title":
      "The integration has no plan yet, so the pump runs on its own curve.",
    "status.manual": "Manual plan until {time}",
    "status.manual_open": "Manual plan",

    // keyboard access (aria labels)
    "slots.slot_aria":
      "{lane} {start}–{end}. Press Enter for actions, Delete to remove.",
    "slots.lane_aria": "{lane} lane. Press Enter to add a slot.",
    "slots.group_aria":
      "{lane} {times}. Press Enter or Delete to choose a slot.",

    // visual config editor
    "editor.title": "Title",
    "editor.space_entity": "Space heating plan sensor",
    "editor.dhw_entity": "Hot water plan sensor",
    "editor.solar_entity": "Solar irradiance sensor",
    "editor.hours": "Hours to show",
    "editor.what_if": "Show the schedule editor",
    "editor.show_stats": "Show the headline stats",
    "editor.show_boost": "Show the boost controls",
    "editor.currency": "Currency",
    "editor.series": "Series shown by default",
  },

  sv: {
    "header.default_title": "Värmepumpsplan",
    "header.enlarge": "Förstora",
    "header.enlarge_chart": "Förstora diagrammet",
    "header.tab_plan": "Plan",
    "header.tab_setup": "Anläggning",
    "header.tab_savings": "Sparande",
    "header.tab_advisor": "Rådgivare",
    "header.tab_health": "Hälsa",
    "health.inputs": "Indata",
    "health.plan": "Plan",
    "health.learning": "Lär sig fortfarande",
    "health.checklist": "Checklista för första planen",
    "health.fresh": "Aktuell",
    "health.stale": "Inaktuell",
    "health.p_unavailable": "Otillgänglig",
    "health.p_missing_entity": "Entiteten saknas",
    "health.p_not_numeric": "Inte ett tal",
    "health.p_implausible": "Utanför rimligt intervall",
    "health.p_unknown_value": "Okänt tillstånd",
    "health.p_not_boolean": "Ingen ja/nej-flagga",
    "health.p_unknown_unit": "Okänd enhet",
    "health.p_no_flow": "Inget flöde under drift",
    "health.p_not_configured": "Inte inställd",
    "health.ago": "{age} sedan",
    "health.limit": "gräns {limit}",
    "health.no_age": "ingen avläsning",
    "health.pill_ok": "Alla indata aktuella",
    "health.pill_one": "1 indataproblem",
    "health.pill_other": "{n} indataproblem",
    "health.solved": "Löst för {age} sedan",
    "health.next_solve": "Nästa lösning om {age}",
    "health.next_due": "Nästa lösning är försenad",
    "health.steps": "{n} steg",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Indikator för bortavaro",
    "health.input_buffer_room_temp_entity": "Temperaturgivare vid ackumulatortanken",
    "health.input_buffer_tank_temp_entity": "Temperaturgivare för buffertank",
    "health.input_buffer_tank_temp_entity_system_water": "Temperaturgivare för systemvatten",
    "health.input_compressor_freq_entity": "Entitet för kompressorfrekvens",
    "health.input_dhw_disinfection_switch_entity": "Pumpens desinfektionsbrytare",
    "health.input_dhw_inlet_entity": "Givare för inkommande kallvatten",
    "health.input_dhw_setpoint_entity": "Värmepumpens börvärdesenhet för varmvatten",
    "health.input_dhw_temp_entity": "Givare för varmvattenberedarens temperatur",
    "health.input_external_heat_entity": "Givare för panna eller rökgas",
    "health.input_hybrid_source_cost_entity": "Kostnadsentitet",
    "health.input_hybrid_source_availability_entity": "Säsongsbrytare",
    "health.input_floor_return_temp_entity": "Givare för golv- eller radiatorkretsens returtemperatur",
    "health.input_floor_return_temp_entity_floor": "Givare för golvvärmens returtemperatur",
    "health.input_floor_return_temp_entity_radiators": "Givare för radiatorkretsens returtemperatur",
    "health.input_flow_meter_entity": "Givare för vattenflöde",
    "health.input_house_flow_meter_entity": "Flödesgivare för huskretsen",
    "health.input_house_supply_temp_entity": "Framledningstemperatur för huskretsen",
    "health.input_house_return_temp_entity": "Returtemperatur för huskretsen",
    "health.input_grid_fee_entity": "Sensor för aktuell avgift",
    "health.input_heat_pump_backup_heater_entity": "Elpatron för värme",
    "health.input_heat_pump_duty_entity": "Pågående drift",
    "health.input_heat_pump_capacity_limited_entity": "Begränsad effekt (nattläge)",
    "health.input_heat_pump_cop_entity": "Värmepumpens COP-givare",
    "health.input_heat_pump_defrost_entity": "Avfrostning",
    "health.input_heat_pump_dhw_booster_entity": "Elpatron i varmvattenberedaren",
    "health.input_heat_pump_energy_entity": "Energimätare för värmepumpen",
    "health.input_heat_pump_fault_entity": "Felindikering",
    "health.input_heat_pump_heat_energy_entity": "Värmemängdsmätare för värmepumpen",
    "health.input_heat_pump_mode_entity": "Värmepumpens driftläge",
    "health.input_space_hysteresis_entity": "Starthysteres uppvärmning",
    "health.input_dhw_hysteresis_entity": "Starthysteres varmvatten",
    "health.input_heat_pump_online_entity": "Pumpen är uppkopplad",
    "health.input_heat_pump_power_entity": "Effektmätare för värmepumpen",
    "health.input_heat_pump_return_temp_entity": "Returtemperatur",
    "health.input_heat_pump_supply_temp_entity": "Framledningstemperatur",
    "health.input_heat_pump_switch_entity": "Strömbrytare för värmepumpen",
    "health.input_heat_pump_thermal_power_entity": "Värmeeffektmätare för värmepumpen",
    "health.input_holiday_calendar_entity": "Lovprofilkalender",
    "health.input_house_power_entity": "Effektmätare för hela huset",
    "health.input_indoor_humidity_entity": "Inomhusfuktsensor",
    "health.input_indoor_temp_entity": "Inomhusgivare",
    "health.input_lower_floor_temp_entity": "Givare för temperaturen på nedre plan",
    "health.input_mixing_valve_target_entity": "Givare för ventilens börvärde",
    "health.input_mixing_valve_write_entity": "Ventilens styrenhet",
    "health.input_heat_curve_displace_entity": "Entitet för värmekurvans förskjutning",
    "health.input_outdoor_temp_entity": "Utomhusgivare",
    "health.input_price_entity": "Prissensor (Nord Pool eller liknande)",
    "health.input_pv_export_price_entity": "Entitet för ersättning",
    "health.input_pv_production_entity": "Sensor för solproduktion",
    "health.input_solar_radiation_entity": "Solinstrålningsgivare",
    "health.input_space_circulation_pump_entity": "Brytare för värmesystemets cirkulationspump",
    "health.input_space_setpoint_entity": "Börvärdesenhet för rumsuppvärmning",
    "health.input_space_setpoint_high_limit_entity": "Givare för styrenhetens högsta börvärde",
    "health.input_space_setpoint_low_limit_entity": "Givare för styrenhetens lägsta börvärde",
    "health.input_valve_outlet_temp_entity": "Temperatur efter shunten mellan ved- och värmepumpstank",
    "health.input_vvc_pump_entity": "Brytare för VVC-pump",
    "health.input_weather_entity": "Väderprognos",
    "health.input_wood_tank_bottom_entity": "Vedtankens bottengivare",
    "health.input_wood_tank_top_entity": "Vedtankens toppgivare",
    "health.learn_savings": "Sparande den här månaden",
    "health.learn_savings_why": "Väntar på den första månaden med bokfört sparande",
    "health.learn_cop": "Värmepumpens COP",
    "health.learn_accuracy": "Prognosträffsäkerhet",
    "health.learn_accuracy_why": "Väntar på det första bedömda intervallet",
    "health.learn_score": "Optimeringspoäng",
    "health.model": "Vad modellen har lärt sig",
    "health.model_heat_loss": "Husets värmeförlust",
    "health.model_solar": "Solinstrålning",
    "health.model_lower": "Nedre våningen",
    "health.model_tank": "Varmvattentankens avsvalning",
    "health.model_cop": "Värmepumpens verkningsgrad",
    "health.model_gains": "Internvärme per timme",
    "health.model_house": "Huset",
    "health.model_lower_floor": "Nedre våningen",
    "health.model_from": "Inlärt från {n} mätningar.",
    "health.model_estimate": "Fortfarande inställningarnas uppskattning: inga mätningar än.",
    "health.model_default": "Fortfarande inställningarnas värde: inga mätningar än.",
    "health.model_learning": "Lär sig: {n} av ungefär {need} mätningar.",
    "health.model_faster": "{what} förlorar värme {pct} % snabbare än inställningarna uppskattade.",
    "health.model_slower": "{what} förlorar värme {pct} % långsammare än inställningarna uppskattade.",
    "health.model_as_set": "{what} förlorar värme som inställningarna uppskattade.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Fönsterskala {v}",
    "health.model_share": "{v} % av husets samlade uppskattning",
    "health.model_per_hour": "{v} °C per timme",
    "health.model_cop_normal": "Normal (COP-skala {v})",
    "health.model_cop_low": "Under sin egen historik",
    "health.model_cop_fine": "Inga tecken på försämring.",
    "health.model_cop_alarm": "Den ger mindre värme per kWh än förut; kontrollera filter, avfrostning och flöde.",
    "health.model_gains_peak": "Människor, matlagning och apparater ger upp till {kw} kW runt {hh}:00.",
    "health.support_title": "Ser något fel ut?",
    "health.support_detail":
      "Ladda ner diagnostik sparar en fil för en felrapport: " +
      "den innehåller senaste diagnosen, indatas tillstånd, den aktuella planen och vad modellen har lärt sig, " +
      "utan nycklar, namn, personer, kalendrar och platser.",
    "health.act_diagnostics": "Ladda ner diagnostik",
    "health.check_price": "Priskälla ansluten",
    "health.check_weather": "Väderprognos tillgänglig",
    "health.check_indoor": "Inomhusgivare",
    "health.check_control": "Värmepumpsstyrning ansluten",
    "health.check_power": "Effektmätare på värmepumpen: gör att sparandet mäts i stället för modelleras",
    "health.check_insight": "Vissa insiktsgivare är avstängda som standard; Visa listar integrationens entiteter, även de avstängda, där du kan slå på dem",
    "health.act_assign": "Tilldela",
    "health.act_show": "Visa",
    "health.input_other": "Indata",
    "health.learner_waiting": "Väntar: {why}.",
    "health.learner_wait_colder": "den lär sig när det är tillräckligt kallt ute",
    "health.learner_wait_darker": "den lär sig under mörka timmar",
    "health.learner_wait_sunnier": "den lär sig i solsken",
    "health.learner_frozen": "Pausad efter en boost till {time}.",
    "health.learner_frozen_any": "Pausad medan en boost pågår.",
    "health.learner_frozen_other": "Pausad tills dess indata är användbara igen.",
    "health.learner_waiting_any": "Väntar på förhållanden den kan lära sig i.",
    "health.learner_counting": "Lär sig: {pct} % av mätningarna den behöver.",
    "health.learner_eta": "Ungefär {d} dagar tills den är inlärd.",
    "health.learner_settling": "Stabiliserar sitt värde: {pct} %.",
    "health.learner_settling_any": "Stabiliserar sitt värde.",
    "health.model_unobservable": "Går inte att observera utan effektmätare.",
    "health.cop_measured": "Mätt för {age} sedan.",
    "health.cop_reason_heat_metered": "Mätt med värmemängdsmätaren.",
    "health.cop_reason_not_measurable": "COP går inte att mäta i den här installationen: den saknar värmeavläsning, och utan en sådan är verkningsgraden modellens egen. En värmemängdsmätare eller värmeeffektmätare som omfattar värmekretsen, varmvattnet inräknat, skulle mäta den.",
    "health.cop_reason_estimated_inputs": "COP går inte att mäta i den här installationen: dess effekt- eller värmeavläsning är pumpens egen uppskattning, så värme genom effekt är tillverkarmodellens COP. En verklig värmemätare och effektmätare, varmvattenkretsen inräknad, skulle mäta den.",
    "health.cop_reason_no_heat_reading": "Värmemätaren gav ingen användbar avläsning under intervallet.",
    "health.cop_reason_sensor": "Mätt med COP-givaren.",
    "health.cop_reason_sensor_estimate": "COP går inte att mäta i den här installationen: COP-givaren är markerad som pumpens egen uppskattning. Den tränar ändå verkningsgradskorrigeringen. En COP beräknad från en verklig värmemätare och effektmätare skulle mäta den.",
    "health.cop_reason_no_cop_reading": "COP-givaren gav ingen användbar avläsning under intervallet.",
    "health.cop_reason_cop_learning_off": "Inlärningen av COP-korrigeringen är avstängd i inställningarna.",
    "health.model_cop_map": "Din karta (COP-skala {v})",
    "health.cop_map_learns": "En prestandakarta gäller: det som lärs är en enda korrektionsfaktor på den, COP-skalan.",
    "health.cop_map_fixed": "Inlärningen är avstängd: planen läser COP från din prestandakarta vid den inställda COP-skalan, och ingenting lärs.",
    "health.cop_reason_awaiting_draw_evidence": "Väntar på att se om effektuttaget följer planen.",
    "health.cop_reason_no_electric_meter": "Behöver en effekt- eller energimätare på värmepumpen.",
    "health.cop_reason_no_measured_power": "Väntar på en effektavläsning från värmepumpen.",
    "health.cop_reason_learners_frozen": "Inlärningen är pausad.",
    "health.cop_reason_duty_floor": "Värmepumpen gick för lite under intervallet för att bedömas.",
    "health.cop_reason_frost_band": "Hoppades över i frostbandet, där avfrostning stör avläsningen.",
    "health.cop_reason_draw_distorted": "Effektuttaget stördes av något annat under intervallet.",
    "health.cop_reason_tracking_gate": "Pumpens effektuttag mot planen avvek mer än 30 % från sitt senaste medelvärde under intervallet.",
    "health.cop_reason_draw_off_ask": "Effektuttaget avvek från det planen begärde.",
    "health.cop_reason_blended_duty": "Rumsvärme och varmvatten delade intervallet, så inget av dem kan bedömas.",
    "health.cop_reason_modelled_cop": "Modellens egen verkningsgrad för intervallet var oanvändbar (0,1 eller lägre), så det fanns inget att jämföra mot.",
    "health.cop_reason_observed_cop": "Den uppmätta verkningsgraden låg utanför rimligt intervall.",
    "health.cop_reason_span_open": "Väntar på att mätarens intervall ska stängas.",
    "health.cop_reason_unaligned_meters": "Värme- och effektmätarna lästes inte av vid samma tidpunkter.",
    "health.cop_reason_counter_reset": "Värmemängdsmätarens räkneverk nollställdes.",
    "health.cop_reason_counter_rollover": "Värmemängdsmätarens räkneverk slog runt.",
    "health.cop_reason_counter_resolution": "Värmemängdsmätarens räkneverk är för grovt för intervallet.",
    "health.cop_reason_span_too_long": "Mätarens intervall blev för långt för att användas.",
    "health.metric_heat_loss": "Hur snabbt huset förlorar värme, i watt per grads skillnad mellan inne och ute. Högre är ett otätare hus; utan mätningar är det inställningarnas uppskattning.",
    "health.metric_solar": "Hur mycket av solens värme fönstren släpper in, mot inställningarna. Över 1 släpper in mer; utan mätningar är det inställningarnas värde.",
    "health.metric_lower": "Nedre våningens värmeförlust som andel av husets samlade uppskattning för den: inställningarnas värde med hela husets inlärda korrigering. Över 100 % förlorar mer; utan mätningar är det 100 %.",
    "health.metric_tank": "Hur snabbt varmvattentanken svalnar när pumpen står still, i °C per timme. Lägre är bättre isolerat; utan mätningar är det värdet från inställningarna.",
    "health.metric_cop": "Om värmepumpen fortfarande ger lika mycket värme per kWh som förut. Ett streck betyder att den inte bevakas än.",
    "health.metric_gains": "Värme från människor, matlagning och apparater per timme, i kW, som planen räknar som gratis uppvärmning. Högre staplar är mer gratis värme; utan mätningar räknar planen med inställningens fasta internvärme.",
    "health.debug_title": "Felsökningsinsamling",
    "health.debug_off": "Av. När en felrapport ber om det spelar Starta in en vecka av cykler i diagnostikfilen.",
    "health.debug_active": "Samlar in: {rows} poster hittills, ungefär {days} dagar kvar.",
    "health.debug_final": "Klar med {rows} poster. Ladda ner diagnostik för att behålla dem.",
    "health.debug_confirm": "En ny start kastar den avslutade insamlingen. Ladda ner diagnostik först för att behålla den och tryck sedan Starta igen.",
    "health.act_debug_start": "Starta",
    "advisor.heading": "Givare som skulle skärpa modellen",
    "advisor.empty":
      "Alla valfria temperaturgivare på denna anläggning är redan konfigurerade.",
    "advisor.estimated": "uppskattat",
    "advisor.basis_history": "Uppskattning från en återuppspelning driven av anläggningens uppmätta effektuttag.",
    "advisor.basis_config": "Uppskattning från en återuppspelning driven av konfigurerade standardvärden — inget uppmätt effektuttag ännu.",
    "advisor.spread_note":
      "Hur långt isär modellens egna temperaturprognoser kan sitta tills "
      + "denna givare låser dem.",
    "advisor.unpriced_heading": "Prissätts inte av denna uppskattning",
    "advisor.reason_weather_backed":
      "Utetemperaturen kommer redan från väderentiteten; denna uppskattning "
      + "kan inte prissätta en lokal givares extra träffsäkerhet.",
    "advisor.reason_state_estimate":
      "Matar en tillståndsuppskattning, inte en inlärd modellparameter.",
    "advisor.reason_no_clamped_parameter":
      "Dess lärande anpassar storheter denna uppskattning saknar mätband för.",
    "advisor.act_hint":
      "Välj en givare för att tilldela den på anläggningssidan.",
    "advisor.inbox_heading": "Värt att göra",
    "advisor.inbox_empty":
      "Inget att göra: planen är redan så billig som dina inställningar tillåter.",
    "advisor.optin_heading": "Fler råd, när de slås på",
    "advisor.value_month": "≈ {value} {currency}/månad",
    "advisor.no_value": "ingen uppskattning",
    "advisor.waiting": "Lär sig fortfarande: {reason}",
    "advisor.unavailable": "Rådet är inte tillgängligt just nu",
    "advisor.gap_title": "Lägg till en {label}-givare",
    "advisor.gap_detail": "Modellen prissätter den saknade givaren.",
    "advisor.act_assign": "Tilldela givare",
    "advisor.dhw_title": "Varmvattenbörvärde {from} → {to} °C",
    "advisor.dhw_detail": "Billigaste börvärdet som ändå täcker ditt tyngsta uttag.",
    "advisor.valve_title": "Ventilmål {to} °C",
    "advisor.valve_detail": "Nu {from} °C. {reason}",
    "advisor.act_apply": "Verkställ",
    "advisor.act_settings": "Öppna inställningar",
    "advisor.degree_title": "Att hålla huset en grad svalare är billigare",
    "advisor.degree_detail": "Att hålla det en grad varmare kostar {up} {currency}/månad mer (ett {days}-dagarsmedel).",
    "advisor.degree_unsettled":
      "Visas inte än: de senaste {days} dagarna prissattes en grad svalare och en grad varmare inte i den ordning uppvärmning gör.",
    "advisor.act_degree": "Prova i what-if",
    "advisor.optin_degree": "Pris på en grad",
    "advisor.applied": "Ventilmålet satt till {to} °C.",
    "advisor.applied_setpoint": "Varmvattenbörvärdet satt till {to} °C.",
    "advisor.apply_failed": "Kunde inte verkställa: {error}",
    "advisor.refit_title": "Starta om värmeförlustmodellen på {to} (nu {from})",
    "advisor.refit_detail":
      "Omanpassad från {days} lugna dagar ({pairs} intervall) sedan senaste boost eller återställning; osäkerhet ungefär ±{band} %. Ingenting ändras förrän du godtar.",
    "advisor.refit_wait_title": "Omanpassning av värmeförlusten väntar",
    "advisor.refit_wait_detail":
      "Prognoserna driver. En omanpassning kräver {need} lugna dagar med underlag; {days} hittills.",
    "advisor.restore_title": "Återställ modellen från {when}",
    "advisor.restore_detail": "Senaste kända bra inlärda läge, taget innan driften började.",
    "advisor.act_adopt": "Godta omanpassning",
    "advisor.act_restore": "Återställ",
    "advisor.restarted": "Den inlärda modellen startades om.",
    "advisor.optin_wood": "Vedpannans timing",
    "advisor.optin_fuse": "Huvudsäkring",
    "advisor.optin_frequency": "Kompressorfrekvens",
    "advisor.optin_sensor_off": "slå sedan på dess sensor i entitetsinställningarna: den är avstängd från början",
    "advisor.step_tuning": "Konfigurera → Besparing, elnät och sol → Besparing kontra komfort",
    "advisor.step_building": "Konfigurera → Värmesystem och byggnad → Värmesystem och värmelagring",
    "advisor.step_grid": "Konfigurera → Besparing, elnät och sol → Elnätstariffer och säkringsskydd → Effekttariff, sedan Besparing, elnät och sol → Elnätstariffer och säkringsskydd → Säkring och effekttak",
    "advisor.step_metering": "Konfigurera → Givare och värmepump → Effekt- och solgivare",
    "advisor.feedback_title": "Lägg till en givare för värmepumpens effekt, energi, frekvens eller flöde",
    "advisor.feedback_detail":
      "Utan en kan planeraren inte se vad pumpen faktiskt drar, och ingen pålitlig uppskattning finns utan den. En räcker: {list}.",
    "advisor.feedback_power": "effekt",
    "advisor.feedback_energy": "energi",
    "advisor.feedback_frequency": "kompressorfrekvens",
    "advisor.feedback_flow": "vattenmassflöde",
    "advisor.act_dismiss": "Avfärda",
    "setup.assistant_title": "AI-installationsassistent",
    "setup.assistant_disclaimer": "Förslag kan vara felaktiga. Du granskar varje ändring på inställningssidan innan något sparas. Vid kopiera och klistra in lämnar endast det anonymiserade konfigurationstextunderlaget Home Assistant till den assistent du klistrar in det i; komfort- och varmvattentemperaturer föreslås aldrig.",
    "setup.assistant_btn_export": "Visa vad som skickas",
    "setup.assistant_answer_ph": "Klistra in assistentens hpo-suggest/1 JSON-svar här...",
    "setup.assistant_btn_validate": "Validera",
    "setup.assistant_btn_apply": "Använd",
    "setup.assistant_stage_hint": "Använd förbereder förslaget i 5 minuter och öppnar Integrationsinställningar — tryck på Konfigurera för att granska och spara. Engångsbruk; ett förslag som inte öppnas inom 5 minuter eller öppnas någon annanstans måste användas igen.",
    "setup.assistant_col_setting": "Inställning",
    "setup.assistant_col_current": "Nuvarande",
    "setup.assistant_col_proposed": "Föreslaget",
    "setup.assistant_col_reason": "Motivering",
    "setup.assistant_refused_head": "Avvisade",
    "setup.assistant_unchanged_head": "Redan som föreslaget",
    "setup.assistant_empty": "Inga ändringar att tillämpa.",
    "setup.assistant_applied": "Förslag förberett i 5 minuter. Öppnar inställningar — tryck på Konfigurera för att granska och spara.",
    "setup.assistant_err": "Kunde inte köra assistentåtgärden: {err}",
    "savings.col_month": "Månad",
    "savings.col_baseline": "Referens",
    "savings.col_actual": "Faktisk",
    "savings.col_savings": "Sparande",
    "savings.col_pct": "%",
    "savings.estimated": "uppskattat",
    "savings.old_basis": "gammalt underlag",
    "savings.below_meter_floor": "inget sparande anges",
    "savings.wood_not_counted": "ved ej räknad",
    "savings.meter_floor_note": "Inget sparande anges för en månad vars referens använde under hälften av den energi mätaren registrerade: en så låg referens är ett fel, inte ett sparande.",
    "savings.wood_note": "Sparandet inkluderar värme från ved. Vedens kostnad räknas inte: dess pris eller givarna som uppskattar den saknas.",
    "savings.wood_estimated": "Sparandet drar av en uppskattad vedkostnad.",
    "savings.hybrid_not_counted": "extrakälla ej räknad",
    "savings.hybrid_note": "Sparandet inkluderar värme från den extra värmekällan. Dess kostnad räknas inte: priset eller intervallets modellerade värme saknas.",
    "savings.hybrid_estimated": "Sparandet drar av den extra värmekällans bränslekostnad.",
    "savings.empty": "Inga avräknade sparandemånader ännu.",
    "receipt.closed": "{month} \u00b7 avslutad",
    "receipt.saved": "Sparade {amount} {unit} ({pct}) mot en vanlig termostat",
    "receipt.col_line": "Post",
    "receipt.col_basis": "Underlag",
    "receipt.col_cost": "Kostnad",
    "receipt.line_spot": "Spotenergi",
    "receipt.line_grid_fee": "Elnätets energiavgift",
    "receipt.line_capacity": "Effektavgift",
    "receipt.line_immersion": "Elpatron",
    "receipt.line_dhw_booster": "Varmvattnets elpatron",
    "receipt.line_backup_heater": "Reservvärme",
    "receipt.line_wear": "Kompressorslitage",
    "receipt.total": "Totalt",
    "receipt.not_priced": "ej prissatt",
    "receipt.peak": "topp {kw} kW",
    "receipt.starts": "{n} starter",
    "receipt.covers": "Omfattar {lines}. Sparandet jämför bara spotpriset och nätavgiften per kWh.",
    "receipt.by_reason": "Vart pengarna gick",
    "replay.title": "I går: planen mot verkligheten",
    "replay.promised": "Utlovat av planen kl. {time}",
    "replay.measured": "Uppmätt",
    "replay.indoor": "Inomhustemperatur",
    "replay.cost": "Kostnad",
    "replay.cost_unit": "{unit}, ackumulerat",
    "replay.summary_temp": "Inomhus låg i snitt {dev} \u00b0C från löftet.",
    "replay.summary_cost": "Det kostade {measured} {unit} mot utlovade {promised} {unit}.",
    "replay.no_meter": "Ingen effektmätare, så kostnaden mättes inte.",
    "header.close": "Stäng",

    "series.price": "Elpris",
    "series.dhw_slots": "Varmvattenberedning",
    "series.space_slots": "Uppvärmning",
    "series.actioned": "Utförd effekt",
    "series.quiet_silent": "Tyst fönster",
    "series.quiet_off": "Av-fönster",
    "tooltip.actioned": "Utfört",
    "series.outdoor": "Utetemperatur",
    "series.dhw_temp": "Varmvattentankens temperatur",
    "series.house_temp": "Innetemperatur",
    "series.solar": "Solinstrålning",
    "series.heat_space": "Värmepris, uppvärmning",
    "series.heat_dhw": "Värmepris, varmvatten",
    "series.heat_source": "Värmepris, extern källa",
    "series.heat_note": "Elpris ÷ planerad COP vid stegets början, före dellastförluster.",
    "series.heat_source_note": "Externa värmekällans kostnad per producerad kWh värme.",
    "series.heat_unit": "/kWh värme",
    "wood.alert":
      "Vedeldning är billigare än minst en återstående värmepumpstimme.",
    "away.toggle": "Borta",
    "away.return": "Hemkomst",
    "away.status_presence": "Borta (närvaro)",
    "boost.dhw": "Varmvattenboost",
    "boost.space": "Värmeboost",
    "boost.pill": "{hours} h",
    "boost.start_dhw": "Boosta varmvattnet i {hours} timmar",
    "boost.start_space": "Boosta värmen i {hours} timmar",
    "boost.starting": "Startar…",
    "boost.left": "{left} kvar · till {time}",
    "boost.ending": "Avslutas…",
    "boost.running": "Pågår",
    "boost.extend": "+1 h",
    "boost.stop": "Stoppa",
    "boost.blocked_dhw": "Varmvattnet är blockerat; en boost häver blockeringen",
    "boost.blocked_space": "Rumsvärmen är blockerad; en boost häver blockeringen",
    "boost.mode_on": "Boostläget är på för hela planen",
    "boost.block": "Blockera",
    "boost.block_sub": "Värme, kyla och varmvatten",
    "boost.block_sub_nodhw": "Värme och kyla",
    "boost.start_block": "Blockera i {hours} timmar",
    "boost.free_dhw": "Varmvattnet är inte blockerat",
    "boost.free_space": "Värmen är inte blockerad",
    "boost.held": "Hålls av: {reason}",
    "boost.cooling_continues": "Kylan fortsätter: ingen tilloppsbrytare är konfigurerad",
    "boost.no_entry": "Kortet kan inte avgöra vilken värmepump det hör till, så ingen boost skickades; ladda om sidan och försök igen",
    "setup.tanks": "Tankar",
    "setup.tank_dhw": "Varmvattentank",
    "setup.tank_wood": "Vedtank",
    "series.upper_floor": "Övre plan",
    "series.lower_floor": "Nedre plan",
    "series.lower_floor_modelled": "Nedre plan (modellerad)",
    "legend.multi_trace_title":
      "{label} ({unit}) — ritas också: {names}. " +
      "Håll pekaren över diagrammet för att läsa varje kurva.",
    "series.dhw_band": "Varmvatten, förväntat fel",
    "series.dhw_band_note":
      "Streckat: modellens förväntade fel, som växer längre fram i " +
      "tiden. Visas först när det finns tillräckligt med historik.",
    "series.dhw_band_note_floored":
      "Streckat: modellens förväntade fel, som växer längre fram i " +
      "tiden. Inne i ett behovsfönster ligger undre kanten på fönstrets minimum. " +
      "Visas först när det finns tillräckligt med historik.",

    "plan.now": "nu",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "Ingen rumsuppvärmning i pumpens nuvarande driftläge: hustemperaturen är planens löfte, inte vad pumpen utför.",
    "plan.estimated_prices": "uppskattade priser",
    "plan.zoom_out": "Zooma ut",
    "plan.zoom_in": "Zooma in",
    "plan.show_whole_plan": "Visa hela planen",
    "plan.history_loading": "Läser in historik…",
    "plan.history_unavailable":
      "Ingen sparad historik för dessa sensorer — inspelaren kan vara " +
      "avstängd, eller sparades det förflutna aldrig.",
    "plan.price_estimated": "Priset är uppskattat, ännu inte publicerat",
    "plan.shared_step_tooltip":
      "Delat steg: pumpen växlar mellan kretsarna — varmvatten först. " +
      "Sammanlagt håller sig {kw} kW under pumpens maxeffekt.",
    "plan.shared_band_title":
      "Uppvärmning och varmvatten delar de här kvartarna: pumpen växlar " +
      "mellan kretsarna inom varje steg, varmvatten först. Deras " +
      "sammanlagda effekt överstiger aldrig värmepumpens maxeffekt — " +
      "tiden delas, inget dubbelbokas.",

    "reasons.comfort_floor": "Håller minimitemperaturen",
    "reasons.room_floor": "Lyfter golvet för ett rum under sin måltemperatur",
    "reasons.cheap_price": "Billigaste timmarna",
    "reasons.preheat_weather": "Förvärmer inför kallare väder",
    "reasons.scheduled": "Håller huset på önskad temperatur",
    "reasons.terminal_value": "Lämnar huset varmt bortom horisonten",
    "reasons.solar_surplus": "Använder solöverskott",
    "reasons.dhw_window": "Laddar tanken inom ett varmvattenfönster",
    "reasons.dhw_ready": "Gör tanken redo inför ett behovsfönster",
    "reasons.dhw_preheat": "Laddar tanken utanför varmvattenfönstren",
    "reasons.legionella": "Legionellaskyddscykel",
    "reasons.manual_plan": "Du har schemalagt detta",
    "reasons.pump_mode":
      "Pausat av värmepumpens driftläge (ställs på aggregatet)",
    "reasons.pump_mode_dhw":
      "Inget varmvatten: värmepumpens driftläge -- som ställs på " +
      "aggregatet -- kan inte värma vatten (endast värme eller kylning). " +
      "Ställ om aggregatet till ett läge som inkluderar varmvatten.",
    "reasons.pump_mode_space":
      "Ingen värme: värmepumpens driftläge -- som ställs på aggregatet " +
      "-- kan inte värma huset (endast varmvatten eller kylning). Ställ " +
      "om aggregatet till ett värmeläge.",
    "reasons.idle": "Värmer inte",
    "reasons.boost": "En boost som du slog på",
    "reasons.block": "En blockering som du slog på",
    "reasons.comfort_mode": "Komfortläge som du valde",
    "reasons.system_identification": "Mäter huset (stegsvarstest)",
    "reasons.untagged": "Inget planerat steg att knyta det till",
    "why.space_off": "Husvärmen av",
    "why.dhw_off": "Varmvattnet av",
    "why.both_off": "Husvärmen och varmvattnet av",
    "why.likely": "Troligen för att:",
    "why.because": "Därför att:",
    "why.sub_other": "den andra kanalen har kapaciteten",
    "why.sub_fuse": "säkringen begränsar värmen",
    "why.sub_solar": "planen väntar på sol",
    "why.sub_dearer": "denna timme är dyrare än de timmar planen använder",
    "why.sub_coasting": "temperaturen ligger över golvet, så planen går på sparad värme",
    "why.price_rank":
      "{price} {unit} hör till de dyraste {pct} % av planen " +
      "(billigast {min})",
    "why.coast_space": "huset lever på värme som lagrades {from}\u2013{to}",
    "why.coast_dhw": "tanken värmdes {from}\u2013{to}",
    "why.next_space": "nästa värmekörning är {time} för {price} {unit}",
    "why.next_dhw": "nästa varmvattenkörning är {time} för {price} {unit}",
    "why.tank_above":
      "tanken håller {temp} \u00b0C, över varmvattenminimum {min} \u00b0C",
    "why.solar_ahead":
      "ett solöverskott på upp till {kw} kW väntas från {time}",

    "slots.lane_dhw": "Varmvatten",
    "slots.lane_space": "Värme",
    "slots.lane_wood": "Ved",
    "menu.remove_slot_dhw": "Ta bort det här varmvattenpasset",
    "menu.remove_slot_space": "Ta bort det här värmepasset",
    "menu.add_slot_dhw": "Lägg till ett varmvattenpass här",
    "menu.add_slot_space": "Lägg till ett värmepass här",
    "menu.remove_slot_at_dhw": "Ta bort varmvattenpasset {start}–{end}",
    "menu.remove_slot_at_space": "Ta bort värmepasset {start}–{end}",
    "slots.no_plan_to_pin": "Ingen plan att låsa ännu.",
    "slots.applying": "Tillämpar…",
    "slots.until_suffix": " till {expiry}",
    "slots.pinned_result":
      "Låst{until}. De här passen behålls så länge det inte tar huset " +
      "eller tanken under sina gränser.",
    "slots.clearing": "Rensar…",
    "slots.back_to_auto_result": "Tillbaka till automatisk planering.",
    "slots.released_one": "{n} plansteg släpptes för att skydda huset eller tanken.",
    "slots.released_other": "{n} plansteg släpptes för att skydda huset eller tanken.",
    "slots.pinned_status": "Dina pass är låsta{until}.",

    "whatif.todays_slots": "Dagens pass",
    "whatif.slots_hint":
      "Dra ett pass längs sin bana längst ner i diagrammet för att " +
      "flytta det, dra i endera kanten för att ändra längden, eller " +
      "högerklicka på en bana för att lägga till och ta bort pass. Att " +
      "tillämpa låser dem de kommande {hours} timmarna.",
    "whatif.zoom_limit_hint":
      "Inzoomad — redigeringen stannar vid den synliga kanten. Dra ett " +
      "pass mot kanten för att panorera, eller {button}.",
    "whatif.show_whole_plan_button": "visa hela planen",
    "whatif.apply_plan": "Tillämpa denna plan",
    "whatif.undo_changes": "Ångra mina ändringar",
    "whatif.back_to_auto": "Tillbaka till automatik",
    "whatif.usual_schedule": "Mitt vanliga schema",
    "whatif.schedule_hint":
      "Det här är de återkommande tider optimeraren planerar efter varje " +
      "dag, inte bara i dag.",
    "whatif.heating_hours": "Värmetider",
    "whatif.day_from": "Dag från",
    "whatif.day_start_aria": "Värmedagen börjar",
    "whatif.day_to": "till",
    "whatif.day_end_aria": "Värmedagen slutar",
    "whatif.setback_hint": "Utanför dessa tider gäller nattsänkningen.",
    "whatif.dhw_windows": "Varmvattenfönster",
    "whatif.window_start_aria": "Fönster {n} start",
    "whatif.window_end_aria": "Fönster {n} slut",
    "whatif.remove": "Ta bort",
    "whatif.remove_window_aria": "Ta bort fönster {n}",
    "whatif.window_days_aria": "Fönster {n} dagar",
    "whatif.days_daily": "Alla dagar",
    "whatif.days_weekdays": "Vardagar",
    "whatif.days_weekend": "Helg",
    "whatif.days_monday": "måndag",
    "whatif.days_tuesday": "tisdag",
    "whatif.days_wednesday": "onsdag",
    "whatif.days_thursday": "torsdag",
    "whatif.days_friday": "fredag",
    "whatif.days_saturday": "lördag",
    "whatif.days_sunday": "söndag",
    "whatif.no_windows_hint": "Inga fönster: optimeraren planerar varmvatten utifrån ditt inlärda användningsmönster, eller håller det redo dygnet runt om varmvattenschemat är avstängt.",
    "whatif.add_window": "+ Lägg till fönster",
    "whatif.quiet_windows": "Tysta fönster",
    "whatif.quiet_hint":
      "Tyst begränsar kompressorn de timmarna. Av betyder att planen " +
      "inte lägger någon rumsuppvärmning eller något varmvatten i " +
      "fönstret — ingenting extra skrivs.",
    "whatif.quiet_action_silent": "Tyst",
    "whatif.quiet_action_off": "Av",
    "whatif.quiet_action_aria": "Fönster {n} åtgärd",
    "whatif.quiet_not_enforced": "verkställs inte",
    "whatif.quiet_frac": "Effekt som behålls i tyst läge",
    "whatif.quiet_frac_note": "Effektandelen är fortfarande 1.0, så tysta rader begränsar ingenting förrän du sänker den, om inte en effekt- eller frekvensmätning sätter gränsen.",
    "whatif.add_quiet": "+ Lägg till fönster",
    "whatif.no_quiet_hint": "Inga tysta eller av-fönster.",
    "whatif.wood": "Vedeldning",
    "whatif.wood_liters": "Liter",
    "whatif.add_wood_slot": "Lägg till ett vedpass",
    "whatif.simulate": "Simulera dessa pass",
    "whatif.save_schedule": "Spara som mitt schema",
    "whatif.reset": "Återställ",
    "whatif.idle_status":
      "Ändra en inställning för att se vad den skulle kosta. Att " +
      "simulera ändrar ingenting; att spara ersätter ditt konfigurerade " +
      "schema.",
    "whatif.temperatures": "Temperaturer",
    "whatif.temperatures_hint":
      "Hur varmt huset hålls under värmedagen, och hur svalt " +
      "varmvattentanken får bli inom ett behovsfönster. Båda prissätts " +
      "på samma sätt som schemat ovan.",
    "whatif.comfort_temp": "Komforttemperatur",
    "whatif.dhw_min": "Lägsta varmvatten",
    "whatif.dhw_min_aria": "Lägsta varmvattentemperatur",
    "whatif.cap_no_setpoint":
      "Begränsad till {t}&nbsp;°C, tillräckligt långt under varmvattnets " +
      "börvärde för att lämna tanken ett band att arbeta i.",
    "whatif.cap_with_setpoint":
      "Begränsad till {t}&nbsp;°C: ett band på {band}&nbsp;°C under " +
      "börvärdet {setpoint}&nbsp;°C, så att tanken har utrymme att " +
      "arbeta i i stället för att jaga sitt mål.",
    "whatif.clamped_warning":
      "Ditt sparade minimum på {a}&nbsp;°C ligger över den gränsen, så " +
      "reglaget visar {b}&nbsp;°C. Vid sparning lagras det lägre värdet.",
    "whatif.confirm_overwrite": "Bekräfta: skriv över mitt schema",
    "whatif.confirm_hint":
      "Detta ersätter dina konfigurerade värmetider, varmvattenfönster " +
      "och temperaturer, och laddar om integrationen. Tryck igen för att " +
      "bekräfta.",
    "whatif.saving": "Sparar…",
    "whatif.saved_result":
      "Sparat. Optimeraren laddar om och kommer att planera efter det " +
      "nya schemat.",
    "whatif.simulating": "Räknar ut vad det skulle kosta…",
    "whatif.same_cost":
      "<b>Ungefär samma kostnad</b> som den nuvarande planen, {basis}.",
    "whatif.cheaper_per_month":
      '<b class="cheaper">{amount} mindre per månad</b> än den nuvarande ' +
      "planen, {basis}.",
    "whatif.dearer_per_month":
      '<b class="dearer">{amount} mer per månad</b> än den nuvarande ' +
      "planen, {basis}.",
    "whatif.basis_plans": "i fortvarighetstillstånd",
    "whatif.basis_schedule":
      "en uppskattning vid dygnets medelväder och medelpris som inte " +
      "räknar med optimerarens lastförflyttning",
    "whatif.min_room_temp": "Som kallast blir huset {t} °C",
    "whatif.min_dhw_temp": "Lägsta tanktemperatur: {t} °C",
    "whatif.compressor_starts_one": "{n} kompressorstart",
    "whatif.compressor_starts_other": "{n} kompressorstarter",
    "whatif.rate_limited":
      "<i>(föregående uppskattning; antalet simuleringar är begränsat)</i>",

    "stats.no_plan_to_compare": "Ingen plandata att jämföra med ännu.",
    "stats.cheaper": "billigare",
    "stats.dearer": "dyrare",
    "stats.the_same": "oförändrad",
    "stats.delta_detail":
      "{verdict} jämfört med den sparade planen ({planned} → " +
      "{edited}&nbsp;{currency}, uppskattat)",
    "stats.delta_detail_same":
      "{verdict} jämfört med den sparade planen ({planned} → " +
      "{edited}&nbsp;{currency}, uppskattat)",

    "time.tomorrow": "{time} i morgon",
    "time.on_weekday": "{time} på {weekday}",

    "setup.not_published":
      "Anläggningsbeskrivningen har inte publicerats ännu. Den visas " +
      "tillsammans med plansensorerna när integrationen har laddats.",
    "setup.editing_hint":
      "Dra en låda för att flytta den, dra i en port för att koppla ihop " +
      "två lådor, eller klicka på ett rör för att ta bort det. Endast en " +
      "ritning som motsvarar en layout som stöds kan sparas.",
    "setup.assign_hint":
      "Klicka på valfri sensor för att tilldela eller rensa den. En tom " +
      "plats är en sensor som anläggningen skulle kunna använda men " +
      "saknar; den visas med avsikt.",
    "setup.done_editing": "Klar med redigeringen",
    "setup.edit_layout": "Redigera layout",
    "setup.save_layout": "Spara layout",
    "setup.undo_layout": "Ångra",
    "setup.undo_layout_aria":
      "Ångra ändringarna och återgå till den layout som används, utan att " +
      "lämna redigeringsläget",
    "setup.tidy_layout": "Städa upp",
    "setup.tidy_layout_aria":
      "Ordna lådorna snyggt i sina kolumner igen",
    "setup.verdict_match": "Motsvarar {label}.",
    "setup.verdict_req": "{label} — {requirement}.",
    "setup.verdict_not_modelled":
      "{label} — känd men ännu inte modellerad, så den kan inte väljas.",
    "setup.verdict_needs": "{label} — kräver {requirement}.",
    "setup.verdict_cannot_store":
      "{label} — den nuvarande konfigurationen kan inte lagra denna layout.",
    "setup.no_catalog":
      "Ingen layoutkatalog har publicerats för det här systemet.",
    "setup.verdict_no_match":
      "Ingen layout som stöds stämmer. Närmast: {label}.",
    "setup.verdict_extra_edges": "Finns inte i den: {edges}.",
    "setup.verdict_missing_edges": "Saknas: {edges}.",
    "setup.saved_reloading": "Sparade {label}. Laddar om…",
    "setup.svg_aria": "Konfigurerad anläggning",
    "setup.pipe_remove_aria":
      "{label} — tryck Enter eller Delete för att ta bort anslutningen",
    "setup.box_move_aria":
      "{label} — piltangenterna flyttar den här rutan, Enter börjar en " +
      "anslutning till en annan ruta",
    "setup.box_connect_from_aria":
      "{label} — ansluter; tryck Enter på en annan ruta för att ansluta, " +
      "Escape avbryter",

    "places.heat_pump": "Värmepump",
    "places.buffer_tank": "Ackumulatortank",
    "places.mixing_valve": "Shuntventil",
    "places.upper_zone": "Övervåning",
    "places.lower_zone": "Nedervåning",
    "places.wood_tank": "Vedtank",
    "places.wood_valve": "Vedshunt",
    "places.dhw_tank": "Varmvattentank",
    "places.slab_shunt": "Golvshunt",

    "setup.box_hp_tank": "Värmepumpstank",
    "setup.box_buffer_tank": "Ackumulatortank",
    "setup.box_system_water": "Systemvatten",
    "setup.box_4way_valve": "4-vägs shuntventil",
    "setup.box_mixing_valve": "Shuntventil",
    "setup.box_outside": "Ute",
    "setup.box_heat_pump": "Värmepump",
    "setup.box_wood_tank": "Vedpannetank ({v} L)",
    "setup.wood_caption": "modelleras som värme in i värmepumpstanken",
    "setup.buffer_stores": "lagrar upp till {t} °C",
    "setup.buffer_too_small": "för liten för att lagra",
    "setup.no_valve_caption": "ingen shuntventil: leveransen stryps inte",
    "setup.box_dhw_tank": "Varmvattentank",
    "setup.dhw_combi_caption": "görs i ackumulatortanken (kombi)",
    "setup.dhw_coil_caption": "återfylls genom en slinga i vedtanken",
    "setup.dhw_coil_preheats": "förvärmer kallvattnet",
    "setup.dhw_coil_off": "slinga vald, inte modellerad",
    "setup.dhw_coil_off_why": "kräver layouten med två tankar",
    "setup.dhw_coil_none": "ingen varmvattenslinga",
    "setup.dhw_coil_none_why": "vedvärmen går bara till uppvärmning",
    "setup.box_upper_floor": "Övervåning",
    "setup.box_house": "Hus",
    "setup.box_lower_floor": "Nedervåning (platta)",
    "setup.box_lower_floor_radiators": "Nedervåning (radiatorer)",

    "setup.unavailable": "otillgänglig",
    "setup.source_weather": "väderprognos",
    "setup.not_configured": "inte konfigurerad",
    "setup.click_to_assign_title": "{label} — klicka för att tilldela",

    "setup.unset_count": "{n} valfria ingångar är inte angivna",
    "setup.unset_count_one": "1 valfri ingång är inte angiven",
    "setup.fold_show": "Visa de {n} oangivna ingångarna",
    "setup.fold_hide": "Dölj de {n} oangivna ingångarna",
    "setup.configure": "Konfigurera",
    "setup.configure_page": "Konfigurera: {page}",
    "setup.configure_dest":
      "Konfigurera öppnar integrationen under Inställningar → Enheter och " +
      "tjänster. Home Assistant har ingen länk direkt till en " +
      "alternativsida, så välj därifrån Konfigurera → {find} (eller motsvarande grupp) → sidan " +
      "som knappen namnger.",
    "setup.page_find_setting": "Hitta en inställning",
    "setup.type_outside": "uteluft",
    "setup.type_heat_source": "värmekälla",
    "setup.type_valve": "shuntventil",
    "setup.type_store": "värmelager",
    "setup.type_hot_water": "varmvattenlager",
    "setup.type_coil": "värmelager med varmvattenslinga",
    "setup.type_coil_off": "värmelager med en varmvattenslinga som inte modelleras",
    "setup.type_radiator": "radiatorkrets",
    "setup.type_slab": "golvvärmekrets i plattan",
    "setup.page_entities": "Givare och entiteter",
    "setup.page_entities_pump": "Värmepumps telemetri",
    "setup.page_building": "Värmesystem och värmelagring",
    "setup.page_hot_water_tank": "Varmvattentank och inlopp",

    "setup.picker_aria": "Entitet för {slot}",
    "setup.picker_none": "(inte konfigurerad)",
    "setup.assign": "Tilldela",
    "setup.cancel": "Avbryt",
    "setup.picker_count": "{n} matchande {domains}-entiteter.",
    "setup.picker_filter_placeholder": "Skriv för att filtrera listan…",
    "setup.picker_filter_aria": "Filtrera entiteter för {slot}",
    "setup.picker_showing": "Visar {n} av {total} — skriv för att filtrera.",
    "setup.picker_no_match": "Inget matchar \"{q}\".",
    "setup.picker_missing": "inte tillgänglig just nu",
    "setup.confirm_clear": "Bekräfta: rensa sensorn",
    "setup.confirm_clear_hint":
      "Detta tar bort {entity} från \"{label}\" och laddar om integrationen. " +
      "Tryck Tilldela igen för att bekräfta.",
    "setup.assigned_reloading": "Tilldelade {entity}. Laddar om…",
    "setup.cleared_reloading": "Rensat. Laddar om…",
    "setup.manual_setpoint": "Manuellt börvärde (°C)",
    "setup.manual_setpoint_aria": "Manuellt ventilbörvärde i grader Celsius",
    "setup.manual_setpoint_hint":
      "Används när ingen målgivare är vald. 0 använder toppen av komfortintervallet.",
    "setup.setpoint_reloading": "Börvärde {n} °C. Laddar om…",

    "errors.not_connected": "Inte ansluten till Home Assistant.",
    "errors.invalid_window_time": "Fönstret \"{window}\" är inte en giltig tid.",
    "errors.day_start_equals_end":
      "Värmedagen börjar och slutar vid samma timme, vilket inte skulle " +
      "lämna någon komfortperiod alls.",
    "errors.could_not_apply": "Kunde inte tillämpa: {err}",
    "errors.could_not_clear": "Kunde inte rensa: {err}",
    "errors.could_not_save": "Kunde inte spara: {err}",
    "errors.could_not_simulate": "Kunde inte simulera: {err}",
    "errors.no_answer": "Inget svar från optimeraren.",
    "errors.could_not_save_layout": "Kunde inte spara layouten: {err}",
    "errors.could_not_assign": "Kunde inte tilldela: {err}",
    "errors.diag_space": "Uppvärmning",
    "errors.diag_dhw": "Varmvatten",
    "errors.no_plan_data": "Ingen plandata tillgänglig ännu.",
    "errors.diag_not_found":
      "{label}: ingen entitet hittades. Letade efter <code>{id}</code>. " +
      "Kontrollera entitets-id:t under Utvecklarverktyg &gt; Tillstånd " +
      "och ange <code>{kind}_entity</code> i kortets konfiguration.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> är {state}.",
    "errors.diag_no_forecast":
      "{label}: <code>{id}</code> har inget forecast-attribut ännu. Det " +
      "visas efter den första optimeringskörningen.",
    "errors.diag_empty_forecast":
      "{label}: <code>{id}</code> publicerade en tom prognos.",
    "errors.diag_out_of_window":
      "{label}: <code>{id}</code> har {n} punkter, men ingen faller inom " +
      "det valda fönstret.",

    "errors.cfg_not_object":
      "heatpump-optimizer-card: konfigurationen måste vara ett objekt",
    "errors.cfg_space_entity":
      "heatpump-optimizer-card: 'space_entity' måste vara en " +
      "entitets-id-sträng",
    "errors.cfg_dhw_entity":
      "heatpump-optimizer-card: 'dhw_entity' måste vara en " +
      "entitets-id-sträng",
    "errors.cfg_solar_entity":
      "heatpump-optimizer-card: 'solar_entity' måste vara en " +
      "entitets-id-sträng",
    "errors.cfg_what_if":
      "heatpump-optimizer-card: 'what_if' måste vara true eller false",
    "errors.cfg_hours":
      "heatpump-optimizer-card: 'hours' måste vara ett tal mellan 1 och 168",
    "errors.cfg_title":
      "heatpump-optimizer-card: 'title' måste vara en sträng",
    "errors.cfg_series":
      "heatpump-optimizer-card: 'series' måste vara en mappning",
    "errors.cfg_series_unknown":
      "heatpump-optimizer-card: okänd serie '{k}' i 'series'",
    "errors.cfg_series_visibility":
      "heatpump-optimizer-card: synligheten för serien '{k}' måste vara " +
      "true eller false",
    "errors.cfg_show_stats":
      "heatpump-optimizer-card: 'show_stats' måste vara true eller false",
    "errors.cfg_show_boost":
      "heatpump-optimizer-card: 'show_boost' måste vara true eller false",

    "headline.savings": "Beräknad besparing",
    "headline.savings_title":
      "Uppskattad besparing för nuvarande plan jämfört med ooptimerad drift.",
    "headline.savings_caveat": "jämfört med ooptimerad drift",
    "headline.score": "Optimeringsbetyg",
    "headline.score_title":
      "Hur väl hela anläggningen är inställd och fungerar, 0–100.",
    "headline.score_click_hint": "Klicka för att se vad betyget består av.",
    "score.part_overall": "Genomsnittet av värmepumpens och körningens betyg, de som har underlag. Husets betyg visas men ingår inte i genomsnittet. Intet eget betyg.",
    "score.part_envelope":
      "Huset: klimatskalets värmeförlust i W/K, korrigerad för " +
      "värmetröghet, mot det typiska för den inställda hustypen och " +
      "byggperioden. 50 är typiskt för den typen och perioden; över är " +
      "tätare, under läckigare. Aldrig 0 — det betyder bara inget underlag.",
    "score.part_machine":
      "Värmepumpen: uppmätt COP — levererad värme per kWh el, från en " +
      "värmemätare genom en effektmätare, ingen av dem en uppskattning — i " +
      "varje utomhusband om 3 °C, mot pumpens egen historik i det bandet. " +
      "100 är som historiken; varje poäng under är ett bestående " +
      "COP-underskott (se COP-hälsodiagnostiken). Ett band bevakas när det " +
      "har 20 prov; inget betyg ännu betyder att inget band har det — inte " +
      "noll. Utan uppmätt värme finns inget betyg alls.",
    "score.part_operation":
      "Körningen: om planen köper på de billiga timmarna. Varje dags " +
      "energi prissätts mot dagens platta medelspotpris — 20 % under platt " +
      "ger 100, på eller över platt ger 0 — och betyget är ett medel av de " +
      "senaste dagarna. Inget betyg betyder att ingen dag med pris bedömts ännu — inte noll.",
    "score.no_evidence": "Inget underlag ännu — inte noll.",
    "score.reason_no_house_model":
      "Ingen husmodell: värmetröghet eller värmeförlust saknas i inställningarna.",
    "score.reason_heat_loss_learning": "Lär sig fortfarande husets värmeförlust.",
    "score.reason_heat_loss_refit_disagrees":
      "Den inlärda värmeförlusten stämmer inte med de senaste dagarna; en omanpassning erbjuds.",
    "score.reason_cop_watch_learning": "Ännu för lite COP-data för att bevaka värmepumpen.",
    "score.reason_cop_unmeasurable": "COP går inte att mäta i den här installationen, så värmepumpen betygsätts inte: det krävs en värmemängdsmätare eller värmeeffektmätare som omfattar värmekretsen och en effektmätare, ingen av dem en uppskattning.",
    "score.reason_no_scored_day": "Väntar på den första bedömda dagen.",
    "score.reason_free_price_reset":
      "Nollställd efter en rad dagar med gratis el; väntar på en dag med pris.",
    "score.reason_first_scored_day": "Väntar på den första bedömda dagen.",
    "score.label_envelope": "Huset",
    "score.driver_loss_vs_typical": "inställd värmeförlust mot typisk för typ och period",
    "score.driver_learned_heat_loss": "inlärd värmeförlust mot inställd",
    "score.driver_thermal_mass": "korrigering för värmetröghet",
    "score.driver_typical": "typiskt för sin typ och period",
    "score.driver_cop_shortfall": "COP under sin egen historik",
    "score.driver_cheap_hours": "energi köpt under dagens medelpris",
    "score.driver_dear_hours": "energi köpt över dagens medelpris",
    "score.driver_earlier_days": "dagar bedömda innan dessa drivare sparades",
    "score.driver_typical_machine": "som sin egen COP-historik",
    "score.driver_typical_operation": "köpt till dagens platta medelpris",
    "score.evidence_bands": "prov per utomhusband, {required} krävs: {bands}",
    "score.evidence_band": "{lo} till {hi} °C: {n} prov",
    "score.evidence_band_dhw": "{lo} till {hi} °C varmvatten: {n} prov",
    "score.evidence_empty": "inga COP-prov ännu",
    "score.evidence_frozen": "{n} avvisade medan inlärningen var fryst",
    "score.label_machine": "Värmepumpen",
    "score.label_operation": "Körningen",
    "headline.savings_pct": "({pct} %)",
    "fold.narrative_title": "Planen per skäl",
    "fold.narrative_total": "{kwh} kWh · {cost} totalt",
    "fold.hint": "Klicka för att visa eller dölja detaljerna.",
    "whynow.title": "Varför nu",
    "whynow.metric":
      "Skälen som väger på den här timmens plan. Varje rad är ett skäl: pilen visar om det driver värmepumpen att gå eller vila, och procenten är dess andel av den totala påverkan den här timmen. Hög andel betyder att skälet driver hårdast; planen väger hela dygnets timmar mot varandra, så värmepumpen kan ändå göra tvärtom den här timmen. Ingen data betyder att optimeraren ännu inte har någon plan för timmen, till exempel före första beräkningen eller när prisprognosen saknas.",
    "whynow.no_data": "Ingen data",
    "whynow.all_neutral": "Ingen påverkan nu från något skäl.",
    "whynow.dir_run": "driver mot drift",
    "whynow.dir_idle": "driver mot vila",
    "whynow.dir_neutral": "ingen påverkan nu",
    "whynow.weight": "{sign}{w} %",
    "whynow.driver_price_rank": "Prisrang",
    "whynow.explain_price_rank":
      "Hur billig luckan är mot resten av planen: den billigaste luckan driver helt mot drift, den dyraste mot vila.",
    "whynow.driver_comfort_floor": "Komfortgolv",
    "whynow.explain_comfort_floor":
      "Hur långt rummet ligger från mitten av sitt komfortintervall, ovanför komfortgolvet: under mitten driver mot drift, över mot vila.",
    "whynow.driver_room_lift": "Rumslyft",
    "whynow.explain_room_lift":
      "Hur mycket ett rum under sin måltemperatur lyfter komfortgolvet i luckan; det driver bara mot drift.",
    "whynow.driver_mold_guard": "Mögelskydd",
    "whynow.explain_mold_guard":
      "Hur mycket mögelskyddet lyfter den lägsta tillåtna temperaturen över komfortminimum i luckan; det driver bara mot drift.",
    "whynow.driver_away": "Bortaläge",
    "whynow.explain_away":
      "Hur mycket bortaläget eller helgschemat sänker den lägsta tillåtna temperaturen; det driver bara mot vila.",
    "whynow.driver_forecast": "Prognos",
    "whynow.explain_forecast":
      "Luckans väder mot de kommande 8 timmarna: kallare, blåsigare eller blötare framöver driver mot drift nu, mer sol framöver mot vila.",
    // The tile row and the header's status pill (R9-UI-3, #1791).
    "tiles.price_now": "Pris nu",
    "tiles.planned": "Planerad uppvärmning",
    "tiles.planned_title":
      "El som den aktuella planen använder för uppvärmning under sin horisont.",
    "tiles.cost": "Plankostnad",
    "tiles.cost_title":
      "Vad den aktuella planens el kostar under sin horisont.",
    "tiles.indoor": "Inomhus",
    "status.heating_space": "Värmer huset",
    "status.heating_dhw": "Värmer varmvatten",
    "status.heating_both": "Värmer hus+varmvatten",
    "status.external_heat": "Extern värme upptäckt",
    "status.external_heat_title":
      "Något annat än värmepumpen värmer tankarna. Planerad uppvärmning " +
      "hålls tillbaka så länge de håller sig tillräckligt varma.",
    "status.idle": "Vilar",
    "status.stale": "Planen är gammal",
    "status.stale_title":
      "Ingen ny plan på mer än {minutes} min. I läget auto och ekonomi går " +
      "pumpen på sin egen kurva tills en beräkning lyckas.",
    "status.fallback": "Reserv: pumpens egen kurva",
    "status.fallback_title":
      "Integrationen har ingen plan än, så pumpen går på sin egen kurva.",
    "status.manual": "Manuell plan till {time}",
    "status.manual_open": "Manuell plan",

    "slots.slot_aria":
      "{lane} {start}–{end}. Tryck Enter för åtgärder, Delete för att " +
      "ta bort.",
    "slots.lane_aria": "Raden {lane}. Tryck Enter för att lägga till ett pass.",
    "slots.group_aria":
      "{lane} {times}. Tryck Enter eller Delete för att välja ett pass.",

    "editor.title": "Rubrik",
    "editor.space_entity": "Sensor för uppvärmningsplan",
    "editor.dhw_entity": "Sensor för varmvattenplan",
    "editor.solar_entity": "Sensor för solinstrålning",
    "editor.hours": "Timmar att visa",
    "editor.what_if": "Visa schemaredigeraren",
    "editor.show_stats": "Visa nyckeltalsraden",
    "editor.show_boost": "Visa boostkontrollerna",
    "editor.currency": "Valuta",
    "editor.series": "Serier som visas som standard",
  },

  de: {
    "header.default_title": "Wärmepumpenplan",
    "header.enlarge": "Vergrößern",
    "header.enlarge_chart": "Diagramm vergrößern",
    "header.tab_plan": "Plan",
    "header.tab_setup": "Anlage",
    "header.tab_savings": "Einsparungen",
    "header.tab_advisor": "Ratgeber",
    "header.tab_health": "Zustand",
    "health.inputs": "Eingänge",
    "health.plan": "Plan",
    "health.learning": "Lernt noch",
    "health.checklist": "Checkliste für den ersten Plan",
    "health.fresh": "Aktuell",
    "health.stale": "Veraltet",
    "health.p_unavailable": "Nicht verfügbar",
    "health.p_missing_entity": "Entität nicht gefunden",
    "health.p_not_numeric": "Keine Zahl",
    "health.p_implausible": "Außerhalb des Bereichs",
    "health.p_unknown_value": "Unbekannter Zustand",
    "health.p_not_boolean": "Kein Ja/Nein-Wert",
    "health.p_unknown_unit": "Unbekannte Einheit",
    "health.p_no_flow": "Kein Durchfluss im Betrieb",
    "health.p_not_configured": "Nicht eingerichtet",
    "health.ago": "vor {age}",
    "health.limit": "Grenzwert {limit}",
    "health.no_age": "kein Messwert",
    "health.pill_ok": "Alle Eingänge aktuell",
    "health.pill_one": "1 Eingangsproblem",
    "health.pill_other": "{n} Eingangsprobleme",
    "health.solved": "Berechnet vor {age}",
    "health.next_solve": "Nächste Berechnung in {age}",
    "health.next_due": "Nächste Berechnung jetzt fällig",
    "health.steps": "{n} Schritte",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Abwesenheitsanzeige",
    "health.input_buffer_room_temp_entity": "Temperatursensor am Pufferstandort",
    "health.input_buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
    "health.input_buffer_tank_temp_entity_system_water": "Temperatursensor Systemwasser",
    "health.input_compressor_freq_entity": "Entität der Verdichterfrequenz",
    "health.input_dhw_disinfection_switch_entity": "Desinfektionsschalter der Pumpe",
    "health.input_dhw_inlet_entity": "Sensor für Kaltwasserzulauf",
    "health.input_dhw_setpoint_entity": "Warmwasser-Sollwert-Entität der Wärmepumpe",
    "health.input_dhw_temp_entity": "Temperatursensor Warmwasserspeicher",
    "health.input_external_heat_entity": "Kaminofen- oder Abgassensor",
    "health.input_hybrid_source_cost_entity": "Kostenentität",
    "health.input_hybrid_source_availability_entity": "Saisonschalter",
    "health.input_floor_return_temp_entity": "Rücklauftemperatursensor Fußboden- oder Heizkörperkreis",
    "health.input_floor_return_temp_entity_floor": "Rücklauftemperatursensor Fußbodenheizung",
    "health.input_floor_return_temp_entity_radiators": "Rücklauftemperatursensor Heizkörperkreis",
    "health.input_flow_meter_entity": "Wasserdurchflusssensor",
    "health.input_house_flow_meter_entity": "Durchflusssensor des Hauskreises",
    "health.input_house_supply_temp_entity": "Vorlauftemperatur des Hauskreises",
    "health.input_house_return_temp_entity": "Rücklauftemperatur des Hauskreises",
    "health.input_grid_fee_entity": "Live-Entgelt-Sensor",
    "health.input_heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
    "health.input_heat_pump_duty_entity": "Laufender Betrieb",
    "health.input_heat_pump_capacity_limited_entity": "Leistung begrenzt (Nachtmodus)",
    "health.input_heat_pump_cop_entity": "COP-Sensor der Wärmepumpe",
    "health.input_heat_pump_defrost_entity": "Abtauen",
    "health.input_heat_pump_dhw_booster_entity": "Heizstab im Warmwasserspeicher",
    "health.input_heat_pump_energy_entity": "Energiezähler der Wärmepumpe",
    "health.input_heat_pump_fault_entity": "Störungsmeldung",
    "health.input_heat_pump_heat_energy_entity": "Wärmemengenzähler der Wärmepumpe",
    "health.input_heat_pump_mode_entity": "Betriebsart der Wärmepumpe",
    "health.input_space_hysteresis_entity": "Starthysterese Heizen",
    "health.input_dhw_hysteresis_entity": "Starthysterese Warmwasser",
    "health.input_heat_pump_online_entity": "Pumpe online",
    "health.input_heat_pump_power_entity": "Leistungsmesser der Wärmepumpe",
    "health.input_heat_pump_return_temp_entity": "Rücklauftemperatur",
    "health.input_heat_pump_supply_temp_entity": "Vorlauftemperatur",
    "health.input_heat_pump_switch_entity": "Ein/Aus-Schalter der Wärmepumpe",
    "health.input_heat_pump_thermal_power_entity": "Thermischer Leistungsmesser der Wärmepumpe",
    "health.input_holiday_calendar_entity": "Kalender für Feiertagsprofil",
    "health.input_house_power_entity": "Leistungsmesser des ganzen Hauses",
    "health.input_indoor_humidity_entity": "Raumfeuchtesensor",
    "health.input_indoor_temp_entity": "Innentemperatursensor",
    "health.input_lower_floor_temp_entity": "Temperatursensor Untergeschoss",
    "health.input_mixing_valve_target_entity": "Zielwert-Sensor des Ventils",
    "health.input_mixing_valve_write_entity": "Steuerentität des Ventils",
    "health.input_heat_curve_displace_entity": "Offset-Entität der Heizkurve",
    "health.input_outdoor_temp_entity": "Außentemperatursensor",
    "health.input_price_entity": "Preissensor (Nord Pool oder ähnlich)",
    "health.input_pv_export_price_entity": "Entität der Einspeisevergütung",
    "health.input_pv_production_entity": "Sensor der Solarerzeugung",
    "health.input_solar_radiation_entity": "Sensor für Sonneneinstrahlung",
    "health.input_space_circulation_pump_entity": "Schalter der Heizungsumwälzpumpe",
    "health.input_space_setpoint_entity": "Sollwert-Entität der Raumheizung",
    "health.input_space_setpoint_high_limit_entity": "Sensor für den maximalen Sollwert des Reglers",
    "health.input_space_setpoint_low_limit_entity": "Sensor für den minimalen Sollwert des Reglers",
    "health.input_valve_outlet_temp_entity": "Temperatur nach dem Mischventil Holz/Wärmepumpe",
    "health.input_vvc_pump_entity": "Schalter der Warmwasser-Zirkulationspumpe",
    "health.input_weather_entity": "Wettervorhersage",
    "health.input_wood_tank_bottom_entity": "Fühler unten am Holzspeicher",
    "health.input_wood_tank_top_entity": "Fühler oben am Holzspeicher",
    "health.learn_savings": "Einsparungen diesen Monat",
    "health.learn_savings_why": "Wartet auf den ersten Monat mit verbuchter Einsparung",
    "health.learn_cop": "COP der Wärmepumpe",
    "health.learn_accuracy": "Prognosegenauigkeit",
    "health.learn_accuracy_why": "Wartet auf das erste bewertete Intervall",
    "health.learn_score": "Optimierungswert",
    "health.model": "Was das Modell gelernt hat",
    "health.model_heat_loss": "Wärmeverlust des Hauses",
    "health.model_solar": "Solargewinn",
    "health.model_lower": "Untergeschoss",
    "health.model_tank": "Auskühlung des Warmwasserspeichers",
    "health.model_cop": "Effizienz der Wärmepumpe",
    "health.model_gains": "Interne Wärmegewinne nach Stunde",
    "health.model_house": "Das Haus",
    "health.model_lower_floor": "Das Untergeschoss",
    "health.model_from": "Aus {n} Messwerten gelernt.",
    "health.model_estimate": "Noch die Schätzung aus den Einstellungen: noch keine Messwerte.",
    "health.model_default": "Noch der Wert aus den Einstellungen: noch keine Messwerte.",
    "health.model_learning": "Lernt: {n} von etwa {need} Messwerten.",
    "health.model_faster": "{what} verliert {pct} % schneller Wärme als in den Einstellungen geschätzt.",
    "health.model_slower": "{what} verliert {pct} % langsamer Wärme als in den Einstellungen geschätzt.",
    "health.model_as_set": "{what} verliert Wärme wie in den Einstellungen geschätzt.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Fensterfaktor {v}",
    "health.model_share": "{v} % der hausweiten Schätzung",
    "health.model_per_hour": "{v} °C pro Stunde",
    "health.model_cop_normal": "Normal (COP-Faktor {v})",
    "health.model_cop_low": "Unter dem eigenen Verlauf",
    "health.model_cop_fine": "Keine Anzeichen von Verschlechterung.",
    "health.model_cop_alarm": "Sie liefert weniger Wärme pro kWh als früher; prüfe Filter, Abtauung und Durchfluss.",
    "health.model_gains_peak": "Personen, Kochen und Geräte tragen gegen {hh}:00 Uhr zusammen {kw} kW bei.",
    "health.support_title": "Stimmt etwas nicht?",
    "health.support_detail": "„Diagnose herunterladen“ speichert eine Datei für einen Fehlerbericht: Sie enthält die letzte Diagnose, Eingangszustände, den aktuellen Plan und das, was das Modell gelernt hat, ohne Token, Namen, Personen, Kalender und Standorte.",
    "health.act_diagnostics": "Diagnose herunterladen",
    "health.check_price": "Preisquelle verbunden",
    "health.check_weather": "Wettervorhersage verfügbar",
    "health.check_indoor": "Raumtemperatursensor",
    "health.check_control": "Wärmepumpensteuerung verbunden",
    "health.check_power": "Leistungsmesser an der Wärmepumpe: macht die Einsparungen gemessen statt modelliert",
    "health.check_insight": "Einige Analysesensoren sind standardmäßig deaktiviert; „Anzeigen“ listet die Entitäten dieser Integration auf, auch deaktivierte, und dort kannst du sie aktivieren",
    "health.act_assign": "Zuweisen",
    "health.act_show": "Anzeigen",
    "health.input_other": "Eingang",
    "health.learner_waiting": "Wartet: {why}.",
    "health.learner_wait_colder": "es lernt, wenn es draußen kalt genug ist",
    "health.learner_wait_darker": "es lernt in den dunklen Stunden",
    "health.learner_wait_sunnier": "es lernt bei Sonnenschein",
    "health.learner_frozen": "Nach einem Boost pausiert bis {time}.",
    "health.learner_frozen_any": "Pausiert, solange ein Boost läuft.",
    "health.learner_frozen_other": "Pausiert, bis die Eingaben wieder brauchbar sind.",
    "health.learner_waiting_any": "Wartet auf Bedingungen, unter denen es lernen kann.",
    "health.learner_counting": "Lernt: {pct} % der benötigten Messwerte.",
    "health.learner_eta": "Noch etwa {d} Tage bis zum Abschluss des Lernens.",
    "health.learner_settling": "Pendelt sich auf seinen Wert ein: {pct} %.",
    "health.learner_settling_any": "Pendelt sich auf seinen Wert ein.",
    "health.model_unobservable": "Ohne Leistungsmesser nicht beobachtbar.",
    "health.cop_measured": "Gemessen vor {age}.",
    "health.cop_reason_heat_metered": "Vom Wärmemengenzähler gemessen.",
    "health.cop_reason_not_measurable": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Es gibt keinen Wärmewert, und ohne ihn ist die angezeigte Effizienz die des Modells. Ein Wärmemengenzähler oder ein Wärmeleistungszähler am Heizkreis, Warmwasser eingeschlossen, würde sie messen.",
    "health.cop_reason_estimated_inputs": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Der Leistungs- oder Wärmewert ist die eigene Schätzung der Wärmepumpe, Wärme geteilt durch Leistung ist also die COP des Herstellermodells. Ein echter Wärmemengenzähler und Leistungszähler, Warmwasserkreis eingeschlossen, würde sie messen.",
    "health.cop_reason_no_heat_reading": "Der Wärmemengenzähler lieferte im Intervall keinen brauchbaren Wert.",
    "health.cop_reason_sensor": "Vom COP-Sensor gemessen.",
    "health.cop_reason_sensor_estimate": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen: Der COP-Sensor ist als eigene Schätzung der Wärmepumpe markiert. Er trainiert die Effizienzkorrektur trotzdem. Eine COP aus einem echten Wärmemengenzähler und Leistungszähler würde sie messen.",
    "health.cop_reason_no_cop_reading": "Der COP-Sensor lieferte im Intervall keinen brauchbaren Wert.",
    "health.cop_reason_cop_learning_off": "Das Lernen der COP-Korrektur ist in den Optionen ausgeschaltet.",
    "health.model_cop_map": "Ihr Kennfeld (COP-Faktor {v})",
    "health.cop_map_learns": "Ein Leistungskennfeld ist aktiv: Gelernt wird nur ein Korrekturfaktor darauf, der COP-Faktor.",
    "health.cop_map_fixed": "Das Lernen ist ausgeschaltet: Der Plan liest die COP aus Ihrem Leistungskennfeld mit dem eingestellten COP-Faktor, und es wird nichts gelernt.",
    "health.cop_reason_awaiting_draw_evidence": "Wartet darauf, ob die Leistungsaufnahme dem Plan folgt.",
    "health.cop_reason_no_electric_meter": "Benötigt einen Leistungs- oder Energiezähler an der Wärmepumpe.",
    "health.cop_reason_no_measured_power": "Wartet auf einen Leistungswert der Wärmepumpe.",
    "health.cop_reason_learners_frozen": "Das Lernen ist pausiert.",
    "health.cop_reason_duty_floor": "Die Wärmepumpe lief im Intervall zu wenig für eine Beurteilung.",
    "health.cop_reason_frost_band": "Im Frostbereich übersprungen, da die Abtauung die Messung verfälscht.",
    "health.cop_reason_draw_distorted": "Die Leistungsaufnahme wurde im Intervall durch etwas anderes verfälscht.",
    "health.cop_reason_tracking_gate": "Die Leistungsaufnahme der Pumpe im Verhältnis zum Plan wich im Intervall um mehr als 30 % von ihrem jüngsten Mittel ab.",
    "health.cop_reason_draw_off_ask": "Die Leistungsaufnahme wich von der Planvorgabe ab.",
    "health.cop_reason_blended_duty": "Raumheizung und Warmwasser teilten sich das Intervall, daher lässt sich keines von beiden beurteilen.",
    "health.cop_reason_modelled_cop": "Die eigene Effizienz des Modells für das Intervall war unbrauchbar (0,1 oder weniger), daher gab es keinen Vergleichswert.",
    "health.cop_reason_observed_cop": "Die gemessene Effizienz lag außerhalb des plausiblen Bereichs.",
    "health.cop_reason_span_open": "Wartet darauf, dass der Zählerzeitraum abgeschlossen wird.",
    "health.cop_reason_unaligned_meters": "Wärme- und Leistungszähler wurden nicht zum selben Zeitpunkt abgelesen.",
    "health.cop_reason_counter_reset": "Der Zählerstand des Wärmemengenzählers wurde zurückgesetzt.",
    "health.cop_reason_counter_rollover": "Der Zählerstand des Wärmemengenzählers ist übergelaufen.",
    "health.cop_reason_counter_resolution": "Der Zähler des Wärmemengenzählers ist für das Intervall zu grob.",
    "health.cop_reason_span_too_long": "Der Zählerzeitraum war zu lang, um verwendet zu werden.",
    "health.metric_heat_loss": "Wie schnell das Haus Wärme verliert, in Watt pro Grad Unterschied zwischen innen und außen. Höher bedeutet ein undichteres Haus; ohne Messwerte ist es die Schätzung aus den Einstellungen.",
    "health.metric_solar": "Wie viel der Sonnenwärme die Fenster durchlassen, verglichen mit den Einstellungen. Über 1 lässt mehr herein; ohne Messwerte ist es der Wert aus den Einstellungen.",
    "health.metric_lower": "Der Wärmeverlust des Untergeschosses als Anteil der hausweiten Schätzung dafür: der Wert aus den Einstellungen mit der gelernten Korrektur des ganzen Hauses. Über 100 % verliert mehr; ohne Messwerte sind es 100 %.",
    "health.metric_tank": "Wie schnell der Warmwasserspeicher bei ausgeschalteter Pumpe auskühlt, in °C pro Stunde. Niedriger bedeutet bessere Dämmung; ohne Messwerte ist es der Wert aus den Einstellungen.",
    "health.metric_cop": "Ob die Wärmepumpe noch so viel Wärme pro kWh liefert wie früher. Ein Strich bedeutet, dass sie noch nicht überwacht wird.",
    "health.metric_gains": "Wärme von Personen, Kochen und Geräten nach Tagesstunde, in kW, die der Plan als kostenlose Heizung anrechnet. Höhere Balken bedeuten mehr kostenlose Wärme; ohne Messwerte rechnet der Plan mit dem festen Wert für interne Wärmegewinne aus den Einstellungen.",
    "health.debug_title": "Debug-Aufzeichnung",
    "health.debug_off": "Aus. Wenn ein Fehlerbericht danach fragt, zeichnet „Start“ eine Woche an Zyklen in die Diagnosedatei auf.",
    "health.debug_active": "Aufzeichnung läuft: bisher {rows} Datensätze, noch etwa {days} Tage.",
    "health.debug_final": "Mit {rows} Datensätzen abgeschlossen. Lade die Diagnose herunter, um sie zu behalten.",
    "health.debug_confirm": "Ein erneuter Start verwirft die abgeschlossene Aufzeichnung. Lade zuerst die Diagnose herunter, um sie zu behalten, und drücke dann erneut „Start“.",
    "health.act_debug_start": "Start",
    "advisor.heading": "Sensoren, die das Modell genauer machen würden",
    "advisor.empty": "Jeder optionale Temperatursensor dieser Anlage ist bereits eingerichtet.",
    "advisor.estimated": "geschätzt",
    "advisor.basis_history": "Schätzung aus einer Wiedergabe, die auf der gemessenen Leistungsaufnahme dieser Installation beruht.",
    "advisor.basis_config": "Schätzung aus einer Wiedergabe mit den konfigurierten Standardwerten – noch keine gemessene Leistungsaufnahme.",
    "advisor.spread_note": "Wie weit die Temperaturprognosen des Modells auseinanderliegen können, bis dieser Sensor sie festlegt.",
    "advisor.unpriced_heading": "Von dieser Schätzung nicht bewertet",
    "advisor.reason_weather_backed": "Die Außentemperatur kommt bereits von der Wetter-Entität; diese Schätzung kann die zusätzliche Genauigkeit eines lokalen Fühlers nicht bewerten.",
    "advisor.reason_state_estimate": "Speist eine Zustandsschätzung, keinen gelernten Modellparameter.",
    "advisor.reason_no_clamped_parameter": "Seine Lernmodelle passen Größen an, für die diese Schätzung kein Messband hat.",
    "advisor.act_hint": "Wähle einen Sensor, um ihn auf der Seite „Anlage“ zuzuweisen.",
    "advisor.inbox_heading": "Lohnt sich",
    "advisor.inbox_empty": "Nichts zu tun: Der Plan ist bereits so günstig, wie deine Einstellungen es erlauben.",
    "advisor.optin_heading": "Mehr Ratschläge, sobald aktiviert",
    "advisor.value_month": "≈ {value} {currency}/Monat",
    "advisor.no_value": "keine Schätzung",
    "advisor.waiting": "Lernt noch: {reason}",
    "advisor.unavailable": "Dieser Ratschlag ist derzeit nicht verfügbar",
    "advisor.gap_title": "Sensor „{label}“ hinzufügen",
    "advisor.gap_detail": "Das Modell bewertet den fehlenden Sensor.",
    "advisor.act_assign": "Sensor zuweisen",
    "advisor.dhw_title": "Warmwasser-Sollwert {from} → {to} °C",
    "advisor.dhw_detail": "Günstigster Sollwert, der deinen höchsten Verbrauch noch deckt.",
    "advisor.valve_title": "Ventil-Sollwert {to} °C",
    "advisor.valve_detail": "Jetzt {from} °C. {reason}",
    "advisor.act_apply": "Anwenden",
    "advisor.act_settings": "Einstellungen öffnen",
    "advisor.degree_title": "Das Haus ein Grad kühler zu halten ist günstiger",
    "advisor.degree_detail": "Es ein Grad wärmer zu halten kostet {up} {currency}/Monat mehr (Durchschnitt von {days} Tagen).",
    "advisor.degree_unsettled": "Noch nicht angezeigt: In den letzten {days} Tagen ergaben ein Grad kühler und ein Grad wärmer nicht die Preisreihenfolge, die beim Heizen üblich ist.",
    "advisor.act_degree": "Im Was-wäre-wenn testen",
    "advisor.optin_degree": "Preis eines Grads",
    "advisor.applied": "Ventil-Sollwert auf {to} °C gesetzt.",
    "advisor.applied_setpoint": "Warmwasser-Sollwert auf {to} °C gesetzt.",
    "advisor.apply_failed": "Anwenden nicht möglich: {error}",
    "advisor.refit_title": "Wärmeverlustmodell bei {to} neu starten (jetzt {from})",
    "advisor.refit_detail": "Neu angepasst aus {days} abgeschlossenen Tagen ({pairs} Intervalle) seit dem letzten Boost oder der letzten Wiederherstellung; etwa ±{band} % Unsicherheit. Es ändert sich nichts, bis du zustimmst.",
    "advisor.refit_wait_title": "Neuanpassung des Wärmeverlusts ausstehend",
    "advisor.refit_wait_detail": "Die Vorhersagen driften. Eine Neuanpassung benötigt Belege aus {need} abgeschlossenen Tagen; bisher {days}.",
    "advisor.restore_title": "Modell von {when} wiederherstellen",
    "advisor.restore_detail": "Der letzte bekannte gute gelernte Zustand, gesichert vor Beginn der Drift.",
    "advisor.act_adopt": "Neuanpassung übernehmen",
    "advisor.act_restore": "Wiederherstellen",
    "advisor.restarted": "Gelerntes Modell neu gestartet.",
    "advisor.optin_wood": "Zeitpunkt für den Kaminofen",
    "advisor.optin_fuse": "Sicherungsgröße",
    "advisor.optin_frequency": "Verdichterfrequenz",
    "advisor.optin_sensor_off": "dann seinen Sensor in den Entitätseinstellungen aktivieren: er ist standardmäßig deaktiviert",
    "advisor.step_tuning": "Konfigurieren → Einsparung, Netz & Solar → Einsparung oder Komfort",
    "advisor.step_building": "Konfigurieren → Heizsystem & Gebäude → Heizsystem und Wärmespeicher",
    "advisor.step_grid": "Konfigurieren → Einsparung, Netz & Solar → Netztarife & Sicherungsschutz → Lastspitzentarif des Netzes, dann Einsparung, Netz & Solar → Netztarife & Sicherungsschutz → Sicherung und Spitzenwächter",
    "advisor.step_metering": "Konfigurieren → Sensoren & Wärmepumpe → Leistungs- und Solarsensoren",
    "advisor.feedback_title": "Leistungs-, Energie-, Frequenz- oder Durchflusssensor der Wärmepumpe hinzufügen",
    "advisor.feedback_detail": "Ohne einen solchen Sensor kann der Planer nicht sehen, was die Pumpe tatsächlich aufnimmt, und ohne ihn gibt es keine verlässliche Schätzung. Einer genügt: {list}.",
    "advisor.feedback_power": "Leistung",
    "advisor.feedback_energy": "Energie",
    "advisor.feedback_frequency": "Verdichterfrequenz",
    "advisor.feedback_flow": "Wassermassenstrom",
    "advisor.act_dismiss": "Verwerfen",
    "setup.assistant_title": "KI-Einrichtungsassistent",
    "setup.assistant_disclaimer": "Vorschläge können fehlerhaft sein. Sie prüfen jeden Wert auf der Einstellungsseite vor dem Speichern selbst. Beim Kopieren und Einfügen verlässt nur die anonymisierte Konfigurationszusammenfassung Home Assistant zu dem von Ihnen gewählten Assistenten; Komfort- und Warmwassertemperaturen werden niemals vorgeschlagen.",
    "setup.assistant_btn_export": "Anzeigen, was gesendet wird",
    "setup.assistant_answer_ph": "JSON-Antwort des Assistenten (hpo-suggest/1) hier einfügen...",
    "setup.assistant_btn_validate": "Prüfen",
    "setup.assistant_btn_apply": "Anwenden",
    "setup.assistant_stage_hint": "Anwenden merkt den Vorschlag 5 Minuten vor und öffnet die Integrationseinstellungen — tippen Sie dort auf Konfigurieren, um zu prüfen und zu speichern. Einmalig nutzbar; ein nicht innerhalb von 5 Minuten oder woanders geöffneter Vorschlag muss erneut angewendet werden.",
    "setup.assistant_col_setting": "Einstellung",
    "setup.assistant_col_current": "Aktuell",
    "setup.assistant_col_proposed": "Vorgeschlagen",
    "setup.assistant_col_reason": "Begründung",
    "setup.assistant_refused_head": "Abgelehnt",
    "setup.assistant_unchanged_head": "Bereits wie vorgeschlagen",
    "setup.assistant_empty": "Keine Änderungen anzuwenden.",
    "setup.assistant_applied": "Vorschlag 5 Minuten vorgemerkt. Einstellungen werden geöffnet — tippen Sie auf Konfigurieren.",
    "setup.assistant_err": "Assistentenaktion fehlgeschlagen: {err}",
    "savings.col_month": "Monat",
    "savings.col_baseline": "Referenz",
    "savings.col_actual": "Tatsächlich",
    "savings.col_savings": "Einsparung",
    "savings.below_meter_floor": "keine Einsparung angegeben",
    "savings.meter_floor_note": "Für einen Monat, dessen Referenz weniger als die Hälfte der vom Zähler erfassten Energie verbrauchte, wird keine Einsparung angegeben: Eine so niedrige Referenz ist ein Fehler, keine Einsparung.",
    "savings.col_pct": "%",
    "savings.estimated": "geschätzt",
    "savings.old_basis": "alte Basis",
    "savings.below_meter_floor": "keine Einsparung angegeben",
    "savings.meter_floor_note": "Für einen Monat, dessen Referenz weniger als die Hälfte der vom Zähler erfassten Energie verbraucht hat, wird keine Einsparung angegeben: Eine so niedrige Referenz ist ein Fehler, keine Einsparung.",
    "savings.wood_note": "Die Einsparung enthält Wärme aus Holz. Die Kosten für das Brennholz sind nicht berücksichtigt: Preis oder Sensoren für die Schätzung fehlen.",
    "savings.wood_estimated": "Die Einsparung zieht geschätzte Brennholzkosten ab.",
    "savings.wood_not_counted": "Brennholz nicht berücksichtigt",
    "savings.hybrid_not_counted": "Zweitquelle nicht gezählt",
    "savings.hybrid_note": "Die Einsparung enthält Wärme des zweiten Wärmeerzeugers. Seine Kosten werden nicht gezählt: Preis oder modellierte Intervallwärme fehlen.",
    "savings.hybrid_estimated": "Die Einsparung zieht die Brennstoffkosten des zweiten Wärmeerzeugers ab.",
    "savings.empty": "Noch keine abgeschlossenen Einsparungsmonate.",
    "receipt.closed": "{month} · abgeschlossen",
    "receipt.saved": "{amount} {unit} ({pct}) gegenüber einem einfachen Thermostat gespart",
    "receipt.col_line": "Posten",
    "receipt.col_basis": "Grundlage",
    "receipt.col_cost": "Kosten",
    "receipt.line_spot": "Spot-Energie",
    "receipt.line_grid_fee": "Netzentgelt Energie",
    "receipt.line_capacity": "Leistungspreis",
    "receipt.line_immersion": "Heizstab",
    "receipt.line_dhw_booster": "Zuheizer Speicher",
    "receipt.line_backup_heater": "Zuheizer",
    "receipt.line_wear": "Verdichterverschleiß",
    "receipt.total": "Gesamt",
    "receipt.not_priced": "nicht bewertet",
    "receipt.peak": "Spitze {kw} kW",
    "receipt.starts": "{n} Starts",
    "receipt.covers": "Umfasst {lines}. Der Einsparungswert vergleicht nur den Spotpreis und das Netzentgelt pro kWh.",
    "receipt.by_reason": "Wohin das Geld ging",
    "replay.title": "Gestern: der Plan gegenüber der Realität",
    "replay.promised": "Vom Plan um {time} zugesagt",
    "replay.measured": "Gemessen",
    "replay.indoor": "Raumtemperatur",
    "replay.cost": "Kosten",
    "replay.cost_unit": "{unit}, kumuliert",
    "replay.summary_temp": "Die Raumtemperatur wich im Mittel um {dev} °C von der Zusage ab.",
    "replay.summary_cost": "Es kostete {measured} {unit} statt der zugesagten {promised} {unit}.",
    "replay.no_meter": "Kein Leistungsmesser, daher wurden die Kosten nicht gemessen.",
    "header.close": "Schließen",
    "series.price": "Strompreis",
    "series.dhw_slots": "Warmwasserbereitung",
    "series.space_slots": "Raumheizung",
    "series.actioned": "Umgesetzte Leistung",
    "series.quiet_silent": "Ruhefenster",
    "series.quiet_off": "Aus-Fenster",
    "tooltip.actioned": "Umgesetzt",
    "series.outdoor": "Außentemperatur",
    "series.dhw_temp": "Temperatur Warmwasserspeicher",
    "series.house_temp": "Haustemperatur",
    "series.solar": "Sonneneinstrahlung",
    "series.heat_space": "Wärmepreis, Heizung",
    "series.heat_dhw": "Wärmepreis, Warmwasser",
    "series.heat_source": "Wärmepreis, externe Quelle",
    "series.heat_note": "Strompreis ÷ geplanter COP zu Beginn des Schritts, vor Teillastverlusten.",
    "series.heat_source_note": "Kosten pro gelieferter kWh Wärme der externen Quelle.",
    "series.heat_unit": "/kWh Wärme",
    "wood.alert": "Holz zu verbrennen ist günstiger als mindestens eine verbleibende Wärmepumpenstunde.",
    "away.toggle": "Abwesend",
    "away.return": "Zurück",
    "away.status_presence": "Abwesend (Anwesenheit)",
    "boost.dhw": "Warmwasser-Boost",
    "boost.space": "Heiz-Boost",
    "boost.pill": "{hours} h",
    "boost.start_dhw": "Warmwasser {hours} Stunden boosten",
    "boost.start_space": "Heizung {hours} Stunden boosten",
    "boost.starting": "Startet…",
    "boost.left": "noch {left} · bis {time}",
    "boost.ending": "Endet…",
    "boost.running": "Läuft",
    "boost.extend": "+1 h",
    "boost.stop": "Stopp",
    "boost.blocked_dhw": "Warmwasser ist gesperrt; ein Boost hebt die Sperre auf",
    "boost.blocked_space": "Raumheizung ist gesperrt; ein Boost hebt die Sperre auf",
    "boost.mode_on": "Der Boost-Modus gilt für den ganzen Plan",
    "boost.block": "Sperre",
    "boost.block_sub": "Heizung, Kühlung und Warmwasser",
    "boost.block_sub_nodhw": "Heizung und Kühlung",
    "boost.start_block": "{hours} Stunden sperren",
    "boost.free_dhw": "Warmwasser ist nicht gesperrt",
    "boost.free_space": "Die Heizung ist nicht gesperrt",
    "boost.held": "Ausgesetzt: {reason}",
    "boost.cooling_continues": "Kühlung läuft weiter: kein Vorlaufschalter konfiguriert",
    "boost.no_entry": "Die Karte kann nicht erkennen, zu welcher Wärmepumpe sie gehört, daher wurde kein Boost gesendet; lade die Seite neu und versuche es erneut",
    "setup.tanks": "Speicher",
    "setup.tank_dhw": "Warmwasserspeicher",
    "setup.tank_wood": "Holzspeicher",
    "series.upper_floor": "Obergeschoss",
    "series.lower_floor": "Untergeschoss",
    "series.lower_floor_modelled": "Untergeschoss (modelliert)",
    "legend.multi_trace_title": "{label} ({unit}) – ebenfalls dargestellt: {names}. Fahre über das Diagramm, um jede Kurve abzulesen.",
    "series.dhw_band": "Warmwasser, erwarteter Fehler",
    "series.dhw_band_note": "Gestrichelt: der erwartete Fehler des Modells, der weiter in der Zukunft größer wird. Fehlt, bis genug Verlauf vorliegt.",
    "series.dhw_band_note_floored": "Gestrichelt: der erwartete Fehler des Modells, der weiter in der Zukunft größer wird. Innerhalb eines Bedarfsfensters ist die untere Grenze auf das Fensterminimum begrenzt. Fehlt, bis genug Verlauf vorliegt.",
    "plan.now": "jetzt",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "Keine Raumheizung im aktuellen Betriebsmodus der Pumpe: Die Hauskurve ist die Zusage des Plans, nicht das, was die Pumpe gerade ausführt.",
    "plan.estimated_prices": "geschätzte Preise",
    "plan.zoom_out": "Verkleinern",
    "plan.zoom_in": "Vergrößern",
    "plan.show_whole_plan": "Gesamten Plan anzeigen",
    "plan.history_loading": "Verlauf wird geladen …",
    "plan.history_unavailable": "Kein aufgezeichneter Verlauf für diese Sensoren – der Recorder ist möglicherweise aus, oder die Vergangenheit wurde nie aufgezeichnet.",
    "plan.price_estimated": "Preis ist geschätzt, noch nicht veröffentlicht",
    "plan.shared_step_tooltip": "Gemeinsamer Schritt: Die Pumpe wechselt zwischen den Kreisen – zuerst Warmwasser. Zusammen {kw} kW bleiben unter dem Maximum der Pumpe.",
    "plan.shared_band_title": "Raumheizung und Warmwasser teilen sich diese Viertelstunden: Die Pumpe wechselt innerhalb jedes Schritts zwischen den Kreisen, zuerst Warmwasser. Deine gemeinsame Leistung überschreitet nie das Maximum der Wärmepumpe – das ist Zeitteilung, keine Doppelbelegung.",
    "reasons.comfort_floor": "Mindesttemperatur halten",
    "reasons.room_floor": "Untergrenze für einen Raum unter seiner Zieltemperatur anheben",
    "reasons.cheap_price": "Günstigste Stunden",
    "reasons.preheat_weather": "Vorheizen vor kälterem Wetter",
    "reasons.scheduled": "Haus auf Zieltemperatur halten",
    "reasons.terminal_value": "Haus über den Planungshorizont hinaus warm halten",
    "reasons.solar_surplus": "Solarüberschuss nutzen",
    "reasons.dhw_window": "Speicher laden in einem Warmwasser-Zeitfenster",
    "reasons.dhw_ready": "Speicher für ein Bedarfsfenster vorbereiten",
    "reasons.dhw_preheat": "Speicher laden außerhalb der Warmwasser-Zeitfenster",
    "reasons.legionella": "Legionellenschaltung",
    "reasons.manual_plan": "Von dir eingeplant",
    "reasons.pump_mode": "Durch den Betriebsmodus der Wärmepumpe pausiert (am Gerät selbst eingestellt)",
    "reasons.pump_mode_dhw": "Kein Warmwasser: Der Betriebsmodus der Wärmepumpe – am Gerät eingestellt – kann kein Wasser erwärmen (nur Heizen oder Kühlen). Stelle das Gerät auf einen Modus mit Warmwasser um.",
    "reasons.pump_mode_space": "Keine Heizung: Der Betriebsmodus der Wärmepumpe – am Gerät eingestellt – kann keine Räume beheizen (nur Warmwasser oder Kühlen). Stelle das Gerät auf einen Heizmodus um.",
    "reasons.idle": "Heizt nicht",
    "reasons.boost": "Ein von dir aktivierter Boost",
    "reasons.block": "Eine von dir eingeschaltete Sperre",
    "reasons.comfort_mode": "Von dir gewählter Komfortmodus",
    "reasons.system_identification": "Das Haus wird vermessen (Sprungantwort-Test)",
    "reasons.untagged": "Kein Planschritt als Ursache zuzuordnen",
    "why.space_off": "Raumheizung aus",
    "why.dhw_off": "Warmwasser aus",
    "why.both_off": "Raumheizung und Warmwasser aus",
    "why.likely": "Wahrscheinlich, weil:",
    "why.because": "Weil:",
    "why.sub_other": "der andere Kanal die Kapazität hat",
    "why.sub_fuse": "die Sicherungsgrenze das Heizen begrenzt",
    "why.sub_solar": "der Plan auf Solarstrom wartet",
    "why.sub_dearer": "diese Stunde teurer ist als die Stunden, die der Plan nutzt",
    "why.sub_coasting": "die Temperatur über der Untergrenze liegt und der Plan daher ausläuft",
    "why.price_rank": "{price} {unit} gehört zu den teuersten {pct} % des Plans (günstigster {min})",
    "why.coast_space": "das Haus zehrt von gespeicherter Wärme {from}–{to}",
    "why.coast_dhw": "der Speicher wurde {from}–{to} aufgeheizt",
    "why.next_space": "der nächste Heizlauf ist um {time} bei {price} {unit}",
    "why.next_dhw": "der nächste Warmwasserlauf ist um {time} bei {price} {unit}",
    "why.tank_above": "der Speicher hat {temp} °C, über dem Warmwasser-Minimum von {min} °C",
    "why.solar_ahead": "ab {time} wird ein Solarüberschuss von bis zu {kw} kW erwartet",
    "slots.lane_dhw": "Warmwasser",
    "slots.lane_space": "Heizung",
    "slots.lane_wood": "Holz",
    "menu.remove_slot_dhw": "Diesen Warmwasser-Slot entfernen",
    "menu.remove_slot_space": "Diesen Heiz-Slot entfernen",
    "menu.add_slot_dhw": "Hier einen Warmwasser-Slot hinzufügen",
    "menu.add_slot_space": "Hier einen Heiz-Slot hinzufügen",
    "menu.remove_slot_at_dhw": "Warmwasser-Slot {start}–{end} entfernen",
    "menu.remove_slot_at_space": "Heiz-Slot {start}–{end} entfernen",
    "slots.no_plan_to_pin": "Noch kein Plan zum Fixieren.",
    "slots.applying": "Wird angewendet …",
    "slots.until_suffix": " bis {expiry}",
    "slots.pinned_result": "Fixiert{until}. Diese Slots bleiben erhalten, sofern dadurch das Haus oder der Speicher nicht unter seine Grenzen fällt.",
    "slots.clearing": "Wird aufgehoben …",
    "slots.back_to_auto_result": "Zurück zur automatischen Planung.",
    "slots.released_one": "{n} Planschritt wurde freigegeben, um das Haus oder den Speicher zu schützen.",
    "slots.released_other": "{n} Planschritte wurden freigegeben, um das Haus oder den Speicher zu schützen.",
    "slots.pinned_status": "Deine Slots sind fixiert{until}.",
    "whatif.todays_slots": "Heutige Slots",
    "whatif.slots_hint": "Zieh einen Slot unten im Diagramm entlang seiner Spur, um ihn zu verschieben, zieh eine Kante, um die Größe zu ändern, oder füge per Rechtsklick auf eine Spur Slots hinzu oder entferne sie. Mit „Anwenden“ werden sie für die nächsten {hours} Stunden fixiert.",
    "whatif.zoom_limit_hint": "Vergrößert – das Bearbeiten endet am sichtbaren Rand. Zieh einen Slot an den Rand, um zu verschieben, oder {button}.",
    "whatif.show_whole_plan_button": "den ganzen Plan anzeigen",
    "whatif.apply_plan": "Diesen Plan anwenden",
    "whatif.undo_changes": "Meine Änderungen verwerfen",
    "whatif.back_to_auto": "Zurück zu automatisch",
    "whatif.usual_schedule": "Mein üblicher Zeitplan",
    "whatif.schedule_hint": "Das sind die wiederkehrenden Zeiten, nach denen der Optimierer jeden Tag plant, nicht nur heute.",
    "whatif.heating_hours": "Heizzeiten",
    "whatif.day_from": "Tag von",
    "whatif.day_start_aria": "Heiztag beginnt",
    "whatif.day_to": "bis",
    "whatif.day_end_aria": "Heiztag endet",
    "whatif.setback_hint": "Außerhalb dieser Zeiten gilt die Nachtabsenkung.",
    "whatif.dhw_windows": "Warmwasser-Zeitfenster",
    "whatif.window_start_aria": "Beginn Zeitfenster {n}",
    "whatif.window_end_aria": "Ende Zeitfenster {n}",
    "whatif.remove": "Entfernen",
    "whatif.remove_window_aria": "Zeitfenster {n} entfernen",
    "whatif.window_days_aria": "Tage Zeitfenster {n}",
    "whatif.days_daily": "Jeden Tag",
    "whatif.days_weekdays": "Werktage",
    "whatif.days_weekend": "Wochenende",
    "whatif.days_monday": "Montag",
    "whatif.days_tuesday": "Dienstag",
    "whatif.days_wednesday": "Mittwoch",
    "whatif.days_thursday": "Donnerstag",
    "whatif.days_friday": "Freitag",
    "whatif.days_saturday": "Samstag",
    "whatif.days_sunday": "Sonntag",
    "whatif.no_windows_hint": "Keine Zeitfenster: Der Optimierer plant Warmwasser nach deinem gelernten Verbrauchsmuster oder hält es rund um die Uhr bereit, wenn der Warmwasserplan ausgeschaltet ist.",
    "whatif.add_window": "+ Zeitfenster hinzufügen",
    "whatif.quiet_windows": "Leise Zeitfenster",
    "whatif.quiet_hint": "„Leise“ begrenzt den Verdichter in diesen Stunden. „Aus“ bedeutet, dass der Plan im Zeitfenster weder Raumheizung noch Warmwasser einplant – es wird nichts zusätzlich geschrieben.",
    "whatif.quiet_action_silent": "Leise",
    "whatif.quiet_action_off": "Aus",
    "whatif.quiet_action_aria": "Aktion Zeitfenster {n}",
    "whatif.quiet_not_enforced": "nicht erzwungen",
    "whatif.quiet_frac": "Leistungsanteil im Flüstermodus",
    "whatif.quiet_frac_note": "Der Leistungsanteil beträgt noch 1,0, daher begrenzen Leise-Zeilen nichts, bis du ihn senkst, außer eine Leistungs- oder Verdichterfrequenzmessung legt die Grenze fest.",
    "whatif.add_quiet": "+ Zeitfenster hinzufügen",
    "whatif.no_quiet_hint": "Keine Leise- oder Aus-Zeitfenster.",
    "whatif.wood": "Holzfeuer",
    "whatif.wood_liters": "Liter",
    "whatif.add_wood_slot": "Holz-Slot hinzufügen",
    "whatif.simulate": "Diese Slots simulieren",
    "whatif.save_schedule": "Als meinen Zeitplan speichern",
    "whatif.reset": "Zurücksetzen",
    "whatif.idle_status": "Ändere eine Einstellung, um die Kosten zu sehen. Das Simulieren ändert nichts; beim Speichern wird dein konfigurierter Zeitplan ersetzt.",
    "whatif.temperatures": "Temperaturen",
    "whatif.temperatures_hint": "Wie warm das Haus während des Heiztags gehalten wird und wie weit der Warmwasserspeicher innerhalb eines Bedarfsfensters abkühlen darf. Beides wird wie der Zeitplan oben bepreist.",
    "whatif.comfort_temp": "Komforttemperatur",
    "whatif.dhw_min": "Warmwasser-Minimum",
    "whatif.dhw_min_aria": "Mindesttemperatur Warmwasser",
    "whatif.cap_no_setpoint": "Begrenzt auf {t}&nbsp;°C, weit genug unter dem Warmwasser-Sollwert, damit der Speicher Spielraum hat.",
    "whatif.cap_with_setpoint": "Begrenzt auf {t}&nbsp;°C: ein Band von {band}&nbsp;°C unter dem Sollwert von {setpoint}&nbsp;°C, damit der Speicher Spielraum hat, statt seinem Ziel hinterherzujagen.",
    "whatif.clamped_warning": "Dein gespeichertes Minimum von {a}&nbsp;°C liegt über dieser Grenze, daher zeigt der Regler {b}&nbsp;°C. Beim Speichern wird der niedrigere Wert übernommen.",
    "whatif.confirm_overwrite": "Bestätigen: Zeitplan überschreiben",
    "whatif.confirm_hint": "Dies ersetzt deine konfigurierten Heizzeiten, Warmwasser-Zeitfenster und Temperaturen und lädt die Integration neu. Zum Bestätigen erneut drücken.",
    "whatif.saving": "Wird gespeichert …",
    "whatif.saved_result": "Gespeichert. Der Optimierer lädt neu und plant nach dem neuen Zeitplan.",
    "whatif.simulating": "Kosten werden berechnet …",
    "whatif.same_cost": "<b>Etwa gleiche Kosten</b> wie der aktuelle Plan, {basis}.",
    "whatif.cheaper_per_month": "<b class=\"cheaper\">{amount} weniger pro Monat</b> als der aktuelle Plan, {basis}.",
    "whatif.dearer_per_month": "<b class=\"dearer\">{amount} mehr pro Monat</b> als der aktuelle Plan, {basis}.",
    "whatif.basis_plans": "im eingeschwungenen Zustand",
    "whatif.basis_schedule": "eine Schätzung bei Durchschnittswetter und Durchschnittspreis des Tages, ohne die Lastverschiebung des Optimierers",
    "whatif.min_room_temp": "Kältester Wert im Haus: {t} °C",
    "whatif.min_dhw_temp": "Niedrigste Speichertemperatur: {t} °C",
    "whatif.compressor_starts_one": "{n} Verdichterstart",
    "whatif.compressor_starts_other": "{n} Verdichterstarts",
    "whatif.rate_limited": "<i>(vorherige Schätzung; Simulationen sind begrenzt)</i>",
    "stats.no_plan_to_compare": "Noch keine Plandaten zum Vergleichen.",
    "stats.cheaper": "günstiger",
    "stats.dearer": "teurer",
    "stats.the_same": "gleich",
    "stats.delta_detail": "{verdict} als der gespeicherte Plan ({planned} → {edited}&nbsp;{currency}, geschätzt)",
    "stats.delta_detail_same": "gleich wie der gespeicherte Plan ({planned} → {edited}&nbsp;{currency}, geschätzt)",
    "time.tomorrow": "{time} morgen",
    "time.on_weekday": "{time} am {weekday}",
    "setup.not_published": "Die Anlagenbeschreibung wurde noch nicht veröffentlicht. Sie erscheint mit den Plan-Sensoren, nachdem die Integration geladen ist.",
    "setup.editing_hint": "Zieh ein Kästchen, um es zu verschieben, zieh einen Anschluss, um zwei Kästchen zu verbinden, oder klicke auf eine Leitung, um sie zu entfernen. Nur eine Zeichnung, die einem unterstützten Aufbau entspricht, kann gespeichert werden.",
    "setup.assign_hint": "Klicke auf einen Sensor, um ihn zuzuweisen oder zu löschen. Ein leerer Platz ist ein Sensor, den diese Anlage nutzen könnte, aber nicht hat; er wird absichtlich angezeigt.",
    "setup.done_editing": "Bearbeitung beenden",
    "setup.edit_layout": "Aufbau bearbeiten",
    "setup.save_layout": "Aufbau speichern",
    "setup.undo_layout": "Rückgängig",
    "setup.undo_layout_aria": "Änderungen verwerfen und zum verwendeten Aufbau zurückkehren, im Editor bleiben",
    "setup.tidy_layout": "Aufräumen",
    "setup.tidy_layout_aria": "Die Kästchen wieder ordentlich in ihren Spalten anordnen",
    "setup.verdict_match": "Entspricht {label}.",
    "setup.verdict_req": "{label} – {requirement}.",
    "setup.verdict_not_modelled": "{label} – bekannt, aber noch nicht modelliert, daher nicht auswählbar.",
    "setup.verdict_needs": "{label} – benötigt {requirement}.",
    "setup.verdict_cannot_store": "{label} – die aktuelle Konfiguration kann diesen Aufbau nicht speichern.",
    "setup.no_catalog": "Für dieses System wurde kein Aufbaukatalog veröffentlicht.",
    "setup.verdict_no_match": "Kein unterstützter Aufbau passt. Am nächsten: {label}.",
    "setup.verdict_extra_edges": "Nicht enthalten: {edges}.",
    "setup.verdict_missing_edges": "Fehlt: {edges}.",
    "setup.saved_reloading": "{label} gespeichert. Wird neu geladen …",
    "setup.svg_aria": "Konfigurierte Anlage",
    "setup.pipe_remove_aria": "{label} – Eingabe oder Entf drücken, um diese Verbindung zu entfernen",
    "setup.box_move_aria": "{label} – Pfeiltasten verschieben dieses Kästchen, Eingabe startet eine Verbindung zu einem anderen Kästchen",
    "setup.box_connect_from_aria": "{label} – Verbindung wird hergestellt; Eingabe auf einem anderen Kästchen verbindet es, Escape bricht ab",
    "places.heat_pump": "Wärmepumpe",
    "places.buffer_tank": "Pufferspeicher",
    "places.mixing_valve": "Mischventil",
    "places.upper_zone": "Obergeschoss",
    "places.lower_zone": "Untergeschoss",
    "places.wood_tank": "Holzspeicher",
    "places.wood_valve": "Holz-Mischventil",
    "places.dhw_tank": "Warmwasserspeicher",
    "places.slab_shunt": "Estrich-Beimischung",
    "setup.box_hp_tank": "Wärmepumpenspeicher",
    "setup.box_buffer_tank": "Pufferspeicher",
    "setup.box_system_water": "Systemwasser",
    "setup.box_4way_valve": "4-Wege-Mischventil",
    "setup.box_mixing_valve": "Mischventil",
    "setup.box_outside": "Außen",
    "setup.box_heat_pump": "Wärmepumpe",
    "setup.box_wood_tank": "Holzkesselspeicher ({v} L)",
    "setup.wood_caption": "modelliert als Wärmeeintrag in den Wärmepumpenspeicher",
    "setup.buffer_stores": "speichert bis zu {t} °C",
    "setup.buffer_too_small": "zu klein zum Speichern",
    "setup.no_valve_caption": "kein Mischventil: Abgabe wird nicht gedrosselt",
    "setup.box_dhw_tank": "Warmwasserspeicher",
    "setup.dhw_combi_caption": "im Pufferspeicher bereitet (Kombi)",
    "setup.dhw_coil_caption": "wird über eine Holzspeicher-Wendel nachgeladen",
    "setup.dhw_coil_preheats": "wärmt das Leitungswasser vor",
    "setup.dhw_coil_off": "Wendel konfiguriert, nicht modelliert",
    "setup.dhw_coil_off_why": "benötigt den Zwei-Speicher-Aufbau",
    "setup.dhw_coil_none": "keine Warmwasser-Wendel",
    "setup.dhw_coil_none_why": "nur Holzwärme",
    "setup.box_upper_floor": "Obergeschoss",
    "setup.box_house": "Haus",
    "setup.box_lower_floor": "Untergeschoss (Estrich)",
    "setup.box_lower_floor_radiators": "Untergeschoss (Heizkörper)",
    "setup.unavailable": "nicht verfügbar",
    "setup.source_weather": "Wettervorhersage",
    "setup.not_configured": "nicht konfiguriert",
    "setup.click_to_assign_title": "{label} – zum Zuweisen klicken",
    "setup.unset_count": "{n} optionale Eingänge nicht gesetzt",
    "setup.unset_count_one": "1 optionaler Eingang nicht gesetzt",
    "setup.fold_show": "Die {n} nicht gesetzten Eingänge anzeigen",
    "setup.fold_hide": "Die {n} nicht gesetzten Eingänge ausblenden",
    "setup.configure": "Konfigurieren",
    "setup.configure_page": "Konfigurieren: {page}",
    "setup.configure_dest": "„Konfigurieren“ öffnet diese Integration unter Einstellungen → Geräte & Dienste. Home Assistant hat keinen Link direkt auf eine Optionsseite, wähle dort daher Konfigurieren → {find} (oder die passende Gruppe) → die auf der Schaltfläche genannte Seite.",
    "setup.page_find_setting": "Einstellung finden",
    "setup.type_outside": "Außenluft",
    "setup.type_heat_source": "Wärmequelle",
    "setup.type_valve": "Mischventil",
    "setup.type_store": "Wärmespeicher",
    "setup.type_hot_water": "Warmwasserspeicher",
    "setup.type_coil": "Wärmespeicher mit Warmwasser-Wendel",
    "setup.type_coil_off": "Wärmespeicher mit nicht modellierter Warmwasser-Wendel",
    "setup.type_radiator": "Heizkörperkreis",
    "setup.type_slab": "Fußbodenheizungskreis (Estrich)",
    "setup.page_entities": "Sensoren und Entitäten",
    "setup.page_entities_pump": "Wärmepumpen-Telemetrie",
    "setup.page_building": "Heizsystem und Wärmespeicher",
    "setup.page_hot_water_tank": "Warmwasserspeicher und Zulauf",
    "setup.picker_aria": "Entität für {slot}",
    "setup.picker_none": "(nicht konfiguriert)",
    "setup.assign": "Zuweisen",
    "setup.cancel": "Abbrechen",
    "setup.picker_count": "{n} passende {domains}-Entitäten.",
    "setup.picker_filter_placeholder": "Tippen, um die Liste einzugrenzen …",
    "setup.picker_filter_aria": "Entitäten für {slot} filtern",
    "setup.picker_showing": "{n} von {total} angezeigt – tippe, um einzugrenzen.",
    "setup.picker_no_match": "Nichts passt zu „{q}“.",
    "setup.picker_missing": "derzeit nicht verfügbar",
    "setup.confirm_clear": "Bestätigen: diesen Sensor löschen",
    "setup.confirm_clear_hint": "Dies entfernt {entity} aus „{label}“ und lädt die Integration neu. Drücke zum Bestätigen erneut auf Zuweisen.",
    "setup.assigned_reloading": "{entity} zugewiesen. Wird neu geladen …",
    "setup.cleared_reloading": "Gelöscht. Wird neu geladen …",
    "setup.manual_setpoint": "Manueller Sollwert (°C)",
    "setup.manual_setpoint_aria": "Manueller Ventil-Sollwert in Grad Celsius",
    "setup.manual_setpoint_hint": "Wird verwendet, wenn kein Zielsensor zugewiesen ist. 0 verwendet die Obergrenze des Komfortbereichs.",
    "setup.setpoint_reloading": "Sollwert {n} °C. Wird neu geladen …",
    "errors.not_connected": "Nicht mit Home Assistant verbunden.",
    "errors.invalid_window_time": "Das Zeitfenster „{window}“ ist keine gültige Zeit.",
    "errors.day_start_equals_end": "Der Heiztag beginnt und endet zur selben Stunde, sodass es gar keine Komfortzeit gäbe.",
    "errors.could_not_apply": "Anwenden nicht möglich: {err}",
    "errors.could_not_clear": "Aufheben nicht möglich: {err}",
    "errors.could_not_save": "Speichern nicht möglich: {err}",
    "errors.could_not_simulate": "Simulieren nicht möglich: {err}",
    "errors.no_answer": "Keine Antwort vom Optimierer.",
    "errors.could_not_save_layout": "Aufbau konnte nicht gespeichert werden: {err}",
    "errors.could_not_assign": "Zuweisen nicht möglich: {err}",
    "errors.diag_space": "Raumheizung",
    "errors.diag_dhw": "Warmwasser",
    "errors.no_plan_data": "Noch keine Plandaten verfügbar.",
    "errors.diag_not_found": "{label}: keine Entität gefunden. Gesucht wurde <code>{id}</code>. Prüfe die Entitäts-ID unter Entwicklerwerkzeuge &gt; Zustände und setze <code>{kind}_entity</code> in der Kartenkonfiguration.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> ist {state}.",
    "errors.diag_no_forecast": "{label}: <code>{id}</code> hat noch kein Prognose-Attribut. Es erscheint nach dem ersten Optimierungslauf.",
    "errors.diag_empty_forecast": "{label}: <code>{id}</code> hat eine leere Prognose veröffentlicht.",
    "errors.diag_out_of_window": "{label}: <code>{id}</code> hat {n} Punkte, aber keiner liegt im gewählten Zeitfenster.",
    "errors.cfg_not_object": "heatpump-optimizer-card: Konfiguration muss ein Objekt sein",
    "errors.cfg_space_entity": "heatpump-optimizer-card: 'space_entity' muss eine Entitäts-ID als Zeichenkette sein",
    "errors.cfg_dhw_entity": "heatpump-optimizer-card: 'dhw_entity' muss eine Entitäts-ID als Zeichenkette sein",
    "errors.cfg_solar_entity": "heatpump-optimizer-card: 'solar_entity' muss eine Entitäts-ID als Zeichenkette sein",
    "errors.cfg_what_if": "heatpump-optimizer-card: 'what_if' muss true oder false sein",
    "errors.cfg_hours": "heatpump-optimizer-card: 'hours' muss eine Zahl zwischen 1 und 168 sein",
    "errors.cfg_title": "heatpump-optimizer-card: 'title' muss eine Zeichenkette sein",
    "errors.cfg_series": "heatpump-optimizer-card: 'series' muss eine Map sein",
    "errors.cfg_series_unknown": "heatpump-optimizer-card: unbekannte Serie '{k}' in 'series'",
    "errors.cfg_series_visibility": "heatpump-optimizer-card: Sichtbarkeit der Serie '{k}' muss true oder false sein",
    "errors.cfg_show_stats": "heatpump-optimizer-card: 'show_stats' muss true oder false sein",
    "errors.cfg_show_boost": "heatpump-optimizer-card: 'show_boost' muss true oder false sein",
    "headline.savings": "Voraussichtliche Einsparung",
    "headline.savings_title": "Geschätzte Einsparung des aktuellen Plans gegenüber unoptimiertem Heizen.",
    "headline.savings_caveat": "ggü. unoptimiertem Heizen",
    "headline.score": "Optimierungswert",
    "headline.score_title": "Wie gut die gesamte Anlage eingerichtet ist und läuft, 0–100.",
    "headline.score_click_hint": "Klicken, um zu sehen, woraus sich der Wert zusammensetzt.",
    "score.part_overall": "Der Durchschnitt aus den Werten von Wärmepumpe und Betrieb, soweit Belege vorliegen. Der Hauswert wird angezeigt, geht aber nicht in den Durchschnitt ein. Kein eigener Wert.",
    "score.part_envelope": "Haus: der Wärmeverlust der Gebäudehülle in W/K, um die thermische Masse korrigiert, im Vergleich zu dem, was für den konfigurierten Haustyp und das Baujahr typisch ist. 50 ist typisch für diesen Typ und dieses Baujahr; darüber ist dichter, darunter undichter. Nie 0 – das gibt es nur bei fehlenden Daten.",
    "score.part_machine": "Wärmepumpe: die gemessene Leistungszahl (COP) – abgegebene Wärme pro kWh Strom, aus einem Wärmemengenzähler über einem Leistungszähler, keiner davon eine Schätzung – in jedem 3-°C-Außentemperaturband im Vergleich zur eigenen Historie der Wärmepumpe in diesem Band. 100 bedeutet Übereinstimmung mit der Historie; jeder Punkt darunter ist ein anhaltendes COP-Defizit (siehe die COP-Zustandsdiagnose). Ein Band wird überwacht, sobald es 20 Messwerte enthält; noch keine Note heißt, dass kein Band so weit ist – keine Null. Ohne gemessenen Wärmewert gibt es gar keine Note.",
    "score.part_operation": "Betrieb: ob der Plan in den günstigen Stunden einkauft. Die Energie jedes Tages wird mit dem flachen Mittel-Spotpreis dieses Tages verglichen – 20 % unter dem Flachpreis einzukaufen ergibt 100, auf oder über dem Flachpreis 0 – und die Note mittelt die letzten Tage. Keine Note heißt, dass noch kein bepreister Tag bewertet wurde – keine Null.",
    "score.no_evidence": "Noch keine Belege – keine Null.",
    "score.reason_no_house_model": "Kein Hausmodell: thermische Masse oder Wärmeverlust ist nicht konfiguriert.",
    "score.reason_heat_loss_learning": "Der Wärmeverlust des Hauses wird noch gelernt.",
    "score.reason_heat_loss_refit_disagrees": "Der gelernte Wärmeverlust weicht von den letzten Tagen ab; eine Neuanpassung steht zur Verfügung.",
    "score.reason_cop_watch_learning": "Noch nicht genug COP-Daten, um die Wärmepumpe zu überwachen.",
    "score.reason_cop_unmeasurable": "Die Leistungszahl (COP) lässt sich in dieser Installation nicht messen, daher wird die Wärmepumpe nicht bewertet: Nötig sind ein Wärmemengenzähler oder ein Wärmeleistungszähler am Heizkreis und ein Leistungszähler, keiner davon eine Schätzung.",
    "score.reason_no_scored_day": "Warten auf den ersten bewerteten Tag.",
    "score.reason_free_price_reset": "Zurückgesetzt nach einer Reihe von Tagen mit kostenlosem Strom; warten auf einen bepreisten Tag.",
    "score.reason_first_scored_day": "Warten auf den ersten bewerteten Tag.",
    "score.label_envelope": "Haus",
    "score.driver_loss_vs_typical": "konfigurierter Wärmeverlust im Vergleich zum Typischen für Typ und Baujahr",
    "score.driver_learned_heat_loss": "gelernter Wärmeverlust im Vergleich zum konfigurierten",
    "score.driver_thermal_mass": "Korrektur der thermischen Masse",
    "score.driver_typical": "typisch für Typ und Baujahr",
    "score.driver_cop_shortfall": "COP unter der eigenen Historie",
    "score.driver_cheap_hours": "Energie unter dem Tagesmittelpreis eingekauft",
    "score.driver_dear_hours": "Energie über dem Tagesmittelpreis eingekauft",
    "score.driver_earlier_days": "Tage, die bewertet wurden, bevor diese Einflussgrößen erfasst wurden",
    "score.driver_typical_machine": "entspricht der eigenen COP-Historie",
    "score.driver_typical_operation": "zum flachen Tagesmittelpreis eingekauft",
    "score.evidence_bands": "Messwerte pro Außentemperaturband, {required} nötig: {bands}",
    "score.evidence_band": "{lo} bis {hi} °C: {n} Messwerte",
    "score.evidence_band_dhw": "{lo} bis {hi} °C Warmwasser: {n} Messwerte",
    "score.evidence_empty": "noch keine COP-Messwerte",
    "score.evidence_frozen": "{n} abgelehnt, während das Lernen eingefroren war",
    "score.label_machine": "Wärmepumpe",
    "score.label_operation": "Betrieb",
    "headline.savings_pct": "({pct} %)",
    "fold.narrative_title": "Plan nach Grund",
    "fold.narrative_total": "{kwh} kWh · {cost} insgesamt",
    "fold.hint": "Klicken, um die Details ein- oder auszublenden.",
    "whynow.title": "Warum jetzt",
    "whynow.metric":
      "Die Gründe, die den Plan dieser Stunde bestimmen. Jede Zeile ist ein Grund: Der Pfeil zeigt, ob er die Wärmepumpe zum Laufen oder zum Pausieren drängt, und der Prozentwert ist sein Anteil am gesamten Einfluss in dieser Stunde. Ein hoher Anteil bedeutet, dass dieser Grund am stärksten drängt; der Plan wägt alle Stunden des Tages gegeneinander ab, daher kann die Wärmepumpe in dieser Stunde trotzdem das Gegenteil tun. Keine Daten bedeutet, dass der Optimierer für diese Stunde noch keinen Plan hat, zum Beispiel vor der ersten Berechnung oder solange die Preisprognose fehlt.",
    "whynow.no_data": "Keine Daten",
    "whynow.all_neutral": "Derzeit wirkt kein Grund.",
    "whynow.dir_run": "drängt zum Laufen",
    "whynow.dir_idle": "drängt zum Pausieren",
    "whynow.dir_neutral": "derzeit ohne Einfluss",
    "whynow.weight": "{sign}{w} %",
    "whynow.driver_price_rank": "Preisrang",
    "whynow.explain_price_rank":
      "Wie günstig dieses Zeitfenster im Vergleich zum Rest des Plans ist: Das günstigste Zeitfenster drängt voll zum Laufen, das teuerste zum Pausieren.",
    "whynow.driver_comfort_floor": "Komfortuntergrenze",
    "whynow.explain_comfort_floor":
      "Wie weit der Raum von der Mitte seines Komfortbereichs entfernt ist, oberhalb der Komfortuntergrenze: Unterhalb der Mitte drängt es zum Laufen, darüber zum Pausieren.",
    "whynow.driver_room_lift": "Raumanhebung",
    "whynow.explain_room_lift":
      "Wie weit ein Raum unter seiner Zieltemperatur die Komfortuntergrenze in diesem Zeitfenster anhebt; sie drängt immer nur zum Laufen.",
    "whynow.driver_mold_guard": "Schimmelschutz",
    "whynow.explain_mold_guard":
      "Wie weit der Schimmelschutz die niedrigste zulässige Temperatur in diesem Zeitfenster über das Komfortminimum anhebt; er drängt immer nur zum Laufen.",
    "whynow.driver_away": "Abwesenheit",
    "whynow.explain_away":
      "Wie weit der Abwesenheitsmodus oder das Feiertagsprofil die niedrigste zulässige Temperatur absenkt; er drängt immer nur zum Pausieren.",
    "whynow.driver_forecast": "Prognose",
    "whynow.explain_forecast":
      "Das Wetter dieses Zeitfensters im Vergleich zu den nächsten 8 Stunden: Kälter, windiger oder nasser in Zukunft drängt jetzt zum Laufen, mehr Sonne in Zukunft zum Pausieren.",
    "tiles.price_now": "Preis jetzt",
    "tiles.planned": "Geplante Heizung",
    "tiles.planned_title": "Strom, den der aktuelle Plan über seinen Horizont zum Heizen verbraucht.",
    "tiles.cost": "Plankosten",
    "tiles.cost_title": "Was der Strom des aktuellen Plans über seinen Horizont kostet.",
    "tiles.indoor": "Innen",
    "status.heating_space": "Heizt Räume",
    "status.heating_dhw": "Heizt Warmwasser",
    "status.heating_both": "Heizt Räume+Warmwasser",
    "status.external_heat": "Fremdwärme erkannt",
    "status.external_heat_title": "Etwas anderes als die Wärmepumpe heizt die Speicher. Geplantes Heizen wird zurückgehalten, solange sie warm genug bleiben.",
    "status.idle": "Leerlauf",
    "status.stale": "Plan veraltet",
    "status.stale_title": "Seit mehr als {minutes} min kein neuer Plan. Im Automatik- und Sparmodus läuft die Wärmepumpe auf ihrer eigenen Kurve, bis eine Berechnung gelingt.",
    "status.fallback": "Rückfall: eigene Kurve der Wärmepumpe",
    "status.fallback_title": "Die Integration hat noch keinen Plan, daher läuft die Wärmepumpe auf ihrer eigenen Kurve.",
    "status.manual": "Manueller Plan bis {time}",
    "status.manual_open": "Manueller Plan",
    "slots.slot_aria": "{lane} {start}–{end}. Eingabe für Aktionen, Entf zum Entfernen.",
    "slots.lane_aria": "Spur {lane}. Eingabe drücken, um einen Slot hinzuzufügen.",
    "slots.group_aria": "{lane} {times}. Eingabe oder Entf, um einen Slot zu wählen.",
    "editor.title": "Titel",
    "editor.space_entity": "Plan-Sensor Raumheizung",
    "editor.dhw_entity": "Plan-Sensor Warmwasser",
    "editor.solar_entity": "Sensor Sonneneinstrahlung",
    "editor.hours": "Anzuzeigende Stunden",
    "editor.what_if": "Zeitplan-Editor anzeigen",
    "editor.show_stats": "Kennzahlen im Kopfbereich anzeigen",
    "editor.show_boost": "Boost-Steuerung anzeigen",
    "editor.currency": "Währung",
    "editor.series": "Standardmäßig angezeigte Serien",
  },

  fi: {
    "header.default_title": "Lämpöpumpun suunnitelma",
    "header.enlarge": "Suurenna",
    "header.enlarge_chart": "Suurenna kaavio",
    "header.tab_plan": "Suunnitelma",
    "header.tab_setup": "Asennus",
    "header.tab_savings": "Säästöt",
    "header.tab_advisor": "Neuvoja",
    "header.tab_health": "Kunto",
    "health.inputs": "Syötteet",
    "health.plan": "Suunnitelma",
    "health.learning": "Oppii vielä",
    "health.checklist": "Ensimmäisen suunnitelman tarkistuslista",
    "health.fresh": "Tuore",
    "health.stale": "Vanhentunut",
    "health.p_unavailable": "Ei saatavilla",
    "health.p_missing_entity": "Entiteettiä ei löydy",
    "health.p_not_numeric": "Ei ole luku",
    "health.p_implausible": "Arvoalueen ulkopuolella",
    "health.p_unknown_value": "Tunnistamaton tila",
    "health.p_not_boolean": "Ei kyllä/ei-arvo",
    "health.p_unknown_unit": "Tuntematon yksikkö",
    "health.p_no_flow": "Ei virtausta käydessä",
    "health.p_not_configured": "Ei määritetty",
    "health.ago": "{age} sitten",
    "health.limit": "raja {limit}",
    "health.no_age": "ei lukemaa",
    "health.pill_ok": "Kaikki syötteet tuoreita",
    "health.pill_one": "1 syöteongelma",
    "health.pill_other": "{n} syöteongelmaa",
    "health.solved": "Ratkaistu {age} sitten",
    "health.next_solve": "Seuraava ratkaisu {age} kuluttua",
    "health.next_due": "Seuraava ratkaisu erääntyy nyt",
    "health.steps": "{n} vaihetta",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Poissaolon ilmaisin",
    "health.input_buffer_room_temp_entity": "Puskurivaraajan ympäristön lämpötila-anturi",
    "health.input_buffer_tank_temp_entity": "Puskurivaraajan lämpötila-anturi",
    "health.input_buffer_tank_temp_entity_system_water": "Järjestelmän veden lämpötila-anturi",
    "health.input_compressor_freq_entity": "Kompressorin taajuusentiteetti",
    "health.input_dhw_disinfection_switch_entity": "Pumpun desinfiointikytkin",
    "health.input_dhw_inlet_entity": "Kylmän veden tuloanturi",
    "health.input_dhw_setpoint_entity": "Lämpöpumpun käyttöveden asetusarvoentiteetti",
    "health.input_dhw_temp_entity": "Käyttövesivaraajan lämpötila-anturi",
    "health.input_external_heat_entity": "Pesän tai savukaasun anturi",
    "health.input_hybrid_source_cost_entity": "Hintaentiteetti",
    "health.input_hybrid_source_availability_entity": "Kausikytkin",
    "health.input_floor_return_temp_entity": "Lattia- tai patteripiirin paluuveden lämpötila-anturi",
    "health.input_floor_return_temp_entity_floor": "Lattialämmityksen paluuveden lämpötila-anturi",
    "health.input_floor_return_temp_entity_radiators": "Patteripiirin paluuveden lämpötila-anturi",
    "health.input_flow_meter_entity": "Vesivirtausanturi",
    "health.input_house_flow_meter_entity": "Talon lämmityspiirin virtausanturi",
    "health.input_house_supply_temp_entity": "Talon lämmityspiirin menoveden lämpötila",
    "health.input_house_return_temp_entity": "Talon lämmityspiirin paluuveden lämpötila",
    "health.input_grid_fee_entity": "Reaaliaikainen maksuanturi",
    "health.input_heat_pump_backup_heater_entity": "Tilalämmityksen lisälämmitin",
    "health.input_heat_pump_duty_entity": "Käynnissä oleva toiminto",
    "health.input_heat_pump_capacity_limited_entity": "Kapasiteetti rajoitettu (yötila)",
    "health.input_heat_pump_cop_entity": "Lämpöpumpun COP-anturi",
    "health.input_heat_pump_defrost_entity": "Sulatus",
    "health.input_heat_pump_dhw_booster_entity": "Käyttövesivaraajan tehostin",
    "health.input_heat_pump_energy_entity": "Lämpöpumpun energiamittari",
    "health.input_heat_pump_fault_entity": "Vikahälytys",
    "health.input_heat_pump_heat_energy_entity": "Lämpöpumpun lämpöenergiamittari",
    "health.input_heat_pump_mode_entity": "Lämpöpumpun toimintatila",
    "health.input_space_hysteresis_entity": "Lämmityksen käynnistyshystereesi",
    "health.input_dhw_hysteresis_entity": "Lämpimän veden käynnistyshystereesi",
    "health.input_heat_pump_online_entity": "Pumppu verkossa",
    "health.input_heat_pump_power_entity": "Lämpöpumpun tehomittari",
    "health.input_heat_pump_return_temp_entity": "Paluuveden lämpötila",
    "health.input_heat_pump_supply_temp_entity": "Menoveden lämpötila",
    "health.input_heat_pump_switch_entity": "Lämpöpumpun on/off-kytkin",
    "health.input_heat_pump_thermal_power_entity": "Lämpöpumpun lämpötehomittari",
    "health.input_holiday_calendar_entity": "Lomaprofiilin kalenteri",
    "health.input_house_power_entity": "Koko talon tehomittari",
    "health.input_indoor_humidity_entity": "Sisäilman kosteusanturi",
    "health.input_indoor_temp_entity": "Sisälämpötila-anturi",
    "health.input_lower_floor_temp_entity": "Alakerran lämpötila-anturi",
    "health.input_mixing_valve_target_entity": "Venttiilin tavoiteanturi",
    "health.input_mixing_valve_write_entity": "Venttiilin ohjausentiteetti",
    "health.input_heat_curve_displace_entity": "Lämmityskäyrän siirtymäentiteetti",
    "health.input_outdoor_temp_entity": "Ulkolämpötila-anturi",
    "health.input_price_entity": "Hinta-anturi (Nord Pool tai vastaava)",
    "health.input_pv_export_price_entity": "Myyntikorvauksen entiteetti",
    "health.input_pv_production_entity": "Aurinkotuotannon anturi",
    "health.input_solar_radiation_entity": "Auringonsäteilyanturi",
    "health.input_space_circulation_pump_entity": "Lämmityksen kiertopumpun kytkin",
    "health.input_space_setpoint_entity": "Tilalämmityksen asetusarvoentiteetti",
    "health.input_space_setpoint_high_limit_entity": "Ohjaimen enimmäisasetusarvon anturi",
    "health.input_space_setpoint_low_limit_entity": "Ohjaimen vähimmäisasetusarvon anturi",
    "health.input_valve_outlet_temp_entity": "Lämpötila puun/lämpöpumpun sekoitusventtiilin jälkeen",
    "health.input_vvc_pump_entity": "Lämpimän veden kiertopumpun kytkin",
    "health.input_weather_entity": "Sääennuste",
    "health.input_wood_tank_bottom_entity": "Puuvaraajan alaanturi",
    "health.input_wood_tank_top_entity": "Puuvaraajan yläanturi",
    "health.learn_savings": "Säästöt tässä kuussa",
    "health.learn_savings_why": "Odotetaan ensimmäistä kuukautta, jolle on kirjattu säästöä",
    "health.learn_cop": "Lämpöpumpun COP",
    "health.learn_accuracy": "Ennusteen tarkkuus",
    "health.learn_accuracy_why": "Odotetaan ensimmäistä pisteytettyä jaksoa",
    "health.learn_score": "Optimointipisteet",
    "health.model": "Mitä malli on oppinut",
    "health.model_heat_loss": "Talon lämpöhäviö",
    "health.model_solar": "Auringon lämpö",
    "health.model_lower": "Alakerta",
    "health.model_tank": "Käyttövesivaraajan jäähtyminen",
    "health.model_cop": "Lämpöpumpun hyötysuhde",
    "health.model_gains": "Sisäiset lämpökuormat tunneittain",
    "health.model_house": "Talo",
    "health.model_lower_floor": "Alakerta",
    "health.model_from": "Opittu {n} näytteestä.",
    "health.model_estimate": "Edelleen asetusten arvio: ei vielä näytteitä.",
    "health.model_default": "Edelleen asetusten arvo: ei vielä näytteitä.",
    "health.model_learning": "Oppii: {n} näytettä noin {need} näytteestä.",
    "health.model_faster": "{what}: lämpöhäviö on {pct} % suurempi kuin asetusten arvio.",
    "health.model_slower": "{what}: lämpöhäviö on {pct} % pienempi kuin asetusten arvio.",
    "health.model_as_set": "{what}: lämpöhäviö vastaa asetusten arviota.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Ikkunakerroin {v}",
    "health.model_share": "{v} % koko talon arviosta",
    "health.model_per_hour": "{v} °C tunnissa",
    "health.model_cop_normal": "Normaali (COP-kerroin {v})",
    "health.model_cop_low": "Alle oman historiansa",
    "health.model_cop_fine": "Ei merkkejä heikkenemisestä.",
    "health.model_cop_alarm": "Se tuottaa vähemmän lämpöä kilowattituntia kohti kuin ennen; tarkista suodattimet, sulatus ja virtaus.",
    "health.model_gains_peak": "Ihmiset, ruoanlaitto ja laitteet tuottavat yhteensä {kw} kW noin klo {hh}:00.",
    "health.support_title": "Näyttääkö jokin olevan vialla?",
    "health.support_detail": "Lataa diagnostiikka -toiminto tallentaa tiedoston vikaraporttia varten: siinä on viimeisin diagnoosi, syötteiden tilat, nykyinen suunnitelma ja se, mitä malli on oppinut. Tunnisteet, nimet, henkilöt, kalenterit ja sijainnit on poistettu.",
    "health.act_diagnostics": "Lataa diagnostiikka",
    "health.check_price": "Hintalähde yhdistetty",
    "health.check_weather": "Sääennuste saatavilla",
    "health.check_indoor": "Sisälämpötila-anturi",
    "health.check_control": "Lämpöpumpun ohjaus yhdistetty",
    "health.check_power": "Tehomittari lämpöpumpussa: säästöt mitataan mallintamisen sijaan",
    "health.check_insight": "Jotkin lisätietoanturit ovat oletuksena pois päältä; Näytä listaa tämän integraation entiteetit, myös käytöstä poistetut, joissa voit ottaa ne käyttöön",
    "health.act_assign": "Liitä",
    "health.act_show": "Näytä",
    "health.input_other": "Syöte",
    "health.learner_waiting": "Odottaa: {why}.",
    "health.learner_wait_colder": "se oppii, kun ulkona on riittävän kylmä",
    "health.learner_wait_darker": "se oppii pimeinä tunteina",
    "health.learner_wait_sunnier": "se oppii auringonpaisteessa",
    "health.learner_frozen": "Tauolla tehostuksen jälkeen kunnes {time}.",
    "health.learner_frozen_any": "Tauolla tehostuksen ajan.",
    "health.learner_frozen_other": "Tauolla, kunnes sen syötteet ovat taas käyttökelpoisia.",
    "health.learner_waiting_any": "Odottaa olosuhteita, joissa se voi oppia.",
    "health.learner_counting": "Oppii: {pct} % tarvittavista näytteistä.",
    "health.learner_eta": "Noin {d} päivää, kunnes se on oppinut.",
    "health.learner_settling": "Arvo asettuu: {pct} %.",
    "health.learner_settling_any": "Arvo asettuu.",
    "health.model_unobservable": "Ei havaittavissa ilman tehomittaria.",
    "health.cop_measured": "Mitattu {age} sitten.",
    "health.cop_reason_heat_metered": "Mitattu lämpömittarilla.",
    "health.cop_reason_not_measurable": "COP:ia ei voi mitata tässä asennuksessa: lämpölukemaa ei ole, ja ilman sitä näytetty hyötysuhde on mallin oma. Lämpöenergiamittari tai lämpötehomittari, joka kattaa lämmityspiirin käyttövesi mukaan lukien, mittaisi sen.",
    "health.cop_reason_estimated_inputs": "COP:ia ei voi mitata tässä asennuksessa: teho- tai lämpölukema on pumpun oma arvio, joten lämpö jaettuna teholla on valmistajan mallin COP. Todellinen lämpömittari ja tehomittari käyttövesipiiri mukaan lukien mittaisivat sen.",
    "health.cop_reason_no_heat_reading": "Lämpömittari ei antanut käyttökelpoista lukemaa jaksolla.",
    "health.cop_reason_sensor": "Mitattu COP-anturilla.",
    "health.cop_reason_sensor_estimate": "COP:ia ei voi mitata tässä asennuksessa: COP-anturi on merkitty pumpun omaksi arvioksi. Se opettaa silti hyötysuhteen korjausta. Todellisesta lämpömittarista ja tehomittarista laskettu COP mittaisi sen.",
    "health.cop_reason_no_cop_reading": "COP-anturi ei antanut käyttökelpoista lukemaa jaksolla.",
    "health.cop_reason_cop_learning_off": "COP-korjauksen oppiminen on kytketty pois asetuksista.",
    "health.model_cop_map": "Oma kartta (COP-kerroin {v})",
    "health.cop_map_learns": "Suorituskykykartta on käytössä: opittava on yksi sen korjauskerroin, COP-kerroin.",
    "health.cop_map_fixed": "Oppiminen on kytketty pois: suunnitelma lukee COP:n suorituskykykartastasi määritetyllä COP-kertoimella, eikä mitään opita.",
    "health.cop_reason_awaiting_draw_evidence": "Odotetaan, seuraako tehonotto suunnitelmaa.",
    "health.cop_reason_no_electric_meter": "Tarvitaan teho- tai energiamittari lämpöpumppuun.",
    "health.cop_reason_no_measured_power": "Odotetaan teholukemaa lämpöpumpulta.",
    "health.cop_reason_learners_frozen": "Oppiminen on tauolla.",
    "health.cop_reason_duty_floor": "Lämpöpumppu kävi liian vähän jaksolla arvioitavaksi.",
    "health.cop_reason_frost_band": "Ohitettu pakkaskaistalla, jossa sulatus vääristää lukemaa.",
    "health.cop_reason_draw_distorted": "Jokin muu vääristi tehonottoa jaksolla.",
    "health.cop_reason_tracking_gate": "Pumpun tehonotto suunnitelmaan nähden poikkesi jaksolla yli 30 % viimeaikaisesta keskiarvostaan.",
    "health.cop_reason_draw_off_ask": "Tehonotto poikkesi siitä, mitä suunnitelma pyysi.",
    "health.cop_reason_blended_duty": "Tilojen lämmitys ja käyttövesi jakoivat jakson, joten kumpaakaan ei voi arvioida.",
    "health.cop_reason_modelled_cop": "Mallin oma hyötysuhde jaksolle oli käyttökelvoton (0,1 tai alle), joten vertailukohtaa ei ollut.",
    "health.cop_reason_observed_cop": "Mitattu hyötysuhde oli uskottavan alueen ulkopuolella.",
    "health.cop_reason_span_open": "Odotetaan mittarin jakson päättymistä.",
    "health.cop_reason_unaligned_meters": "Lämpö- ja tehomittareita ei luettu samoilla hetkillä.",
    "health.cop_reason_counter_reset": "Lämpömittarin laskuri nollattiin.",
    "health.cop_reason_counter_rollover": "Lämpömittarin laskuri pyörähti ympäri.",
    "health.cop_reason_counter_resolution": "Lämpömittarin laskuri on liian karkea jaksolle.",
    "health.cop_reason_span_too_long": "Mittarin jakso venyi liian pitkäksi käytettäväksi.",
    "health.metric_heat_loss": "Kuinka nopeasti talo menettää lämpöä, watteina sisä- ja ulkolämpötilan erotuksen astetta kohti. Suurempi arvo tarkoittaa vuotavampaa taloa; ilman näytteitä se on asetusten arvio.",
    "health.metric_solar": "Kuinka suuren osan auringon lämmöstä ikkunat päästävät sisään asetuksiin verrattuna. Yli 1 päästää enemmän; ilman näytteitä se on asetusten arvo.",
    "health.metric_lower": "Alakerran lämpöhäviö osuutena koko talon sitä koskevasta arviosta: asetusten arvo ja koko talon opittu korjaus. Yli 100 % menettää enemmän; ilman näytteitä se on 100 %.",
    "health.metric_tank": "Kuinka nopeasti käyttövesivaraaja jäähtyy, kun pumppu on pois päältä, °C tunnissa. Pienempi on paremmin eristetty; ilman näytteitä se on asetuksissa määritetty arvo.",
    "health.metric_cop": "Tuottaako lämpöpumppu yhä yhtä paljon lämpöä kilowattituntia kohti kuin ennen. Viiva tarkoittaa, ettei sitä seurata vielä.",
    "health.metric_gains": "Ihmisten, ruoanlaiton ja laitteiden tuottama lämpö tunneittain, kW, jonka suunnitelma laskee ilmaiseksi lämmöksi. Korkeammat palkit tarkoittavat enemmän ilmaista lämpöä; ilman näytteitä suunnitelma käyttää asetuksen tasaista sisäistä lämpökuormaa.",
    "health.debug_title": "Virheenjäljityksen keruu",
    "health.debug_off": "Pois. Kun vikaraportti sitä pyytää, Käynnistä tallentaa viikon jaksot diagnostiikkatiedostoon.",
    "health.debug_active": "Keräämässä: {rows} tietuetta toistaiseksi, noin {days} päivää jäljellä.",
    "health.debug_final": "Valmis, {rows} tietuetta. Lataa diagnostiikka, jotta säilytät ne.",
    "health.debug_confirm": "Uusi käynnistys hylkää valmistuneen keräyksen. Lataa ensin diagnostiikka säilyttääksesi sen ja paina sitten Käynnistä uudelleen.",
    "health.act_debug_start": "Käynnistä",
    "advisor.heading": "Anturit, jotka tarkentaisivat mallia",
    "advisor.empty": "Kaikki tämän järjestelmän valinnaiset lämpötila-anturit on jo määritetty.",
    "advisor.estimated": "arvioitu",
    "advisor.basis_history": "Arvio toistosta, jota ohjaa tämän asennuksen mitattu tehonotto.",
    "advisor.basis_config": "Arvio toistosta, jota ohjaavat määritetyt oletusarvot — mitattua tehonottoa ei ole vielä.",
    "advisor.spread_note": "Kuinka kauas toisistaan mallin omat lämpötilaennusteet voivat olla, kunnes tämä anturi kiinnittää ne.",
    "advisor.unpriced_heading": "Tämä arvio ei hinnoittele",
    "advisor.reason_weather_backed": "Ulkolämpötila tulee jo sääentiteetistä; tämä arvio ei voi hinnoitella paikallisen anturin tuomaa lisätarkkuutta.",
    "advisor.reason_state_estimate": "Syöttää tila-arviota, ei opittua mallin parametria.",
    "advisor.reason_no_clamped_parameter": "Sen oppijat sovittavat suureita, joille tällä arviolla ei ole mittausaluetta.",
    "advisor.act_hint": "Valitse anturi liittääksesi sen Asennus-sivulla.",
    "advisor.inbox_heading": "Kannattaa tehdä",
    "advisor.inbox_empty": "Ei tehtävää: suunnitelma on jo niin edullinen kuin asetuksesi sallivat.",
    "advisor.optin_heading": "Lisää neuvoja, kun otat käyttöön",
    "advisor.value_month": "≈ {value} {currency}/kk",
    "advisor.no_value": "ei arviota",
    "advisor.waiting": "Oppii vielä: {reason}",
    "advisor.unavailable": "Tämä neuvo ei ole nyt saatavilla",
    "advisor.gap_title": "Lisää {label}-anturi",
    "advisor.gap_detail": "Malli hinnoittelee puuttuvan anturin.",
    "advisor.act_assign": "Liitä anturi",
    "advisor.dhw_title": "Käyttöveden asetusarvo {from} → {to} °C",
    "advisor.dhw_detail": "Edullisin asetusarvo, joka silti kattaa suurimman kulutuksesi.",
    "advisor.valve_title": "Venttiilin tavoite {to} °C",
    "advisor.valve_detail": "Nyt {from} °C. {reason}",
    "advisor.act_apply": "Ota käyttöön",
    "advisor.act_settings": "Avaa asetukset",
    "advisor.degree_title": "Talon pitäminen asteen viileämpänä on edullisempaa",
    "advisor.degree_detail": "Asteen lämpimämpänä pitäminen maksaa {up} {currency}/kk enemmän ({days} päivän keskiarvo).",
    "advisor.degree_unsettled": "Ei vielä näytetä: viimeisten {days} päivän aikana asteen viileämpi ja asteen lämpimämpi eivät hinnoittuneet siinä järjestyksessä kuin lämmitys.",
    "advisor.act_degree": "Kokeile entä jos -vertailussa",
    "advisor.optin_degree": "Asteen hinta",
    "advisor.applied": "Venttiilin tavoitteeksi asetettu {to} °C.",
    "advisor.applied_setpoint": "Käyttöveden asetusarvoksi asetettu {to} °C.",
    "advisor.apply_failed": "Käyttöönotto ei onnistunut: {error}",
    "advisor.refit_title": "Käynnistä lämpöhäviömalli uudelleen arvolla {to} (nyt {from})",
    "advisor.refit_detail": "Sovitettu uudelleen {days} vakaan päivän ({pairs} jakson) perusteella viimeisimmän tehostuksen tai palautuksen jälkeen; epävarmuus noin ±{band} %. Mikään ei muutu, ennen kuin hyväksyt.",
    "advisor.refit_wait_title": "Lämpöhäviön uudelleensovitus odottaa",
    "advisor.refit_wait_detail": "Ennusteet ajautuvat pois. Uudelleensovitus vaatii {need} vakaata päivää todisteeksi; toistaiseksi {days}.",
    "advisor.restore_title": "Palauta malli ajalta {when}",
    "advisor.restore_detail": "Viimeisin tunnettu hyvä opittu tila, tallennettu ennen ajautumisen alkua.",
    "advisor.act_adopt": "Hyväksy uudelleensovitus",
    "advisor.act_restore": "Palauta",
    "advisor.restarted": "Opittu malli käynnistettiin uudelleen.",
    "advisor.optin_wood": "Puukattilan ajoitus",
    "advisor.optin_fuse": "Sulakekoko",
    "advisor.optin_frequency": "Kompressorin taajuus",
    "advisor.optin_sensor_off": "ota sitten sen anturi käyttöön entiteettiasetuksissa: se on oletuksena pois päältä",
    "advisor.step_tuning": "Määritä → Säästö, sähköverkko ja aurinko → Säästö vs. mukavuus",
    "advisor.step_building": "Määritä → Lämmitysjärjestelmä ja rakennus → Lämmitysjärjestelmä ja lämmönvarastointi",
    "advisor.step_grid": "Määritä → Säästö, sähköverkko ja aurinko → Sähköverkkotariffit ja sulakesuojaus → Verkon huipputariffi, sitten Säästö, sähköverkko ja aurinko → Sähköverkkotariffit ja sulakesuojaus → Sulake ja huippusuojat",
    "advisor.step_metering": "Määritä → Anturit ja lämpöpumppu → Teho- ja aurinkoanturit",
    "advisor.feedback_title": "Lisää lämpöpumpun teho-, energia-, taajuus- tai virtausanturi",
    "advisor.feedback_detail": "Ilman sitä suunnittelija ei näe, mitä pumppu todella ottaa, eikä luotettavaa arviota ole olemassa. Yksi riittää: {list}.",
    "advisor.feedback_power": "teho",
    "advisor.feedback_energy": "energia",
    "advisor.feedback_frequency": "kompressorin taajuus",
    "advisor.feedback_flow": "veden massavirta",
    "advisor.act_dismiss": "Hylkää",
    "setup.assistant_title": "Tekoälyavusteinen määritys",
    "setup.assistant_disclaimer": "Ehdotukset voivat olla virheellisiä. Tarkistat jokaisen muutoksen asetussivulla ennen tallennusta. Kopioitaessa ja liitettäessä vain anonymisoitu tiivistelmä poistuu Home Assistantista valitsemaasi avustajaan; mukavuus- tai käyttövesilämpötiloja ei ehdoteta koskaan.",
    "setup.assistant_btn_export": "Näytä mitä lähetetään",
    "setup.assistant_answer_ph": "Liitä avustajan hpo-suggest/1 JSON-vastaus tähän...",
    "setup.assistant_btn_validate": "Tarkista",
    "setup.assistant_btn_apply": "Käytä",
    "setup.assistant_stage_hint": "Käytä valmistelee ehdotuksen 5 minuutiksi ja avaa integraation asetukset — paina Määritä tarkistaaksesi ja tallentaaksesi. Kertakäyttöinen; yli 5 minuutissa vanhentunut tai muualla avattu ehdotus on käytettävä uudelleen.",
    "setup.assistant_col_setting": "Asetus",
    "setup.assistant_col_current": "Nykyinen",
    "setup.assistant_col_proposed": "Ehdotus",
    "setup.assistant_col_reason": "Perustelu",
    "setup.assistant_refused_head": "Hylätty",
    "setup.assistant_unchanged_head": "Jo ehdotetussa arvossa",
    "setup.assistant_empty": "Ei sovellettavia muutoksia.",
    "setup.assistant_applied": "Ehdotus valmisteltu 5 minuutiksi. Avataan asetukset — paina Määritä tarkistaaksesi ja tallentaaksesi.",
    "setup.assistant_err": "Avustajan toiminto epäonnistui: {err}",
    "savings.col_month": "Kuukausi",
    "savings.col_baseline": "Vertailukohta",
    "savings.col_actual": "Toteutunut",
    "savings.col_savings": "Säästöt",
    "savings.col_pct": "%",
    "savings.estimated": "arvioitu",
    "savings.old_basis": "vanha peruste",
    "savings.below_meter_floor": "säästöä ei ilmoiteta",
    "savings.meter_floor_note": "Säästöä ei ilmoiteta kuukaudelle, jonka vertailukohta käytti alle puolet mittarin kirjaamasta energiasta: näin alhainen vertailukohta on vika, ei säästö.",
    "savings.wood_not_counted": "polttopuuta ei laskettu",
    "savings.wood_note": "Säästö sisältää puusta saadun lämmön. Polttopuun kustannusta ei lasketa: sen hinta tai sitä arvioivat anturit puuttuvat.",
    "savings.wood_estimated": "Säästöstä vähennetään arvioitu polttopuukustannus.",
    "savings.hybrid_not_counted": "toista lähdettä ei laskettu",
    "savings.hybrid_note": "Säästö sisältää toisen lämmönlähteen lämmön. Sen kustannusta ei lasketa: hinta tai välin mallinnettu lämpö puuttuu.",
    "savings.hybrid_estimated": "Säästöstä vähennetään toisen lämmönlähteen polttoainekustannus.",
    "savings.empty": "Ei vielä päättyneitä säästökuukausia.",
    "receipt.closed": "{month} · suljettu",
    "receipt.saved": "Säästetty {amount} {unit} ({pct}) tavalliseen termostaattiin verrattuna",
    "receipt.col_line": "Rivi",
    "receipt.col_basis": "Peruste",
    "receipt.col_cost": "Kustannus",
    "receipt.line_spot": "Pörssisähkö",
    "receipt.line_grid_fee": "Verkon energiamaksu",
    "receipt.line_capacity": "Tehomaksu",
    "receipt.line_immersion": "Sähkövastus",
    "receipt.line_dhw_booster": "Varaajan lisävastus",
    "receipt.line_backup_heater": "Lisälämmitin",
    "receipt.line_wear": "Kompressorin kuluminen",
    "receipt.total": "Yhteensä",
    "receipt.not_priced": "ei hinnoiteltu",
    "receipt.peak": "huippu {kw} kW",
    "receipt.starts": "{n} käynnistystä",
    "receipt.covers": "Kattaa: {lines}. Säästölukema vertaa vain pörssihintaa ja kWh-kohtaista verkkomaksua.",
    "receipt.by_reason": "Mihin rahat menivät",
    "replay.title": "Eilen: suunnitelma todellisuutta vasten",
    "replay.promised": "Suunnitelman lupaama klo {time}",
    "replay.measured": "Mitattu",
    "replay.indoor": "Sisälämpötila",
    "replay.cost": "Kustannus",
    "replay.cost_unit": "{unit}, kumulatiivinen",
    "replay.summary_temp": "Sisälämpötila poikkesi lupauksesta keskimäärin {dev} °C.",
    "replay.summary_cost": "Se maksoi {measured} {unit}, kun luvattu oli {promised} {unit}.",
    "replay.no_meter": "Tehomittaria ei ole, joten kustannusta ei mitattu.",
    "header.close": "Sulje",
    "series.price": "Sähkön hinta",
    "series.dhw_slots": "Käyttöveden lämmitys",
    "series.space_slots": "Tilojen lämmitys",
    "series.actioned": "Toteutettu teho",
    "series.quiet_silent": "Hiljainen jakso",
    "series.quiet_off": "Pois-jakso",
    "tooltip.actioned": "Toteutettu",
    "series.outdoor": "Ulkolämpötila",
    "series.dhw_temp": "Käyttövesivaraajan lämpötila",
    "series.house_temp": "Talon lämpötila",
    "series.solar": "Auringon säteily",
    "series.heat_space": "Lämmön hinta, tilalämmitys",
    "series.heat_dhw": "Lämmön hinta, lämmin vesi",
    "series.heat_source": "Lämmön hinta, ulkoinen lähde",
    "series.heat_note": "Sähkön hinta ÷ suunniteltu COP askeleen alussa, ennen osakuormahäviöitä.",
    "series.heat_source_note": "Ulkoisen lämmönlähteen kustannus tuotettua kWh lämpöä kohti.",
    "series.heat_unit": "/kWh lämpöä",
    "wood.alert": "Puun poltto on edullisempaa kuin vähintään yksi jäljellä oleva lämpöpumpputunti.",
    "away.toggle": "Poissa",
    "away.return": "Paluu",
    "away.status_presence": "Poissa (läsnäolo)",
    "boost.dhw": "Käyttöveden tehostus",
    "boost.space": "Lämmityksen tehostus",
    "boost.pill": "{hours} h",
    "boost.start_dhw": "Tehosta käyttövettä {hours} tuntia",
    "boost.start_space": "Tehosta lämmitystä {hours} tuntia",
    "boost.starting": "Käynnistetään…",
    "boost.left": "{left} jäljellä · asti {time}",
    "boost.ending": "Lopetetaan…",
    "boost.running": "Käynnissä",
    "boost.extend": "+1 h",
    "boost.stop": "Pysäytä",
    "boost.blocked_dhw": "Käyttövesi on estetty; tehostus poistaa eston",
    "boost.blocked_space": "Tilojen lämmitys on estetty; tehostus poistaa eston",
    "boost.mode_on": "Tehostustila on päällä koko suunnitelman ajan",
    "boost.block": "Estä",
    "boost.block_sub": "Lämmitys, jäähdytys ja käyttövesi",
    "boost.block_sub_nodhw": "Lämmitys ja jäähdytys",
    "boost.start_block": "Estä {hours} tunniksi",
    "boost.free_dhw": "Käyttövettä ei ole estetty",
    "boost.free_space": "Lämmitystä ei ole estetty",
    "boost.held": "Pidätetty: {reason}",
    "boost.cooling_continues": "Jäähdytys jatkuu: menokytkintä ei ole määritetty",
    "boost.no_entry": "Kortti ei voi päätellä, mihin lämpöpumppuun se kuuluu, joten tehostusta ei lähetetty; lataa sivu uudelleen ja yritä uudelleen",
    "setup.tanks": "Varaajat",
    "setup.tank_dhw": "Käyttövesivaraaja",
    "setup.tank_wood": "Puuvaraaja",
    "series.upper_floor": "Yläkerta",
    "series.lower_floor": "Alakerta",
    "series.lower_floor_modelled": "Alakerta (mallinnettu)",
    "legend.multi_trace_title": "{label} ({unit}) — piirretty myös: {names}. Vie osoitin kaavion päälle nähdäksesi jokaisen käyrän.",
    "series.dhw_band": "Käyttövesi, odotettu virhe",
    "series.dhw_band_note": "Katkoviiva: mallin odotettu virhe, joka kasvaa kauemmas ennusteessa. Puuttuu, kunnes historiaa on riittävästi.",
    "series.dhw_band_note_floored": "Katkoviiva: mallin odotettu virhe, joka kasvaa kauemmas ennusteessa. Tarvejakson sisällä alareuna on rajattu jakson minimiin. Puuttuu, kunnes historiaa on riittävästi.",
    "plan.now": "nyt",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "Ei tilojen lämmitystä pumpun nykyisessä käyttötilassa: talokäyrä on suunnitelman lupaus, ei se, mitä pumppu toteuttaa.",
    "plan.estimated_prices": "arvioidut hinnat",
    "plan.zoom_out": "Loitonna",
    "plan.zoom_in": "Lähennä",
    "plan.show_whole_plan": "Näytä koko suunnitelma",
    "plan.history_loading": "Ladataan historiaa…",
    "plan.history_unavailable": "Näille antureille ei ole tallennettua historiaa — tallennus voi olla pois päältä, tai menneisyyttä ei koskaan tallennettu.",
    "plan.price_estimated": "Hinta on arvio, ei vielä julkaistu",
    "plan.shared_step_tooltip": "Jaettu vaihe: pumppu vuorottelee piirien välillä — käyttövesi ensin. Yhdistetty {kw} kW pysyy pumpun enimmäistehon alla.",
    "plan.shared_band_title": "Tilojen lämmitys ja käyttövesi jakavat nämä varttitunnit: pumppu vuorottelee piirien välillä jokaisen vaiheen sisällä, käyttövesi ensin. Niiden yhteenlaskettu teho ei koskaan ylitä lämpöpumpun enimmäistehoa — tämä on ajan jakamista, ei päällekkäistä varausta.",
    "reasons.comfort_floor": "Pidetään vähimmäislämpötila",
    "reasons.room_floor": "Nostetaan lattiaa huoneelle, joka on tavoitteensa alapuolella",
    "reasons.cheap_price": "Halvimmat tunnit",
    "reasons.preheat_weather": "Esilämmitys ennen kylmenevää säätä",
    "reasons.scheduled": "Pidetään talo tavoitelämpötilassa",
    "reasons.terminal_value": "Jätetään talo lämpimäksi ennustejakson yli",
    "reasons.solar_surplus": "Käytetään aurinkoylijäämää",
    "reasons.dhw_window": "Ladataan varaajaa käyttövesijakson aikana",
    "reasons.dhw_ready": "Valmistellaan varaajaa tarvejaksoa varten",
    "reasons.dhw_preheat": "Ladataan varaajaa käyttövesijaksojen ulkopuolella",
    "reasons.legionella": "Legionellakierto",
    "reasons.manual_plan": "Olet ajoittanut tämän",
    "reasons.pump_mode": "Keskeytetty pumpun käyttötilan takia (asetetaan laitteesta itsestään)",
    "reasons.pump_mode_dhw": "Ei käyttövettä: pumpun käyttötila -- asetetaan laitteesta itsestään -- ei voi lämmittää vettä (vain lämmitys tai jäähdytys). Vaihda laite tilaan, johon käyttövesi kuuluu.",
    "reasons.pump_mode_space": "Ei lämmitystä: pumpun käyttötila -- asetetaan laitteesta itsestään -- ei voi lämmittää huoneita (vain käyttövesi tai jäähdytys). Vaihda laite lämmitystilaan.",
    "reasons.idle": "Ei lämmitä",
    "reasons.boost": "Tehostus, jonka otit käyttöön",
    "reasons.block": "Esto, jonka otit käyttöön",
    "reasons.comfort_mode": "Mukavuustila, jonka valitsit",
    "reasons.system_identification": "Mitataan taloa (askelvastetesti)",
    "reasons.untagged": "Ei suunnitelman vaihetta, johon sen voisi liittää",
    "why.space_off": "Tilojen lämmitys pois",
    "why.dhw_off": "Käyttövesi pois",
    "why.both_off": "Tilojen lämmitys ja käyttövesi pois",
    "why.likely": "Todennäköisesti, koska:",
    "why.because": "Koska:",
    "why.sub_other": "toisella kanavalla on kapasiteettia",
    "why.sub_fuse": "sulakeraja rajoittaa lämmitystä",
    "why.sub_solar": "suunnitelma odottaa aurinkoa",
    "why.sub_dearer": "tämä tunti on kalliimpi kuin suunnitelman käyttämät tunnit",
    "why.sub_coasting": "lämpötila on alarajan yläpuolella, joten suunnitelma liukuu",
    "why.price_rank": "{price} {unit} kuuluu suunnitelman kalleimpaan {pct} % (halvin {min})",
    "why.coast_space": "talo liukuu varastoidulla lämmöllä {from}–{to}",
    "why.coast_dhw": "varaajaa lämmitettiin {from}–{to}",
    "why.next_space": "seuraava lämmitysajo on klo {time} hintaan {price} {unit}",
    "why.next_dhw": "seuraava käyttövesiajo on klo {time} hintaan {price} {unit}",
    "why.tank_above": "varaajan lämpötila on {temp} °C, käyttöveden vähimmäisrajan {min} °C yläpuolella",
    "why.solar_ahead": "aurinkoylijäämää, enintään {kw} kW, odotetaan alkaen {time}",
    "slots.lane_dhw": "Käyttövesi",
    "slots.lane_space": "Lämmitys",
    "slots.lane_wood": "Puu",
    "menu.remove_slot_dhw": "Poista tämä käyttövesijakso",
    "menu.remove_slot_space": "Poista tämä lämmitysjakso",
    "menu.add_slot_dhw": "Lisää käyttövesijakso tähän",
    "menu.add_slot_space": "Lisää lämmitysjakso tähän",
    "menu.remove_slot_at_dhw": "Poista käyttövesijakso {start}–{end}",
    "menu.remove_slot_at_space": "Poista lämmitysjakso {start}–{end}",
    "slots.no_plan_to_pin": "Ei vielä lukittavaa suunnitelmaa.",
    "slots.applying": "Otetaan käyttöön…",
    "slots.until_suffix": " asti {expiry}",
    "slots.pinned_result": "Lukittu{until}. Nämä jaksot säilytetään, ellei se veisi taloa tai varaajaa rajojensa alle.",
    "slots.clearing": "Tyhjennetään…",
    "slots.back_to_auto_result": "Takaisin automaattiseen suunnitteluun.",
    "slots.released_one": "{n} suunnitelman vaihe vapautettiin talon tai varaajan suojaamiseksi.",
    "slots.released_other": "{n} suunnitelman vaihetta vapautettiin talon tai varaajan suojaamiseksi.",
    "slots.pinned_status": "Jaksosi on lukittu{until}.",
    "whatif.todays_slots": "Tämän päivän jaksot",
    "whatif.slots_hint": "Vedä jaksoa sen kaistaa pitkin kaavion alareunassa siirtääksesi sitä, vedä reunasta muuttaaksesi sen kokoa tai napsauta kaistaa hiiren kakkospainikkeella lisätäksesi ja poistaaksesi jaksoja. Käyttöönotto lukitsee ne seuraaviksi {hours} tunniksi.",
    "whatif.zoom_limit_hint": "Lähennetty — muokkaus päättyy näkyvään reunaan. Vedä jaksoa reunaa vasten panoroidaksesi tai {button}.",
    "whatif.show_whole_plan_button": "näytä koko suunnitelma",
    "whatif.apply_plan": "Ota tämä suunnitelma käyttöön",
    "whatif.undo_changes": "Kumoa muutokseni",
    "whatif.back_to_auto": "Takaisin automaattiseen",
    "whatif.usual_schedule": "Tavallinen aikataulu",
    "whatif.schedule_hint": "Nämä ovat toistuvat tunnit, joiden mukaan optimoija suunnittelee joka päivä, ei vain tänään.",
    "whatif.heating_hours": "Lämmitystunnit",
    "whatif.day_from": "Päivä alkaen",
    "whatif.day_start_aria": "Lämmityspäivä alkaa",
    "whatif.day_to": "asti",
    "whatif.day_end_aria": "Lämmityspäivä päättyy",
    "whatif.setback_hint": "Näiden tuntien ulkopuolella käytetään yöpudotusta.",
    "whatif.dhw_windows": "Käyttövesijaksot",
    "whatif.window_start_aria": "Jakso {n} alkaa",
    "whatif.window_end_aria": "Jakso {n} päättyy",
    "whatif.remove": "Poista",
    "whatif.remove_window_aria": "Poista jakso {n}",
    "whatif.window_days_aria": "Jakson {n} päivät",
    "whatif.days_daily": "Joka päivä",
    "whatif.days_weekdays": "Arkipäivät",
    "whatif.days_weekend": "Viikonloppu",
    "whatif.days_monday": "Maanantai",
    "whatif.days_tuesday": "Tiistai",
    "whatif.days_wednesday": "Keskiviikko",
    "whatif.days_thursday": "Torstai",
    "whatif.days_friday": "Perjantai",
    "whatif.days_saturday": "Lauantai",
    "whatif.days_sunday": "Sunnuntai",
    "whatif.no_windows_hint": "Ei jaksoja: optimoija suunnittelee käyttöveden opitun käyttömallisi mukaan tai pitää sen valmiina ympäri vuorokauden, kun käyttöveden aikataulu on pois päältä.",
    "whatif.add_window": "+ Lisää jakso",
    "whatif.quiet_windows": "Hiljaiset jaksot",
    "whatif.quiet_hint": "Hiljainen rajoittaa kompressoria näinä tunteina. Pois tarkoittaa, ettei suunnitelma ajoita jaksolle tilojen lämmitystä eikä käyttövettä — mitään ylimääräistä ei kirjoiteta.",
    "whatif.quiet_action_silent": "Hiljainen",
    "whatif.quiet_action_off": "Pois",
    "whatif.quiet_action_aria": "Jakson {n} toiminto",
    "whatif.quiet_not_enforced": "ei pakoteta",
    "whatif.quiet_frac": "Hiljaisessa tilassa säilytettävä teho",
    "whatif.quiet_frac_note": "Tehon osuus on edelleen 1.0, joten hiljaiset rivit eivät rajoita mitään, ennen kuin pienennät sitä, ellei teho- tai kompressorin taajuuslukema aseta rajaa.",
    "whatif.add_quiet": "+ Lisää jakso",
    "whatif.no_quiet_hint": "Ei hiljaisia tai pois-jaksoja.",
    "whatif.wood": "Puulämmitys",
    "whatif.wood_liters": "Litraa",
    "whatif.add_wood_slot": "Lisää puujakso",
    "whatif.simulate": "Simuloi nämä jaksot",
    "whatif.save_schedule": "Tallenna aikatauluksi",
    "whatif.reset": "Palauta",
    "whatif.idle_status": "Muuta asetusta nähdäksesi, mitä se maksaisi. Simulointi ei muuta mitään; tallennus korvaa määrittämäsi aikataulun.",
    "whatif.temperatures": "Lämpötilat",
    "whatif.temperatures_hint": "Kuinka lämpimänä talo pidetään lämmityspäivän aikana ja kuinka viileäksi käyttövesivaraaja saa mennä tarvejakson sisällä. Molemmat hinnoitellaan samalla tavalla kuin yllä oleva aikataulu.",
    "whatif.comfort_temp": "Mukavuuslämpötila",
    "whatif.dhw_min": "Käyttöveden vähimmäislämpötila",
    "whatif.dhw_min_aria": "Käyttöveden vähimmäislämpötila",
    "whatif.cap_no_setpoint": "Rajattu arvoon {t}&nbsp;°C, riittävän kauas käyttöveden asetusarvon alapuolelle, jotta varaajalle jää toimintakaista.",
    "whatif.cap_with_setpoint": "Rajattu arvoon {t}&nbsp;°C: {band}&nbsp;°C:n kaista asetusarvon {setpoint}&nbsp;°C alapuolella, jotta varaajalla on liikkumavaraa sen sijaan, että se jahtaisi tavoitettaan.",
    "whatif.clamped_warning": "Tallennettu vähimmäisarvosi {a}&nbsp;°C on tuon rajan yläpuolella, joten liukusäädin näyttää {b}&nbsp;°C. Tallennus tallentaa pienemmän arvon.",
    "whatif.confirm_overwrite": "Vahvista: korvaa aikatauluni",
    "whatif.confirm_hint": "Tämä korvaa määrittämäsi lämmitystunnit, käyttövesijaksot ja lämpötilat ja lataa integraation uudelleen. Vahvista painamalla uudelleen.",
    "whatif.saving": "Tallennetaan…",
    "whatif.saved_result": "Tallennettu. Optimoija latautuu uudelleen ja suunnittelee uuden aikataulun mukaan.",
    "whatif.simulating": "Lasketaan, mitä se maksaisi…",
    "whatif.same_cost": "<b>Suunnilleen sama kustannus</b> kuin nykyisessä suunnitelmassa, {basis}.",
    "whatif.cheaper_per_month": "<b class=\"cheaper\">{amount} vähemmän kuukaudessa</b> kuin nykyinen suunnitelma, {basis}.",
    "whatif.dearer_per_month": "<b class=\"dearer\">{amount} enemmän kuukaudessa</b> kuin nykyinen suunnitelma, {basis}.",
    "whatif.basis_plans": "vakaassa tilassa",
    "whatif.basis_schedule": "arvio vuorokauden keskimääräisellä säällä ja hinnalla, joka ei sisällä optimoijan kuormansiirtoa",
    "whatif.min_room_temp": "Talon kylmin lämpötila: {t} °C",
    "whatif.min_dhw_temp": "Varaajan alin lämpötila: {t} °C",
    "whatif.compressor_starts_one": "{n} kompressorin käynnistys",
    "whatif.compressor_starts_other": "{n} kompressorin käynnistystä",
    "whatif.rate_limited": "<i>(edellinen arvio; simulointien määrä on rajoitettu)</i>",
    "stats.no_plan_to_compare": "Vertailtavaa suunnitelmatietoa ei ole vielä.",
    "stats.cheaper": "edullisempi",
    "stats.dearer": "kalliimpi",
    "stats.the_same": "sama",
    "stats.delta_detail": "{verdict} kuin tallennettu suunnitelma ({planned} → {edited}&nbsp;{currency}, arvio)",
    "stats.delta_detail_same": "sama kuin tallennettu suunnitelma ({planned} → {edited}&nbsp;{currency}, arvio)",
    "time.tomorrow": "huomenna klo {time}",
    "time.on_weekday": "{weekday} klo {time}",
    "setup.not_published": "Asennuksen kuvausta ei ole vielä julkaistu. Se tulee näkyviin suunnitelma-antureiden kanssa, kun integraatio on latautunut.",
    "setup.editing_hint": "Siirrä laatikkoa vetämällä, yhdistä kaksi laatikkoa vetämällä porttia tai poista putki napsauttamalla sitä. Vain tuettua asettelua vastaava piirros voidaan tallentaa.",
    "setup.assign_hint": "Napsauta mitä tahansa anturia liittääksesi tai tyhjentääksesi sen. Tyhjä paikka on anturi, jota tämä asennus voisi käyttää mutta jota sillä ei ole; se näytetään tarkoituksella.",
    "setup.done_editing": "Valmis",
    "setup.edit_layout": "Muokkaa asettelua",
    "setup.save_layout": "Tallenna asettelu",
    "setup.undo_layout": "Kumoa",
    "setup.undo_layout_aria": "Kumoa muutokset ja palaa käytössä olevaan asetteluun jäämällä editoriin",
    "setup.tidy_layout": "Siisti",
    "setup.tidy_layout_aria": "Järjestä laatikot siististi takaisin sarakkeisiinsa",
    "setup.verdict_match": "Vastaa: {label}.",
    "setup.verdict_req": "{label} — {requirement}.",
    "setup.verdict_not_modelled": "{label} — tunnettu mutta ei vielä mallinnettu, joten sitä ei voi valita.",
    "setup.verdict_needs": "{label} — vaatii: {requirement}.",
    "setup.verdict_cannot_store": "{label} — nykyinen määritys ei voi tallentaa tätä asettelua.",
    "setup.no_catalog": "Tälle järjestelmälle ei ole julkaistu asetteluluetteloa.",
    "setup.verdict_no_match": "Mikään tuettu asettelu ei täsmää. Lähin: {label}.",
    "setup.verdict_extra_edges": "Ei siinä: {edges}.",
    "setup.verdict_missing_edges": "Puuttuu: {edges}.",
    "setup.saved_reloading": "Tallennettu: {label}. Ladataan uudelleen…",
    "setup.svg_aria": "Määritetty järjestelmä",
    "setup.pipe_remove_aria": "{label} — poista tämä yhteys painamalla Enter tai Delete",
    "setup.box_move_aria": "{label} — nuolinäppäimet siirtävät tätä laatikkoa, Enter aloittaa yhteyden toiseen laatikkoon",
    "setup.box_connect_from_aria": "{label} — yhdistetään; yhdistä painamalla Enter toisen laatikon kohdalla, peruuta painamalla Escape",
    "places.heat_pump": "Lämpöpumppu",
    "places.buffer_tank": "Puskurivaraaja",
    "places.mixing_valve": "Sekoitusventtiili",
    "places.upper_zone": "Yläkerta",
    "places.lower_zone": "Alakerta",
    "places.wood_tank": "Puuvaraaja",
    "places.wood_valve": "Puun sekoitusventtiili",
    "places.dhw_tank": "Käyttövesivaraaja",
    "places.slab_shunt": "Laatan shunttiventtiili",
    "setup.box_hp_tank": "Lämpöpumppuvaraaja",
    "setup.box_buffer_tank": "Puskurivaraaja",
    "setup.box_system_water": "Järjestelmän vesi",
    "setup.box_4way_valve": "4-tie-sekoitusventtiili",
    "setup.box_mixing_valve": "Sekoitusventtiili",
    "setup.box_outside": "Ulkoilma",
    "setup.box_heat_pump": "Lämpöpumppu",
    "setup.box_wood_tank": "Puukattilan varaaja ({v} L)",
    "setup.wood_caption": "mallinnetaan lämpönä lämpöpumppuvaraajaan",
    "setup.buffer_stores": "varastoi enintään {t} °C",
    "setup.buffer_too_small": "liian pieni varastoimaan",
    "setup.no_valve_caption": "ei sekoitusventtiiliä: syöttöä ei kuristeta",
    "setup.box_dhw_tank": "Käyttövesivaraaja",
    "setup.dhw_combi_caption": "valmistetaan puskurivaraajassa (kombi)",
    "setup.dhw_coil_caption": "täytetään uudelleen puuvaraajan kierukan kautta",
    "setup.dhw_coil_preheats": "esilämmittää verkkovettä",
    "setup.dhw_coil_off": "kierukka määritetty, ei mallinnettu",
    "setup.dhw_coil_off_why": "vaatii kahden varaajan asettelun",
    "setup.dhw_coil_none": "ei käyttövesikierukkaa",
    "setup.dhw_coil_none_why": "vain puulämpö",
    "setup.box_upper_floor": "Yläkerta",
    "setup.box_house": "Talo",
    "setup.box_lower_floor": "Alakerta (laatta)",
    "setup.box_lower_floor_radiators": "Alakerta (patterit)",
    "setup.unavailable": "ei saatavilla",
    "setup.source_weather": "sääennuste",
    "setup.not_configured": "ei määritetty",
    "setup.click_to_assign_title": "{label} — liitä napsauttamalla",
    "setup.unset_count": "{n} valinnaista syötettä ei ole asetettu",
    "setup.unset_count_one": "1 valinnainen syöte ei ole asetettu",
    "setup.fold_show": "Näytä {n} asettamatonta syötettä",
    "setup.fold_hide": "Piilota {n} asettamatonta syötettä",
    "setup.configure": "Määritä",
    "setup.configure_page": "Määritä: {page}",
    "setup.configure_dest": "Määritä avaa tämän integraation kohdassa Asetukset → Laitteet ja palvelut. Home Assistantissa ei ole suoraa linkkiä asetussivulle, joten valitse sieltä Määritä → {find} (tai vastaava ryhmä) → painikkeessa mainittu sivu.",
    "setup.page_find_setting": "Etsi asetus",
    "setup.type_outside": "ulkoilma",
    "setup.type_heat_source": "lämmönlähde",
    "setup.type_valve": "sekoitusventtiili",
    "setup.type_store": "lämpövarasto",
    "setup.type_hot_water": "käyttövesivaraaja",
    "setup.type_coil": "lämpövarasto käyttövesikierukalla",
    "setup.type_coil_off": "lämpövarasto käyttövesikierukalla, jota ei mallinneta",
    "setup.type_radiator": "patteripiiri",
    "setup.type_slab": "lattialämmityspiiri laatassa",
    "setup.page_entities": "Anturit ja entiteetit",
    "setup.page_entities_pump": "Lämpöpumpun telemetria",
    "setup.page_building": "Lämmitysjärjestelmä ja lämmönvarastointi",
    "setup.page_hot_water_tank": "Käyttövesivaraaja ja sisääntulo",
    "setup.picker_aria": "Entiteetti: {slot}",
    "setup.picker_none": "(ei määritetty)",
    "setup.assign": "Liitä",
    "setup.cancel": "Peruuta",
    "setup.picker_count": "{n} sopivaa {domains}-entiteettiä.",
    "setup.picker_filter_placeholder": "Kirjoita rajataksesi luetteloa…",
    "setup.picker_filter_aria": "Suodata entiteetit: {slot}",
    "setup.picker_showing": "Näytetään {n} / {total} — kirjoita rajataksesi.",
    "setup.picker_no_match": "Mikään ei vastaa hakua \"{q}\".",
    "setup.picker_missing": "ei saatavilla juuri nyt",
    "setup.confirm_clear": "Vahvista: tyhjennä tämä anturi",
    "setup.confirm_clear_hint": "Tämä poistaa entiteetin {entity} kohdasta \"{label}\" ja lataa integraation uudelleen. Vahvista painamalla Liitä uudelleen.",
    "setup.assigned_reloading": "Liitetty {entity}. Ladataan uudelleen…",
    "setup.cleared_reloading": "Tyhjennetty. Ladataan uudelleen…",
    "setup.manual_setpoint": "Manuaalinen asetusarvo (°C)",
    "setup.manual_setpoint_aria": "Venttiilin manuaalinen asetusarvo celsiusasteina",
    "setup.manual_setpoint_hint": "Käytetään, kun tavoiteanturia ei ole liitetty. Arvo 0 käyttää mukavuusalueen ylärajaa.",
    "setup.setpoint_reloading": "Asetusarvo {n} °C. Ladataan uudelleen…",
    "errors.not_connected": "Ei yhteyttä Home Assistantiin.",
    "errors.invalid_window_time": "Jakso \"{window}\" ei ole kelvollinen kellonaika.",
    "errors.day_start_equals_end": "Lämmityspäivä alkaa ja päättyy samalla tunnilla, mikä ei jättäisi lainkaan mukavuusjaksoa.",
    "errors.could_not_apply": "Käyttöönotto ei onnistunut: {err}",
    "errors.could_not_clear": "Tyhjennys ei onnistunut: {err}",
    "errors.could_not_save": "Tallennus ei onnistunut: {err}",
    "errors.could_not_simulate": "Simulointi ei onnistunut: {err}",
    "errors.no_answer": "Optimoija ei vastannut.",
    "errors.could_not_save_layout": "Asettelun tallennus ei onnistunut: {err}",
    "errors.could_not_assign": "Liittäminen ei onnistunut: {err}",
    "errors.diag_space": "Tilojen lämmitys",
    "errors.diag_dhw": "Käyttövesi",
    "errors.no_plan_data": "Suunnitelmatietoja ei ole vielä saatavilla.",
    "errors.diag_not_found": "{label}: entiteettiä ei löytynyt. Etsittiin tunnusta <code>{id}</code>. Tarkista entiteetin tunnus kohdassa Kehittäjätyökalut &gt; Tilat ja aseta <code>{kind}_entity</code> kortin asetuksissa.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> on {state}.",
    "errors.diag_no_forecast": "{label}: kohteella <code>{id}</code> ei ole vielä forecast-attribuuttia. Se ilmestyy ensimmäisen optimointiajon jälkeen.",
    "errors.diag_empty_forecast": "{label}: <code>{id}</code> julkaisi tyhjän ennusteen.",
    "errors.diag_out_of_window": "{label}: kohteella <code>{id}</code> on {n} pistettä, mutta yksikään ei osu valittuun jaksoon.",
    "errors.cfg_not_object": "heatpump-optimizer-card: asetuksen on oltava objekti",
    "errors.cfg_space_entity": "heatpump-optimizer-card: 'space_entity' on oltava entiteetin tunnusmerkkijono",
    "errors.cfg_dhw_entity": "heatpump-optimizer-card: 'dhw_entity' on oltava entiteetin tunnusmerkkijono",
    "errors.cfg_solar_entity": "heatpump-optimizer-card: 'solar_entity' on oltava entiteetin tunnusmerkkijono",
    "errors.cfg_what_if": "heatpump-optimizer-card: 'what_if' on oltava true tai false",
    "errors.cfg_hours": "heatpump-optimizer-card: 'hours' on oltava luku väliltä 1-168",
    "errors.cfg_title": "heatpump-optimizer-card: 'title' on oltava merkkijono",
    "errors.cfg_series": "heatpump-optimizer-card: 'series' on oltava map-rakenne",
    "errors.cfg_series_unknown": "heatpump-optimizer-card: tuntematon sarja '{k}' kohdassa 'series'",
    "errors.cfg_series_visibility": "heatpump-optimizer-card: sarjan '{k}' näkyvyyden on oltava true tai false",
    "errors.cfg_show_stats": "heatpump-optimizer-card: 'show_stats' on oltava true tai false",
    "errors.cfg_show_boost": "heatpump-optimizer-card: 'show_boost' on oltava true tai false",
    "headline.savings": "Ennakoidut säästöt",
    "headline.savings_title": "Nykyisen suunnitelman arvioitu säästö optimoimattomaan lämmitykseen verrattuna.",
    "headline.savings_caveat": "optimoimattomaan lämmitykseen verrattuna",
    "headline.score": "Optimointipisteet",
    "headline.score_title": "Kuinka hyvin koko asennus on säädetty ja toimii, 0–100.",
    "headline.score_click_hint": "Napsauta nähdäksesi, mistä pisteet koostuvat.",
    "score.part_overall": "Lämpöpumpun ja ajon pisteiden keskiarvo, kummastakin sen mukaan, onko näyttöä. Talon pisteet näytetään, mutta niitä ei keskiarvoteta. Ei oma pistemääränsä.",
    "score.part_envelope": "Talo: vaipan lämpöhäviö W/K, korjattuna lämpömassalla, verrattuna määritetyn talotyypin ja rakennusajan tyypilliseen arvoon. 50 on tyypillinen sille tyypille ja ajalle; yli on tiiviimpi, alle vuotavampi. Ei koskaan 0 — se tarkoittaa vain, ettei dataa ole.",
    "score.part_machine": "Lämpöpumppu: mitattu COP — tuotettu lämpö kilowattituntia sähköä kohti, lämpömittarista jaettuna tehomittarilla, kumpikaan ei arvio — kullakin 3 °C:n ulkolämpötilakaistalla, pumpun oman historian mukaan siinä kaistassa. 100 vastaa sen historiaa; jokainen piste alle on pysyvä COP-vaje (katso COP-kunnon diagnostiikka). Kaistaa seurataan, kun siinä on 20 näytettä; ei vielä pisteitä tarkoittaa, ettei yhdelläkään kaistalla ole — ei nollaa. Ilman mitattua lämpölukemaa pisteitä ei ole lainkaan.",
    "score.part_operation": "Ajo: ostaako suunnitelma halpoina tunteina. Kunkin päivän energia hinnoitellaan sen päivän tasaista keskipörssihintaa vastaan — 20 % tasaista halvemmalla ostaminen antaa 100, tasaisella tai sen yli ostaminen antaa 0 — ja pisteet ovat viimeaikaisten päivien keskiarvo. Ei pisteitä tarkoittaa, ettei yhtään hinnoiteltua päivää ole vielä pisteytetty — ei nollaa.",
    "score.no_evidence": "Ei vielä näyttöä — ei nolla.",
    "score.reason_no_house_model": "Ei talomallia: lämpömassaa tai lämpöhäviötä ei ole määritetty.",
    "score.reason_heat_loss_learning": "Oppii vielä talon lämpöhäviötä.",
    "score.reason_heat_loss_refit_disagrees": "Opittu lämpöhäviö on ristiriidassa viime päivien kanssa; uudelleensovitus on tarjolla.",
    "score.reason_cop_watch_learning": "COP-dataa ei ole vielä tarpeeksi lämpöpumpun seuraamiseen.",
    "score.reason_cop_unmeasurable": "COP:ia ei voi mitata tässä asennuksessa, joten lämpöpumppua ei pisteytetä: tarvitaan lämpöenergiamittari tai lämpötehomittari, joka kattaa lämmityspiirin, sekä tehomittari, kumpikaan ei arvio.",
    "score.reason_no_scored_day": "Odotetaan ensimmäistä pisteytettyä päivää.",
    "score.reason_free_price_reset": "Nollattu ilmaishintaisten päivien jakson jälkeen; odotetaan hinnoiteltua päivää.",
    "score.reason_first_scored_day": "Odotetaan ensimmäistä pisteytettyä päivää.",
    "score.label_envelope": "Talo",
    "score.driver_loss_vs_typical": "vaipan määritetty lämpöhäviö verrattuna tyypilliseen tyypille ja ajalle",
    "score.driver_learned_heat_loss": "opittu lämpöhäviö verrattuna määritettyyn",
    "score.driver_thermal_mass": "lämpömassakorjaus",
    "score.driver_typical": "tyypillinen tyypilleen ja ajalleen",
    "score.driver_cop_shortfall": "COP oman historiansa alapuolella",
    "score.driver_cheap_hours": "päivän keskihintaa halvemmalla ostettu energia",
    "score.driver_dear_hours": "päivän keskihintaa kalliimmalla ostettu energia",
    "score.driver_earlier_days": "päivät, jotka pisteytettiin ennen kuin nämä tekijät tallennettiin",
    "score.driver_typical_machine": "vastaa oman COP-historiansa tasoa",
    "score.driver_typical_operation": "ostettu päivän tasaiseen keskihintaan",
    "score.evidence_bands": "näytteitä ulkolämpötilakaistaa kohti, {required} tarvitaan: {bands}",
    "score.evidence_band": "{lo}–{hi} °C: {n} näytettä",
    "score.evidence_band_dhw": "{lo}–{hi} °C käyttövesi: {n} näytettä",
    "score.evidence_empty": "ei vielä COP-näytteitä",
    "score.evidence_frozen": "{n} hylättiin oppimisen ollessa jäädytettynä",
    "score.label_machine": "Lämpöpumppu",
    "score.label_operation": "Ajo",
    "headline.savings_pct": "({pct} %)",
    "fold.narrative_title": "Suunnitelma syittäin",
    "fold.narrative_total": "{kwh} kWh · {cost} yhteensä",
    "fold.hint": "Näytä tai piilota tiedot napsauttamalla.",
    "whynow.title": "Miksi nyt",
    "whynow.metric": "Syyt, jotka vaikuttavat tämän tunnin suunnitelmaan. Jokainen rivi on yksi syy: nuoli näyttää, työntääkö se lämpöpumppua käymään vai lepäämään, ja prosenttiosuus on sen osuus tämän tunnin kokonaistyönnöstä. Suuri osuus tarkoittaa, että syy työntää voimakkaimmin; suunnitelma punnitsee koko vuorokauden tunnit yhdessä, joten lämpöpumppu voi silti tehdä tällä tunnilla päinvastoin. Ei tietoja tarkoittaa, ettei optimoijalla ole vielä suunnitelmaa tälle tunnille, esimerkiksi ennen ensimmäistä ratkaisua tai kun hintaennuste puuttuu.",
    "whynow.no_data": "Ei tietoja",
    "whynow.all_neutral": "Mikään syy ei vaikuta nyt.",
    "whynow.dir_run": "työntää käymään",
    "whynow.dir_idle": "työntää lepäämään",
    "whynow.dir_neutral": "ei vaikutusta nyt",
    "whynow.weight": "{sign}{w} %",
    "whynow.driver_price_rank": "Hintajärjestys",
    "whynow.explain_price_rank": "Kuinka halpa tämä jakso on suunnitelman muihin nähden: halvin jakso työntää täysin käymään, kallein lepäämään.",
    "whynow.driver_comfort_floor": "Mukavuuden alaraja",
    "whynow.explain_comfort_floor": "Kuinka kaukana huone on mukavuusalueensa keskikohdasta mukavuuden alarajan yläpuolella: keskikohdan alapuolella työntää käymään, yläpuolella lepäämään.",
    "whynow.driver_room_lift": "Huoneen nosto",
    "whynow.explain_room_lift": "Kuinka paljon tavoitteensa alapuolella oleva huone nostaa mukavuuden alarajaa tässä jaksossa; se työntää aina vain käymään.",
    "whynow.driver_mold_guard": "Homesuoja",
    "whynow.explain_mold_guard": "Kuinka paljon homesuoja nostaa alinta sallittua lämpötilaa mukavuuden vähimmäisrajan yläpuolelle tässä jaksossa; se työntää aina vain käymään.",
    "whynow.driver_away": "Poissa",
    "whynow.explain_away": "Kuinka paljon poissaolotila tai lomaaikataulu laskee alinta sallittua lämpötilaa; se työntää aina vain lepäämään.",
    "whynow.driver_forecast": "Ennuste",
    "whynow.explain_forecast": "Tämän jakson sää verrattuna seuraaviin 8 tuntiin: kylmempi, tuulisempi tai märempi edessä työntää nyt käymään, enemmän aurinkoa edessä lepäämään.",
    "tiles.price_now": "Hinta nyt",
    "tiles.planned": "Suunniteltu lämmitys",
    "tiles.planned_title": "Sähkö, jota nykyinen suunnitelma käyttää lämmitykseen aikajänteellään.",
    "tiles.cost": "Suunnitelman kustannus",
    "tiles.cost_title": "Mitä nykyisen suunnitelman sähkö maksaa aikajänteellään.",
    "tiles.indoor": "Sisällä",
    "status.heating_space": "Lämmitetään tiloja",
    "status.heating_dhw": "Lämmitetään käyttövettä",
    "status.heating_both": "Lämmitetään tiloja+käyttövettä",
    "status.external_heat": "Ulkoista lämpöä havaittu",
    "status.external_heat_title": "Jokin muu kuin lämpöpumppu lämmittää varaajia. Suunniteltua lämmitystä pidätetään, kunhan ne pysyvät riittävän lämpiminä.",
    "status.idle": "Lepää",
    "status.stale": "Suunnitelma vanhentunut",
    "status.stale_title": "Uutta suunnitelmaa ei ole tullut yli {minutes} min. Auto- ja economy-tilassa pumppu käy omalla käyrällään, kunnes ratkaisu onnistuu.",
    "status.fallback": "Varatila: pumpun oma käyrä",
    "status.fallback_title": "Integraatiolla ei ole vielä suunnitelmaa, joten pumppu käy omalla käyrällään.",
    "status.manual": "Manuaalinen suunnitelma asti {time}",
    "status.manual_open": "Manuaalinen suunnitelma",
    "slots.slot_aria": "{lane} {start}–{end}. Toiminnot: Enter, poisto: Delete.",
    "slots.lane_aria": "Kaista {lane}. Lisää jakso painamalla Enter.",
    "slots.group_aria": "{lane} {times}. Valitse jakso painamalla Enter tai Delete.",
    "editor.title": "Otsikko",
    "editor.space_entity": "Tilojen lämmityksen suunnitelma-anturi",
    "editor.dhw_entity": "Käyttöveden suunnitelma-anturi",
    "editor.solar_entity": "Auringon säteilyanturi",
    "editor.hours": "Näytettävät tunnit",
    "editor.what_if": "Näytä aikataulueditori",
    "editor.show_stats": "Näytä tunnusluvut",
    "editor.show_boost": "Näytä tehostuksen ohjaimet",
    "editor.currency": "Valuta",
    "editor.series": "Oletuksena näytettävät sarjat",
  },

  nb: {
    "header.default_title": "Varmepumpeplan",
    "header.enlarge": "Forstørr",
    "header.enlarge_chart": "Forstørr diagrammet",
    "header.tab_plan": "Plan",
    "header.tab_setup": "Anlegg",
    "header.tab_savings": "Besparelse",
    "header.tab_advisor": "Rådgiver",
    "header.tab_health": "Helse",
    "health.inputs": "Inndata",
    "health.plan": "Plan",
    "health.learning": "Lærer fortsatt",
    "health.checklist": "Sjekkliste for første plan",
    "health.fresh": "Oppdatert",
    "health.stale": "Utdatert",
    "health.p_unavailable": "Utilgjengelig",
    "health.p_missing_entity": "Entiteten finnes ikke",
    "health.p_not_numeric": "Ikke et tall",
    "health.p_implausible": "Utenfor gyldig område",
    "health.p_unknown_value": "Ukjent tilstand",
    "health.p_not_boolean": "Ikke et ja/nei-flagg",
    "health.p_unknown_unit": "Ukjent enhet",
    "health.p_no_flow": "Ingen flyt under drift",
    "health.p_not_configured": "Ikke satt opp",
    "health.ago": "{age} siden",
    "health.limit": "grense {limit}",
    "health.no_age": "ingen avlesning",
    "health.pill_ok": "Alle inndata er oppdatert",
    "health.pill_one": "1 inndataproblem",
    "health.pill_other": "{n} inndataproblemer",
    "health.solved": "Løst for {age} siden",
    "health.next_solve": "Neste løsning om {age}",
    "health.next_due": "Neste løsning er forfalt",
    "health.steps": "{n} steg",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Borte-indikator",
    "health.input_buffer_room_temp_entity": "Lufttemperatursensor ved buffertanken",
    "health.input_buffer_tank_temp_entity": "Temperatursensor for buffertanken",
    "health.input_buffer_tank_temp_entity_system_water": "Temperatursensor for systemvann",
    "health.input_compressor_freq_entity": "Entitet for kompressorfrekvens",
    "health.input_dhw_disinfection_switch_entity": "Pumpens desinfeksjonsbryter",
    "health.input_dhw_inlet_entity": "Sensor for kaldtvannstilløp",
    "health.input_dhw_setpoint_entity": "Settpunkt-entitet for varmtvann på varmepumpen",
    "health.input_dhw_temp_entity": "Temperatursensor for varmtvannsberederen",
    "health.input_external_heat_entity": "Røykgass- eller ovnssensor",
    "health.input_hybrid_source_cost_entity": "Kostnadsentitet",
    "health.input_hybrid_source_availability_entity": "Sesongbryter",
    "health.input_floor_return_temp_entity": "Returtemperatursensor for gulv- eller radiatorkrets",
    "health.input_floor_return_temp_entity_floor": "Returtemperatursensor for gulvvarme",
    "health.input_floor_return_temp_entity_radiators": "Returtemperatursensor for radiatorkretsen",
    "health.input_flow_meter_entity": "Vannstrømsensor",
    "health.input_house_flow_meter_entity": "Vannstrømsensor for huskretsen",
    "health.input_house_supply_temp_entity": "Turtemperatur for huskretsen",
    "health.input_house_return_temp_entity": "Returtemperatur for huskretsen",
    "health.input_grid_fee_entity": "Sensor for direkte avgift",
    "health.input_heat_pump_backup_heater_entity": "Tilleggsvarme for rom",
    "health.input_heat_pump_duty_entity": "Pågående drift",
    "health.input_heat_pump_capacity_limited_entity": "Kapasitetsbegrenset (nattmodus)",
    "health.input_heat_pump_cop_entity": "COP-sensor for varmepumpen",
    "health.input_heat_pump_defrost_entity": "Avriming",
    "health.input_heat_pump_dhw_booster_entity": "Booster for varmtvannsbereder",
    "health.input_heat_pump_energy_entity": "Energimåler for varmepumpen",
    "health.input_heat_pump_fault_entity": "Feilalarm",
    "health.input_heat_pump_heat_energy_entity": "Varmeenergimåler for varmepumpen",
    "health.input_heat_pump_mode_entity": "Driftsmodus for varmepumpen",
    "health.input_space_hysteresis_entity": "Hysterese for oppvarmingsstart",
    "health.input_dhw_hysteresis_entity": "Hysterese for varmtvannsstart",
    "health.input_heat_pump_online_entity": "Pumpe tilkoblet",
    "health.input_heat_pump_power_entity": "Effektmåler for varmepumpen",
    "health.input_heat_pump_return_temp_entity": "Returtemperatur",
    "health.input_heat_pump_supply_temp_entity": "Turvanntemperatur",
    "health.input_heat_pump_switch_entity": "Av/på-bryter for varmepumpen",
    "health.input_heat_pump_thermal_power_entity": "Termisk effektmåler for varmepumpen",
    "health.input_holiday_calendar_entity": "Kalender for helligdagsprofil",
    "health.input_house_power_entity": "Effektmåler for hele huset",
    "health.input_indoor_humidity_entity": "Fuktighetssensor innendørs",
    "health.input_indoor_temp_entity": "Innetemperatursensor",
    "health.input_lower_floor_temp_entity": "Temperatursensor for nedre etasje",
    "health.input_mixing_valve_target_entity": "Sensor for ventilens mål",
    "health.input_mixing_valve_write_entity": "Ventilens styringsentitet",
    "health.input_heat_curve_displace_entity": "Entitet for varmekurveforskyvning",
    "health.input_outdoor_temp_entity": "Utetemperatursensor",
    "health.input_price_entity": "Prissensor (Nord Pool eller lignende)",
    "health.input_pv_export_price_entity": "Entitet for eksportkompensasjon",
    "health.input_pv_production_entity": "Sensor for solproduksjon",
    "health.input_solar_radiation_entity": "Solstrålingssensor",
    "health.input_space_circulation_pump_entity": "Bryter for sirkulasjonspumpen til oppvarmingen",
    "health.input_space_setpoint_entity": "Settpunkt-entitet for romoppvarming",
    "health.input_space_setpoint_high_limit_entity": "Regulatorens sensor for høyeste settpunkt",
    "health.input_space_setpoint_low_limit_entity": "Regulatorens sensor for minste settpunkt",
    "health.input_valve_outlet_temp_entity": "Temperatur etter shuntventilen for ved/varmepumpe",
    "health.input_vvc_pump_entity": "Bryter for varmtvannssirkulasjonspumpen",
    "health.input_weather_entity": "Værprognose",
    "health.input_wood_tank_bottom_entity": "Sensor nederst på vedtanken",
    "health.input_wood_tank_top_entity": "Sensor øverst på vedtanken",
    "health.learn_savings": "Besparelse denne måneden",
    "health.learn_savings_why": "Venter på første måned med bokført besparelse",
    "health.learn_cop": "Varmepumpens COP",
    "health.learn_accuracy": "Prognosenøyaktighet",
    "health.learn_accuracy_why": "Venter på første vurderte intervall",
    "health.learn_score": "Optimaliseringsscore",
    "health.model": "Hva modellen har lært",
    "health.model_heat_loss": "Husets varmetap",
    "health.model_solar": "Solgevinst",
    "health.model_lower": "Nedre etasje",
    "health.model_tank": "Avkjøling av varmtvannsbereder",
    "health.model_cop": "Varmepumpens virkningsgrad",
    "health.model_gains": "Internvarme per time",
    "health.model_house": "Huset",
    "health.model_lower_floor": "Nedre etasje",
    "health.model_from": "Lært fra {n} målinger.",
    "health.model_estimate": "Fortsatt innstillingenes estimat: ingen målinger ennå.",
    "health.model_default": "Fortsatt innstillingenes verdi: ingen målinger ennå.",
    "health.model_learning": "Lærer: {n} av omtrent {need} målinger.",
    "health.model_faster": "{what} mister varme {pct} % raskere enn innstillingene anslo.",
    "health.model_slower": "{what} mister varme {pct} % saktere enn innstillingene anslo.",
    "health.model_as_set": "{what} mister varme slik innstillingene anslo.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Vinduskala {v}",
    "health.model_share": "{v} % av husets samlede estimat",
    "health.model_per_hour": "{v} °C per time",
    "health.model_cop_normal": "Normal (COP-skala {v})",
    "health.model_cop_low": "Under egen historikk",
    "health.model_cop_fine": "Ingen tegn til forringelse.",
    "health.model_cop_alarm": "Den gir mindre varme per kWh enn før; sjekk filtre, avriming og flyt.",
    "health.model_gains_peak": "Folk, matlaging og apparater gir opptil {kw} kW rundt {hh}:00.",
    "health.support_title": "Ser noe galt ut?",
    "health.support_detail": "Last ned diagnostikk lagrer en fil til en feilrapport: den inneholder siste diagnose, tilstanden til inndata, gjeldende plan og det modellen har lært, uten tokens, navn, personer, kalendere og steder.",
    "health.act_diagnostics": "Last ned diagnostikk",
    "health.check_price": "Priskilde tilkoblet",
    "health.check_weather": "Værvarsel tilgjengelig",
    "health.check_indoor": "Innetemperatursensor",
    "health.check_control": "Varmepumpestyring tilkoblet",
    "health.check_power": "Effektmåler på varmepumpen: gjør at besparelsen måles i stedet for modelleres",
    "health.check_insight": "Noen innsiktssensorer er av som standard; Vis viser denne integrasjonens entiteter, også de deaktiverte, der du kan slå dem på",
    "health.act_assign": "Tildel",
    "health.act_show": "Vis",
    "health.input_other": "Inndata",
    "health.learner_waiting": "Venter: {why}.",
    "health.learner_wait_colder": "den lærer når det er kaldt nok ute",
    "health.learner_wait_darker": "den lærer i mørke timer",
    "health.learner_wait_sunnier": "den lærer i sol",
    "health.learner_frozen": "Satt på pause etter en boost til {time}.",
    "health.learner_frozen_any": "Satt på pause mens en boost pågår.",
    "health.learner_frozen_other": "Satt på pause til inndataene er brukbare igjen.",
    "health.learner_waiting_any": "Venter på forhold den kan lære i.",
    "health.learner_counting": "Lærer: {pct} % av målingene den trenger.",
    "health.learner_eta": "Omtrent {d} dager til den er ferdig lært.",
    "health.learner_settling": "Stabiliserer verdien: {pct} %.",
    "health.learner_settling_any": "Stabiliserer verdien.",
    "health.model_unobservable": "Kan ikke observeres uten effektmåler.",
    "health.cop_measured": "Målt for {age} siden.",
    "health.cop_reason_heat_metered": "Målt med varmemengdemåleren.",
    "health.cop_reason_not_measurable": "COP kan ikke måles i denne installasjonen: den har ingen varmeavlesning, og uten en slik er virkningsgraden modellens egen. En varmemengdemåler eller varmeeffektmåler som dekker varmekretsen, varmtvann inkludert, ville målt den.",
    "health.cop_reason_estimated_inputs": "COP kan ikke måles i denne installasjonen: effekt- eller varmeavlesningen er pumpens egen anslåtte verdi, så varme delt på effekt er produsentmodellens COP. En ekte varmemåler og effektmåler, varmtvannskretsen inkludert, ville målt den.",
    "health.cop_reason_no_heat_reading": "Varmemåleren ga ingen brukbar avlesning i intervallet.",
    "health.cop_reason_sensor": "Målt med COP-sensoren.",
    "health.cop_reason_sensor_estimate": "COP kan ikke måles i denne installasjonen: COP-sensoren er merket som pumpens egen anslåtte verdi. Den trener likevel virkningsgradskorreksjonen. En COP beregnet fra en ekte varmemåler og effektmåler ville målt den.",
    "health.cop_reason_no_cop_reading": "COP-sensoren ga ingen brukbar avlesning i intervallet.",
    "health.cop_reason_cop_learning_off": "Læring av COP-korreksjonen er slått av i innstillingene.",
    "health.model_cop_map": "Kartet ditt (COP-skala {v})",
    "health.cop_map_learns": "Et ytelseskart er i bruk: det som læres, er én korreksjonsfaktor på det, COP-skalaen.",
    "health.cop_map_fixed": "Læring er slått av: planen leser COP fra ytelseskartet ditt ved den konfigurerte COP-skalaen, og ingenting læres.",
    "health.cop_reason_awaiting_draw_evidence": "Venter på å se om effektuttaket følger planen.",
    "health.cop_reason_no_electric_meter": "Trenger en effekt- eller energimåler på varmepumpen.",
    "health.cop_reason_no_measured_power": "Venter på en effektavlesning fra varmepumpen.",
    "health.cop_reason_learners_frozen": "Læringen er satt på pause.",
    "health.cop_reason_duty_floor": "Varmepumpen gikk for lite i intervallet til at den kan vurderes.",
    "health.cop_reason_frost_band": "Hoppet over i frostbåndet, der avriming forstyrrer avlesningen.",
    "health.cop_reason_draw_distorted": "Effektuttaket ble forstyrret av noe annet i intervallet.",
    "health.cop_reason_tracking_gate": "Pumpens effektuttak mot planen avvek mer enn 30 % fra det siste gjennomsnittet i intervallet.",
    "health.cop_reason_draw_off_ask": "Effektuttaket avvek fra det planen ba om.",
    "health.cop_reason_blended_duty": "Romvarme og varmtvann delte intervallet, så ingen av dem kan vurderes.",
    "health.cop_reason_modelled_cop": "Modellens egen virkningsgrad for intervallet var ubrukelig (0,1 eller lavere), så det var ingenting å sammenligne med.",
    "health.cop_reason_observed_cop": "Den målte virkningsgraden lå utenfor det rimelige området.",
    "health.cop_reason_span_open": "Venter på at målerens intervall skal lukkes.",
    "health.cop_reason_unaligned_meters": "Varme- og effektmålerne ble ikke avlest samtidig.",
    "health.cop_reason_counter_reset": "Varmemåleren ble nullstilt.",
    "health.cop_reason_counter_rollover": "Varmemålerens teller rullet rundt.",
    "health.cop_reason_counter_resolution": "Varmemålerens teller er for grov for intervallet.",
    "health.cop_reason_span_too_long": "Målerens intervall ble for langt til å brukes.",
    "health.metric_heat_loss": "Hvor raskt huset mister varme, i watt per grads forskjell mellom inne og ute. Høyere betyr et utettere hus; uten målinger er det innstillingenes estimat.",
    "health.metric_solar": "Hvor mye av solens varme vinduene slipper inn, mot innstillingene. Over 1 slipper inn mer; uten målinger er det innstillingenes verdi.",
    "health.metric_lower": "Nedre etasjes varmetap som andel av husets samlede estimat for den: innstillingenes verdi med hele husets lærte korrigering. Over 100 % mister mer; uten målinger er det 100 %.",
    "health.metric_tank": "Hvor raskt varmtvannsberederen kjøles ned når pumpen står av, i °C per time. Lavere betyr bedre isolert; uten målinger er det verdien fra innstillingene.",
    "health.metric_cop": "Om varmepumpen fortsatt gir like mye varme per kWh som før. En strek betyr at den ikke overvåkes ennå.",
    "health.metric_gains": "Varme fra folk, matlaging og apparater per time, i kW, som planen regner som gratis oppvarming. Høyere stolper betyr mer gratis varme; uten målinger regner planen med den faste innstillingen for internvarme.",
    "health.debug_title": "Feilsøkingsinnsamling",
    "health.debug_off": "Av. Når en feilrapport ber om det, tar Start opp en uke med sykluser i diagnostikkfilen.",
    "health.debug_active": "Samler inn: {rows} poster så langt, omtrent {days} dager igjen.",
    "health.debug_final": "Ferdig med {rows} poster. Last ned diagnostikk for å beholde dem.",
    "health.debug_confirm": "Ny start forkaster den ferdige innsamlingen. Last ned diagnostikk først for å beholde den, og trykk deretter Start igjen.",
    "health.act_debug_start": "Start",
    "advisor.heading": "Sensorer som ville gjort modellen skarpere",
    "advisor.empty": "Alle valgfrie temperatursensorer i dette anlegget er allerede konfigurert.",
    "advisor.estimated": "anslått",
    "advisor.basis_history": "Estimat fra en avspilling drevet av installasjonens målte effektuttak.",
    "advisor.basis_config": "Estimat fra en avspilling drevet av konfigurerte standardverdier — ingen målt effektuttak ennå.",
    "advisor.spread_note": "Hvor langt fra hverandre modellens egne temperaturprognoser kan ligge til denne sensoren fester dem.",
    "advisor.unpriced_heading": "Prises ikke av dette estimatet",
    "advisor.reason_weather_backed": "Utetemperaturen kommer allerede fra værentiteten; dette estimatet kan ikke prise den ekstra nøyaktigheten til en lokal sensor.",
    "advisor.reason_state_estimate": "Mater et tilstandsestimat, ikke en lært modellparameter.",
    "advisor.reason_no_clamped_parameter": "Læringen tilpasser størrelser dette estimatet ikke har noe målebånd for.",
    "advisor.act_hint": "Velg en sensor for å tildele den på Anlegg-siden.",
    "advisor.inbox_heading": "Verdt å gjøre",
    "advisor.inbox_empty": "Ingenting å gjøre: planen er allerede så billig som innstillingene dine tillater.",
    "advisor.optin_heading": "Mer råd, når de slås på",
    "advisor.value_month": "≈ {value} {currency}/måned",
    "advisor.no_value": "ingen estimat",
    "advisor.waiting": "Lærer fortsatt: {reason}",
    "advisor.unavailable": "Dette rådet er utilgjengelig akkurat nå",
    "advisor.gap_title": "Legg til en {label}-sensor",
    "advisor.gap_detail": "Modellen priser den manglende sensoren.",
    "advisor.act_assign": "Tildel sensor",
    "advisor.dhw_title": "Settpunkt for varmtvann {from} → {to} °C",
    "advisor.dhw_detail": "Billigste settpunkt som fortsatt dekker ditt tyngste uttak.",
    "advisor.valve_title": "Ventilmål {to} °C",
    "advisor.valve_detail": "Nå {from} °C. {reason}",
    "advisor.act_apply": "Bruk",
    "advisor.act_settings": "Åpne innstillinger",
    "advisor.degree_title": "Å holde huset en grad kjøligere er billigere",
    "advisor.degree_detail": "Å holde det en grad varmere koster {up} {currency}/måned mer (et {days}-dagers gjennomsnitt).",
    "advisor.degree_unsettled": "Vises ikke ennå: de siste {days} dagene ble en grad kjøligere og en grad varmere ikke priset i den rekkefølgen oppvarming gir.",
    "advisor.act_degree": "Prøv i what-if",
    "advisor.optin_degree": "Pris på en grad",
    "advisor.applied": "Ventilmålet er satt til {to} °C.",
    "advisor.applied_setpoint": "Settpunktet for varmtvann er satt til {to} °C.",
    "advisor.apply_failed": "Kunne ikke bruke: {error}",
    "advisor.refit_title": "Start varmetapsmodellen på nytt ved {to} (nå {from})",
    "advisor.refit_detail": "Tilpasset på nytt fra {days} stabile dager ({pairs} intervaller) siden siste boost eller gjenoppretting; usikkerhet omtrent ±{band} %. Ingenting endres før du godtar.",
    "advisor.refit_wait_title": "Ny tilpasning av varmetap venter",
    "advisor.refit_wait_detail": "Prognosene driver. En ny tilpasning krever {need} stabile dager med grunnlag; {days} så langt.",
    "advisor.restore_title": "Gjenopprett modellen fra {when}",
    "advisor.restore_detail": "Siste kjente gode lærte tilstand, tatt før driften begynte.",
    "advisor.act_adopt": "Godta ny tilpasning",
    "advisor.act_restore": "Gjenopprett",
    "advisor.restarted": "Den lærte modellen ble startet på nytt.",
    "advisor.optin_wood": "Vedfyringens timing",
    "advisor.optin_fuse": "Hovedsikring",
    "advisor.optin_frequency": "Kompressorfrekvens",
    "advisor.optin_sensor_off": "slå deretter på sensoren i entitetsinnstillingene: den er av som standard",
    "advisor.step_tuning": "Konfigurer → Besparelse, strømnett og sol → Besparelse mot komfort",
    "advisor.step_building": "Konfigurer → Varmesystem og bygning → Varmesystem og varmelager",
    "advisor.step_grid": "Konfigurer → Besparelse, strømnett og sol → Nettleietariffer og sikringsvern → Effekttopp i nettleien, deretter Besparelse, strømnett og sol → Nettleietariffer og sikringsvern → Sikring og effektvakter",
    "advisor.step_metering": "Konfigurer → Sensorer og varmepumpe → Effekt- og solsensorer",
    "advisor.feedback_title": "Legg til en sensor for varmepumpens effekt, energi, frekvens eller flyt",
    "advisor.feedback_detail": "Uten en kan planleggeren ikke se hva pumpen faktisk trekker, og ingen pålitelig estimering finnes uten den. Én er nok: {list}.",
    "advisor.feedback_power": "effekt",
    "advisor.feedback_energy": "energi",
    "advisor.feedback_frequency": "kompressorfrekvens",
    "advisor.feedback_flow": "vannmassestrøm",
    "advisor.act_dismiss": "Avvis",
    "setup.assistant_title": "AI-oppsettsassistent",
    "setup.assistant_disclaimer": "Forslag kan være feil. Du gjennomgår hver endring på innstillingssiden før noe lagres. Ved kopiering og liming forlater bare det anonymiserte oppsettsgrunnlaget Home Assistant til assistenten du limer det inn i; komfort- og varmtvannstemperaturer foreslås aldri.",
    "setup.assistant_btn_export": "Vis hva som sendes",
    "setup.assistant_answer_ph": "Lim inn assistentens hpo-suggest/1 JSON-svar her...",
    "setup.assistant_btn_validate": "Valider",
    "setup.assistant_btn_apply": "Bruk",
    "setup.assistant_stage_hint": "Bruk klargjør forslaget i 5 minutter og åpner Integrasjonsinnstillinger — trykk Konfigurer for å gjennomgå og lagre. Engangsbruk; et forslag som ikke åpnes innen 5 minutter eller åpnes et annet sted må brukes på nytt.",
    "setup.assistant_col_setting": "Innstilling",
    "setup.assistant_col_current": "Nåværende",
    "setup.assistant_col_proposed": "Foreslått",
    "setup.assistant_col_reason": "Begrunnelse",
    "setup.assistant_refused_head": "Avvist",
    "setup.assistant_unchanged_head": "Allerede som foreslått",
    "setup.assistant_empty": "Ingen endringer å bruke.",
    "setup.assistant_applied": "Forslag klargjort i 5 minutter. Åpner innstillinger — trykk Konfigurer for å gjennomgå og lagre.",
    "setup.assistant_err": "Kunne ikke kjøre assistenthandlingen: {err}",
    "savings.col_month": "Måned",
    "savings.col_baseline": "Referanse",
    "savings.col_actual": "Faktisk",
    "savings.col_savings": "Besparelse",
    "savings.col_pct": "%",
    "savings.estimated": "anslått",
    "savings.old_basis": "gammelt grunnlag",
    "savings.below_meter_floor": "ingen besparelse oppgitt",
    "savings.meter_floor_note": "Ingen besparelse oppgis for en måned der referansen brukte under halvparten av energien måleren registrerte: en så lav referanse er en feil, ikke en besparelse.",
    "savings.wood_not_counted": "ved ikke regnet med",
    "savings.wood_note": "Besparelsen inkluderer varme fra ved. Vedens kostnad er ikke regnet med: prisen eller sensorene som anslår den mangler.",
    "savings.wood_estimated": "Besparelsen trekker fra en anslått vedkostnad.",
    "savings.hybrid_not_counted": "ekstrakilde ikke regnet",
    "savings.hybrid_note": "Besparelsen inkluderer varme fra den ekstra varmekilden. Kostnaden regnes ikke med: pris eller intervallets modellerte varme mangler.",
    "savings.hybrid_estimated": "Besparelsen trekker fra brenselkostnaden til den ekstra varmekilden.",
    "savings.empty": "Ingen avregnede besparelsesmåneder ennå.",
    "receipt.closed": "{month} · avsluttet",
    "receipt.saved": "Sparte {amount} {unit} ({pct}) mot en vanlig termostat",
    "receipt.col_line": "Post",
    "receipt.col_basis": "Grunnlag",
    "receipt.col_cost": "Kostnad",
    "receipt.line_spot": "Spotenergi",
    "receipt.line_grid_fee": "Nettleie energiledd",
    "receipt.line_capacity": "Kapasitetsledd",
    "receipt.line_immersion": "Elkolbe",
    "receipt.line_dhw_booster": "Elkolbe i varmtvannsberederen",
    "receipt.line_backup_heater": "Tilleggsvarme",
    "receipt.line_wear": "Kompressorslitasje",
    "receipt.total": "Totalt",
    "receipt.not_priced": "ikke priset",
    "receipt.peak": "topp {kw} kW",
    "receipt.starts": "{n} starter",
    "receipt.covers": "Omfatter {lines}. Besparelsen sammenligner bare spotprisen og nettleien per kWh.",
    "receipt.by_reason": "Hvor pengene gikk",
    "replay.title": "I går: planen mot virkeligheten",
    "replay.promised": "Lovet av planen kl. {time}",
    "replay.measured": "Målt",
    "replay.indoor": "Innetemperatur",
    "replay.cost": "Kostnad",
    "replay.cost_unit": "{unit}, akkumulert",
    "replay.summary_temp": "Innetemperaturen lå i snitt {dev} °C fra løftet.",
    "replay.summary_cost": "Det kostet {measured} {unit} mot lovede {promised} {unit}.",
    "replay.no_meter": "Ingen effektmåler, så kostnaden ble ikke målt.",
    "header.close": "Lukk",
    "series.price": "Strømpris",
    "series.dhw_slots": "Varmtvannsproduksjon",
    "series.space_slots": "Romoppvarming",
    "series.actioned": "Utført effekt",
    "series.quiet_silent": "Stille vindu",
    "series.quiet_off": "Av-vindu",
    "tooltip.actioned": "Utført",
    "series.outdoor": "Utetemperatur",
    "series.dhw_temp": "Temperatur i varmtvannsberederen",
    "series.house_temp": "Husets temperatur",
    "series.solar": "Solinnstråling",
    "series.heat_space": "Varmepris, romoppvarming",
    "series.heat_dhw": "Varmepris, varmtvann",
    "series.heat_source": "Varmepris, ekstern kilde",
    "series.heat_note": "Strømpris ÷ planlagt COP ved stegets start, før dellasttap.",
    "series.heat_source_note": "Ekstern varmekildes kostnad per levert kWh varme.",
    "series.heat_unit": "/kWh varme",
    "wood.alert": "Vedfyring er billigere enn minst én gjenstående varmepumpetime.",
    "away.toggle": "Borte",
    "away.return": "Hjemkomst",
    "away.status_presence": "Borte (tilstedeværelse)",
    "boost.dhw": "Varmtvannsboost",
    "boost.space": "Varmeboost",
    "boost.pill": "{hours} h",
    "boost.start_dhw": "Boost varmtvann i {hours} timer",
    "boost.start_space": "Boost varmen i {hours} timer",
    "boost.starting": "Starter…",
    "boost.left": "{left} igjen · til {time}",
    "boost.ending": "Avslutter…",
    "boost.running": "Pågår",
    "boost.extend": "+1 h",
    "boost.stop": "Stopp",
    "boost.blocked_dhw": "Varmtvann er blokkert; en boost opphever blokkeringen",
    "boost.blocked_space": "Romoppvarming er blokkert; en boost opphever blokkeringen",
    "boost.mode_on": "Boostmodus er på for hele planen",
    "boost.block": "Blokker",
    "boost.block_sub": "Oppvarming, kjøling og varmtvann",
    "boost.block_sub_nodhw": "Oppvarming og kjøling",
    "boost.start_block": "Blokker i {hours} timer",
    "boost.free_dhw": "Varmtvann er ikke blokkert",
    "boost.free_space": "Oppvarming er ikke blokkert",
    "boost.held": "Holdes igjen: {reason}",
    "boost.cooling_continues": "Kjøling fortsetter: ingen tilførselsbryter er konfigurert",
    "boost.no_entry": "Kortet kan ikke avgjøre hvilken varmepumpe det tilhører, så ingen boost ble sendt; last siden på nytt og prøv igjen",
    "setup.tanks": "Tanker",
    "setup.tank_dhw": "Varmtvannsbereder",
    "setup.tank_wood": "Vedtank",
    "series.upper_floor": "Øvre etasje",
    "series.lower_floor": "Nedre etasje",
    "series.lower_floor_modelled": "Nedre etasje (modellert)",
    "legend.multi_trace_title": "{label} ({unit}) — tegnes også: {names}. Hold pekeren over diagrammet for å lese hver kurve.",
    "series.dhw_band": "Varmtvann, forventet feil",
    "series.dhw_band_note": "Stiplet: modellens forventede feil, som øker lenger frem i tid. Vises først når det finnes nok historikk.",
    "series.dhw_band_note_floored": "Stiplet: modellens forventede feil, som øker lenger frem i tid. Inne i et behovsvindu ligger nedre kant på vinduets minimum. Vises først når det finnes nok historikk.",
    "plan.now": "nå",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "Ingen romoppvarming i pumpens nåværende modus: husets kurve er planens løfte, ikke det pumpen utfører.",
    "plan.estimated_prices": "anslåtte priser",
    "plan.zoom_out": "Zoom ut",
    "plan.zoom_in": "Zoom inn",
    "plan.show_whole_plan": "Vis hele planen",
    "plan.history_loading": "Laster historikk…",
    "plan.history_unavailable": "Ingen lagret historikk for disse sensorene — opptakeren kan være av, eller fortiden ble aldri lagret.",
    "plan.price_estimated": "Prisen er anslått, ikke publisert ennå",
    "plan.shared_step_tooltip": "Delt steg: pumpen veksler mellom kretsene — varmtvann først. Samlet {kw} kW holder seg under pumpens maksimum.",
    "plan.shared_band_title": "Romoppvarming og varmtvann deler disse kvartene: pumpen veksler mellom kretsene innenfor hvert steg, varmtvann først. Samlet effekt overstiger aldri varmepumpens maksimum — tiden deles, ingenting dobbeltbookes.",
    "reasons.comfort_floor": "Holder minimumstemperaturen",
    "reasons.room_floor": "Løfter gulvet for et rom under sin måltemperatur",
    "reasons.cheap_price": "Billigste timer",
    "reasons.preheat_weather": "Forvarmer før kaldere vær",
    "reasons.scheduled": "Holder huset på ønsket temperatur",
    "reasons.terminal_value": "Lar huset være varmt forbi horisonten",
    "reasons.solar_surplus": "Bruker solenergioverskudd",
    "reasons.dhw_window": "Lader beholderen innenfor et varmtvannsvindu",
    "reasons.dhw_ready": "Gjør beholderen klar for et behovsvindu",
    "reasons.dhw_preheat": "Lader beholderen utenfor varmtvannsvinduene",
    "reasons.legionella": "Legionellasyklus",
    "reasons.manual_plan": "Du har planlagt dette",
    "reasons.pump_mode": "Satt på pause av pumpens driftsmodus (stilles inn på selve enheten)",
    "reasons.pump_mode_dhw": "Ikke noe varmtvann: pumpens driftsmodus -- som stilles inn på selve enheten -- kan ikke varme vann (kun varme eller kjøling). Sett enheten i en modus som inkluderer varmtvann.",
    "reasons.pump_mode_space": "Ingen oppvarming: pumpens driftsmodus -- som stilles inn på selve enheten -- kan ikke varme rom (kun varmtvann eller kjøling). Sett enheten i en oppvarmingsmodus.",
    "reasons.idle": "Varmer ikke",
    "reasons.boost": "En boost du slo på",
    "reasons.block": "En blokkering du slo på",
    "reasons.comfort_mode": "Komfortmodus du valgte",
    "reasons.system_identification": "Måler huset (stegresponstest)",
    "reasons.untagged": "Ingen plantrinn å knytte det til",
    "why.space_off": "Romoppvarming av",
    "why.dhw_off": "Varmtvann av",
    "why.both_off": "Romoppvarming og varmtvann av",
    "why.likely": "Trolig fordi:",
    "why.because": "Fordi:",
    "why.sub_other": "den andre kanalen har kapasiteten",
    "why.sub_fuse": "sikringsgrensen begrenser oppvarmingen",
    "why.sub_solar": "planen venter på sol",
    "why.sub_dearer": "denne timen er dyrere enn timene planen bruker",
    "why.sub_coasting": "temperaturen ligger over minimum, så planen går på lagret varme",
    "why.price_rank": "{price} {unit} hører til de dyreste {pct} % av planen (billigst {min})",
    "why.coast_space": "huset lever på varme som ble lagret {from}–{to}",
    "why.coast_dhw": "beholderen ble varmet {from}–{to}",
    "why.next_space": "neste oppvarmingskjøring er kl. {time} til {price} {unit}",
    "why.next_dhw": "neste varmtvannskjøring er kl. {time} til {price} {unit}",
    "why.tank_above": "beholderen holder {temp} °C, over varmtvannsminimumet på {min} °C",
    "why.solar_ahead": "et solenergioverskudd på opptil {kw} kW ventes fra {time}",
    "slots.lane_dhw": "Varmtvann",
    "slots.lane_space": "Oppvarming",
    "slots.lane_wood": "Ved",
    "menu.remove_slot_dhw": "Fjern denne varmtvannsperioden",
    "menu.remove_slot_space": "Fjern denne oppvarmingsperioden",
    "menu.add_slot_dhw": "Legg til en varmtvannsperiode her",
    "menu.add_slot_space": "Legg til en oppvarmingsperiode her",
    "menu.remove_slot_at_dhw": "Fjern varmtvannsperioden {start}–{end}",
    "menu.remove_slot_at_space": "Fjern oppvarmingsperioden {start}–{end}",
    "slots.no_plan_to_pin": "Ingen plan å låse ennå.",
    "slots.applying": "Bruker…",
    "slots.until_suffix": " til {expiry}",
    "slots.pinned_result": "Låst{until}. Disse periodene beholdes med mindre det ville ført huset eller beholderen under grensene sine.",
    "slots.clearing": "Fjerner…",
    "slots.back_to_auto_result": "Tilbake til automatisk planlegging.",
    "slots.released_one": "{n} plantrinn ble frigitt for å beskytte huset eller beholderen.",
    "slots.released_other": "{n} plantrinn ble frigitt for å beskytte huset eller beholderen.",
    "slots.pinned_status": "Periodene dine er låst{until}.",
    "whatif.todays_slots": "Dagens perioder",
    "whatif.slots_hint": "Dra en periode langs banen nederst i diagrammet for å flytte den, dra i en av kantene for å endre lengden, eller høyreklikk på en bane for å legge til og fjerne perioder. Når du bruker dem, låses de de neste {hours} timene.",
    "whatif.zoom_limit_hint": "Zoomet inn — redigeringen stopper ved den synlige kanten. Dra en periode mot kanten for å panorere, eller {button}.",
    "whatif.show_whole_plan_button": "vis hele planen",
    "whatif.apply_plan": "Bruk denne planen",
    "whatif.undo_changes": "Angre endringene mine",
    "whatif.back_to_auto": "Tilbake til automatikk",
    "whatif.usual_schedule": "Min vanlige timeplan",
    "whatif.schedule_hint": "Dette er de tilbakevendende tidene optimalisatoren planlegger etter hver dag, ikke bare i dag.",
    "whatif.heating_hours": "Oppvarmingstider",
    "whatif.day_from": "Dag fra",
    "whatif.day_start_aria": "Oppvarmingsdagen starter",
    "whatif.day_to": "til",
    "whatif.day_end_aria": "Oppvarmingsdagen slutter",
    "whatif.setback_hint": "Utenfor disse tidene gjelder nattsenkingen.",
    "whatif.dhw_windows": "Varmtvannsvinduer",
    "whatif.window_start_aria": "Vindu {n} start",
    "whatif.window_end_aria": "Vindu {n} slutt",
    "whatif.remove": "Fjern",
    "whatif.remove_window_aria": "Fjern vindu {n}",
    "whatif.window_days_aria": "Vindu {n} dager",
    "whatif.days_daily": "Hver dag",
    "whatif.days_weekdays": "Hverdager",
    "whatif.days_weekend": "Helg",
    "whatif.days_monday": "mandag",
    "whatif.days_tuesday": "tirsdag",
    "whatif.days_wednesday": "onsdag",
    "whatif.days_thursday": "torsdag",
    "whatif.days_friday": "fredag",
    "whatif.days_saturday": "lørdag",
    "whatif.days_sunday": "søndag",
    "whatif.no_windows_hint": "Ingen vinduer: optimalisatoren planlegger varmtvann ut fra det lærte bruksmønsteret ditt, eller holder det klart døgnet rundt når varmtvannsplanen er slått av.",
    "whatif.add_window": "+ Legg til vindu",
    "whatif.quiet_windows": "Stille vinduer",
    "whatif.quiet_hint": "Stille begrenser kompressoren i disse timene. Av betyr at planen ikke legger noen romoppvarming eller varmtvann i vinduet — ingenting ekstra skrives.",
    "whatif.quiet_action_silent": "Stille",
    "whatif.quiet_action_off": "Av",
    "whatif.quiet_action_aria": "Vindu {n} handling",
    "whatif.quiet_not_enforced": "ikke håndhevet",
    "whatif.quiet_frac": "Effekt som beholdes i stille modus",
    "whatif.quiet_frac_note": "Effektandelen er fortsatt 1.0, så stille rader begrenser ingenting før du senker den, med mindre en effekt- eller kompressorfrekvensavlesning setter grensen.",
    "whatif.add_quiet": "+ Legg til vindu",
    "whatif.no_quiet_hint": "Ingen stille eller av-vinduer.",
    "whatif.wood": "Vedfyring",
    "whatif.wood_liters": "Liter",
    "whatif.add_wood_slot": "Legg til en vedperiode",
    "whatif.simulate": "Simuler disse periodene",
    "whatif.save_schedule": "Lagre som min timeplan",
    "whatif.reset": "Tilbakestill",
    "whatif.idle_status": "Endre en innstilling for å se hva den ville kostet. Simulering endrer ingenting; lagring erstatter den konfigurerte timeplanen din.",
    "whatif.temperatures": "Temperaturer",
    "whatif.temperatures_hint": "Hvor varmt huset holdes i løpet av oppvarmingsdagen, og hvor kald varmtvannsberederen får bli inne i et behovsvindu. Begge prises på samme måte som timeplanen ovenfor.",
    "whatif.comfort_temp": "Komforttemperatur",
    "whatif.dhw_min": "Minimum varmtvann",
    "whatif.dhw_min_aria": "Minimum varmtvannstemperatur",
    "whatif.cap_no_setpoint": "Begrenset til {t}&nbsp;°C, langt nok under settpunktet for varmtvann til at beholderen får et bånd å arbeide i.",
    "whatif.cap_with_setpoint": "Begrenset til {t}&nbsp;°C: et bånd på {band}&nbsp;°C under settpunktet på {setpoint}&nbsp;°C, slik at beholderen har rom å arbeide i i stedet for å jage målet sitt.",
    "whatif.clamped_warning": "Det lagrede minimumet ditt på {a}&nbsp;°C ligger over denne grensen, så glidebryteren viser {b}&nbsp;°C. Ved lagring lagres den lavere verdien.",
    "whatif.confirm_overwrite": "Bekreft: overskriv timeplanen min",
    "whatif.confirm_hint": "Dette erstatter de konfigurerte oppvarmingstidene, varmtvannsvinduene og temperaturene dine, og laster integrasjonen på nytt. Trykk igjen for å bekrefte.",
    "whatif.saving": "Lagrer…",
    "whatif.saved_result": "Lagret. Optimalisereren laster på nytt og vil planlegge etter den nye timeplanen.",
    "whatif.simulating": "Regner ut hva det ville kostet…",
    "whatif.same_cost": "<b>Omtrent samme kostnad</b> som gjeldende plan, {basis}.",
    "whatif.cheaper_per_month": "<b class=\"cheaper\">{amount} mindre per måned</b> enn gjeldende plan, {basis}.",
    "whatif.dearer_per_month": "<b class=\"dearer\">{amount} mer per måned</b> enn gjeldende plan, {basis}.",
    "whatif.basis_plans": "i stabil drift",
    "whatif.basis_schedule": "et estimat ved dagens gjennomsnittlige vær og pris som ikke tar med optimalisatorens lastforskyvning",
    "whatif.min_room_temp": "Kaldest huset blir: {t} °C",
    "whatif.min_dhw_temp": "Laveste beholdertemperatur: {t} °C",
    "whatif.compressor_starts_one": "{n} kompressorstart",
    "whatif.compressor_starts_other": "{n} kompressorstarter",
    "whatif.rate_limited": "<i>(forrige estimat; antall simuleringer er begrenset)</i>",
    "stats.no_plan_to_compare": "Ingen plandata å sammenligne med ennå.",
    "stats.cheaper": "billigere",
    "stats.dearer": "dyrere",
    "stats.the_same": "uendret",
    "stats.delta_detail": "{verdict} sammenlignet med den lagrede planen ({planned} → {edited}&nbsp;{currency}, anslått)",
    "stats.delta_detail_same": "uendret sammenlignet med den lagrede planen ({planned} → {edited}&nbsp;{currency}, anslått)",
    "time.tomorrow": "{time} i morgen",
    "time.on_weekday": "{time} på {weekday}",
    "setup.not_published": "Anleggsbeskrivelsen er ikke publisert ennå. Den vises sammen med plansensorene etter at integrasjonen er lastet.",
    "setup.editing_hint": "Dra en boks for å flytte den, dra i en port for å koble sammen to bokser, eller klikk på et rør for å fjerne det. Bare en tegning som tilsvarer en støttet layout kan lagres.",
    "setup.assign_hint": "Klikk på en hvilken som helst sensor for å tildele eller fjerne den. En tom plass er en sensor som anlegget kunne brukt, men ikke har; den vises med vilje.",
    "setup.done_editing": "Ferdig med redigering",
    "setup.edit_layout": "Rediger layout",
    "setup.save_layout": "Lagre layout",
    "setup.undo_layout": "Angre",
    "setup.undo_layout_aria": "Angre endringene og gå tilbake til layouten som er i bruk, uten å forlate redigeringen",
    "setup.tidy_layout": "Rydd opp",
    "setup.tidy_layout_aria": "Ordne boksene pent i kolonnene sine igjen",
    "setup.verdict_match": "Tilsvarer {label}.",
    "setup.verdict_req": "{label} — {requirement}.",
    "setup.verdict_not_modelled": "{label} — kjent, men ikke modellert ennå, så den kan ikke velges.",
    "setup.verdict_needs": "{label} — krever {requirement}.",
    "setup.verdict_cannot_store": "{label} — gjeldende konfigurasjon kan ikke lagre denne layouten.",
    "setup.no_catalog": "Ingen layoutkatalog er publisert for dette systemet.",
    "setup.verdict_no_match": "Ingen støttet layout stemmer. Nærmest: {label}.",
    "setup.verdict_extra_edges": "Ikke med i den: {edges}.",
    "setup.verdict_missing_edges": "Mangler: {edges}.",
    "setup.saved_reloading": "Lagret {label}. Laster på nytt…",
    "setup.svg_aria": "Konfigurert anlegg",
    "setup.pipe_remove_aria": "{label} — trykk Enter eller Delete for å fjerne denne tilkoblingen",
    "setup.box_move_aria": "{label} — piltastene flytter denne boksen, Enter starter en tilkobling til en annen boks",
    "setup.box_connect_from_aria": "{label} — kobler til; trykk Enter på en annen boks for å koble til, Escape for å avbryte",
    "places.heat_pump": "Varmepumpe",
    "places.buffer_tank": "Buffertank",
    "places.mixing_valve": "Shuntventil",
    "places.upper_zone": "Øvre etasje",
    "places.lower_zone": "Nedre etasje",
    "places.wood_tank": "Vedtank",
    "places.wood_valve": "Vedshunt",
    "places.dhw_tank": "Varmtvannsbereder",
    "places.slab_shunt": "Gulvshunt",
    "setup.box_hp_tank": "Varmepumpetank",
    "setup.box_buffer_tank": "Buffertank",
    "setup.box_system_water": "Systemvann",
    "setup.box_4way_valve": "4-veis shuntventil",
    "setup.box_mixing_valve": "Shuntventil",
    "setup.box_outside": "Ute",
    "setup.box_heat_pump": "Varmepumpe",
    "setup.box_wood_tank": "Vedkjeltank ({v} L)",
    "setup.wood_caption": "modellert som varme inn i varmepumpetanken",
    "setup.buffer_stores": "lagrer opptil {t} °C",
    "setup.buffer_too_small": "for liten til å lagre",
    "setup.no_valve_caption": "ingen shuntventil: leveransen strupes ikke",
    "setup.box_dhw_tank": "Varmtvannsbereder",
    "setup.dhw_combi_caption": "lages i buffertanken (kombi)",
    "setup.dhw_coil_caption": "etterfylles gjennom en spiral i vedtanken",
    "setup.dhw_coil_preheats": "forvarmer kaldtvannet",
    "setup.dhw_coil_off": "spiral valgt, ikke modellert",
    "setup.dhw_coil_off_why": "krever layouten med to tanker",
    "setup.dhw_coil_none": "ingen varmtvannsspiral",
    "setup.dhw_coil_none_why": "bare vedvarme",
    "setup.box_upper_floor": "Øvre etasje",
    "setup.box_house": "Hus",
    "setup.box_lower_floor": "Nedre etasje (plate)",
    "setup.box_lower_floor_radiators": "Nedre etasje (radiatorer)",
    "setup.unavailable": "utilgjengelig",
    "setup.source_weather": "værvarsel",
    "setup.not_configured": "ikke konfigurert",
    "setup.click_to_assign_title": "{label} — klikk for å tildele",
    "setup.unset_count": "{n} valgfrie innganger er ikke satt",
    "setup.unset_count_one": "1 valgfri inngang er ikke satt",
    "setup.fold_show": "Vis de {n} usatte inngangene",
    "setup.fold_hide": "Skjul de {n} usatte inngangene",
    "setup.configure": "Konfigurer",
    "setup.configure_page": "Konfigurer: {page}",
    "setup.configure_dest": "Konfigurer åpner denne integrasjonen under Innstillinger → Enheter og tjenester. Home Assistant har ingen lenke rett til en alternativside, så velg derfra Konfigurer → {find} (eller den aktuelle gruppen) → siden som er navngitt på knappen.",
    "setup.page_find_setting": "Finn en innstilling",
    "setup.type_outside": "uteluft",
    "setup.type_heat_source": "varmekilde",
    "setup.type_valve": "shuntventil",
    "setup.type_store": "varmelager",
    "setup.type_hot_water": "varmtvannslager",
    "setup.type_coil": "varmelager med varmtvannsspiral",
    "setup.type_coil_off": "varmelager med en varmtvannsspiral som ikke er modellert",
    "setup.type_radiator": "radiatorkrets",
    "setup.type_slab": "gulvvarmekrets i plate",
    "setup.page_entities": "Sensorer og entiteter",
    "setup.page_entities_pump": "Varmepumpetelemetri",
    "setup.page_building": "Varmesystem og varmelager",
    "setup.page_hot_water_tank": "Varmtvannsbereder og tilløp",
    "setup.picker_aria": "Entitet for {slot}",
    "setup.picker_none": "(ikke konfigurert)",
    "setup.assign": "Tildel",
    "setup.cancel": "Avbryt",
    "setup.picker_count": "{n} samsvarende {domains}-entiteter.",
    "setup.picker_filter_placeholder": "Skriv for å begrense listen…",
    "setup.picker_filter_aria": "Filtrer entiteter for {slot}",
    "setup.picker_showing": "Viser {n} av {total} — skriv for å begrense.",
    "setup.picker_no_match": "Ingenting samsvarer med \"{q}\".",
    "setup.picker_missing": "ikke tilgjengelig akkurat nå",
    "setup.confirm_clear": "Bekreft: fjern denne sensoren",
    "setup.confirm_clear_hint": "Dette fjerner {entity} fra \"{label}\" og laster integrasjonen på nytt. Trykk Tildel igjen for å bekrefte.",
    "setup.assigned_reloading": "Tildelte {entity}. Laster på nytt…",
    "setup.cleared_reloading": "Fjernet. Laster på nytt…",
    "setup.manual_setpoint": "Manuelt settpunkt (°C)",
    "setup.manual_setpoint_aria": "Manuelt ventilsettpunkt i grader Celsius",
    "setup.manual_setpoint_hint": "Brukes når ingen målsensor er tildelt. 0 bruker toppen av komfortområdet.",
    "setup.setpoint_reloading": "Settpunkt {n} °C. Laster på nytt…",
    "errors.not_connected": "Ikke koblet til Home Assistant.",
    "errors.invalid_window_time": "Vinduet \"{window}\" er ikke et gyldig klokkeslett.",
    "errors.day_start_equals_end": "Oppvarmingsdagen starter og slutter samme time, noe som ikke ville latt noen komfortperiode være igjen.",
    "errors.could_not_apply": "Kunne ikke bruke: {err}",
    "errors.could_not_clear": "Kunne ikke fjerne: {err}",
    "errors.could_not_save": "Kunne ikke lagre: {err}",
    "errors.could_not_simulate": "Kunne ikke simulere: {err}",
    "errors.no_answer": "Ingen svar fra optimalisatoren.",
    "errors.could_not_save_layout": "Kunne ikke lagre layouten: {err}",
    "errors.could_not_assign": "Kunne ikke tildele: {err}",
    "errors.diag_space": "Romoppvarming",
    "errors.diag_dhw": "Varmtvann",
    "errors.no_plan_data": "Ingen plandata tilgjengelig ennå.",
    "errors.diag_not_found": "{label}: ingen entitet funnet. Lette etter <code>{id}</code>. Sjekk entitets-ID-en under Utviklerverktøy &gt; Tilstander og sett <code>{kind}_entity</code> i kortets konfigurasjon.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> er {state}.",
    "errors.diag_no_forecast": "{label}: <code>{id}</code> har ingen forecast-attributt ennå. Den vises etter den første optimaliseringskjøringen.",
    "errors.diag_empty_forecast": "{label}: <code>{id}</code> publiserte en tom prognose.",
    "errors.diag_out_of_window": "{label}: <code>{id}</code> har {n} punkter, men ingen faller innenfor det valgte vinduet.",
    "errors.cfg_not_object": "heatpump-optimizer-card: konfigurasjonen må være et objekt",
    "errors.cfg_space_entity": "heatpump-optimizer-card: 'space_entity' må være en streng med entitets-ID",
    "errors.cfg_dhw_entity": "heatpump-optimizer-card: 'dhw_entity' må være en streng med entitets-ID",
    "errors.cfg_solar_entity": "heatpump-optimizer-card: 'solar_entity' må være en streng med entitets-ID",
    "errors.cfg_what_if": "heatpump-optimizer-card: 'what_if' må være true eller false",
    "errors.cfg_hours": "heatpump-optimizer-card: 'hours' må være et tall mellom 1 og 168",
    "errors.cfg_title": "heatpump-optimizer-card: 'title' må være en streng",
    "errors.cfg_series": "heatpump-optimizer-card: 'series' må være en mapping",
    "errors.cfg_series_unknown": "heatpump-optimizer-card: ukjent serie '{k}' i 'series'",
    "errors.cfg_series_visibility": "heatpump-optimizer-card: synligheten til serien '{k}' må være true eller false",
    "errors.cfg_show_stats": "heatpump-optimizer-card: 'show_stats' må være true eller false",
    "errors.cfg_show_boost": "heatpump-optimizer-card: 'show_boost' må være true eller false",
    "headline.savings": "Beregnet besparelse",
    "headline.savings_title": "Anslått besparelse for gjeldende plan sammenlignet med uoptimalisert oppvarming.",
    "headline.savings_caveat": "mot uoptimalisert oppvarming",
    "headline.score": "Optimaliseringsscore",
    "headline.score_title": "Hvor godt hele installasjonen er satt opp og fungerer, 0–100.",
    "headline.score_click_hint": "Klikk for å se hva scoren består av.",
    "score.part_overall": "Gjennomsnittet av varmepumpens og driftens score, de som har grunnlag. Husets score vises, men inngår ikke i gjennomsnittet. Ikke en egen score.",
    "score.part_envelope": "Huset: klimaskallets varmetap i W/K, korrigert for termisk masse, mot det som er typisk for den konfigurerte hustypen og byggeperioden. 50 er typisk for den typen og perioden; over er tettere, under utettere. Aldri 0 — det betyr bare ingen data.",
    "score.part_machine": "Varmepumpen: målt COP — levert varme per kWh strøm, fra en varmemåler over en effektmåler, ingen av dem et anslag — i hvert utebånd på 3 °C, mot pumpens egen historikk i det båndet. 100 er som historikken; hvert poeng under er et varig COP-underskudd (se COP-helsediagnostikken). Et bånd overvåkes når det har 20 prøver; ingen score ennå betyr at ingen bånd har det — ikke null. Uten en målt varmeavlesning finnes det ingen score i det hele tatt.",
    "score.part_operation": "Driften: om planen kjøper på de billige timene. Hver dags energi prises mot dagens flate gjennomsnittlige spotpris — å kjøpe 20 % under flatt gir 100, på eller over flatt gir 0 — og scoren er gjennomsnittet av de siste dagene. Ingen score betyr at ingen dag med pris er vurdert ennå — ikke null.",
    "score.no_evidence": "Ingen grunnlag ennå — ikke null.",
    "score.reason_no_house_model": "Ingen husmodell: termisk masse eller varmetap er ikke konfigurert.",
    "score.reason_heat_loss_learning": "Lærer fortsatt husets varmetap.",
    "score.reason_heat_loss_refit_disagrees": "Det lærte varmetapet stemmer ikke med de siste dagene; en ny tilpasning tilbys.",
    "score.reason_cop_watch_learning": "Ikke nok COP-data ennå til å overvåke varmepumpen.",
    "score.reason_cop_unmeasurable": "COP kan ikke måles i denne installasjonen, så varmepumpen får ingen score: det kreves en varmemengdemåler eller varmeeffektmåler som dekker varmekretsen og en effektmåler, ingen av dem et anslag.",
    "score.reason_no_scored_day": "Venter på den første vurderte dagen.",
    "score.reason_free_price_reset": "Nullstilt etter en rekke dager med gratis strøm; venter på en dag med pris.",
    "score.reason_first_scored_day": "Venter på den første vurderte dagen.",
    "score.label_envelope": "Huset",
    "score.driver_loss_vs_typical": "konfigurert varmetap mot typisk for typen og perioden",
    "score.driver_learned_heat_loss": "lært varmetap mot konfigurert",
    "score.driver_thermal_mass": "korrigering for termisk masse",
    "score.driver_typical": "typisk for sin type og periode",
    "score.driver_cop_shortfall": "COP under egen historikk",
    "score.driver_cheap_hours": "energi kjøpt under dagens gjennomsnittspris",
    "score.driver_dear_hours": "energi kjøpt over dagens gjennomsnittspris",
    "score.driver_earlier_days": "dager vurdert før disse driverne ble lagret",
    "score.driver_typical_machine": "som sin egen COP-historikk",
    "score.driver_typical_operation": "kjøpt til dagens flate gjennomsnittspris",
    "score.evidence_bands": "prøver per utebånd, {required} kreves: {bands}",
    "score.evidence_band": "{lo} til {hi} °C: {n} prøver",
    "score.evidence_band_dhw": "{lo} til {hi} °C varmtvann: {n} prøver",
    "score.evidence_empty": "ingen COP-prøver ennå",
    "score.evidence_frozen": "{n} avvist mens læringen var frosset",
    "score.label_machine": "Varmepumpen",
    "score.label_operation": "Driften",
    "headline.savings_pct": "({pct} %)",
    "fold.narrative_title": "Plan etter årsak",
    "fold.narrative_total": "{kwh} kWh · {cost} totalt",
    "fold.hint": "Klikk for å vise eller skjule detaljene.",
    "whynow.title": "Hvorfor nå",
    "whynow.metric": "Årsakene som veier på denne timens plan. Hver rad er én årsak: pilen viser om den presser varmepumpen til å gå eller hvile, og prosenten er dens andel av den totale påvirkningen denne timen. En høy andel betyr at årsaken presser hardest; planen veier hele døgnets timer mot hverandre, så varmepumpen kan likevel gjøre det motsatte denne timen. Ingen data betyr at optimalisatoren ennå ikke har noen plan for denne timen, for eksempel før første beregning eller når prisprognosen mangler.",
    "whynow.no_data": "Ingen data",
    "whynow.all_neutral": "Ingen påvirkning nå fra noen årsak.",
    "whynow.dir_run": "presser mot drift",
    "whynow.dir_idle": "presser mot hvile",
    "whynow.dir_neutral": "ingen påvirkning nå",
    "whynow.weight": "{sign}{w} %",
    "whynow.driver_price_rank": "Prisrangering",
    "whynow.explain_price_rank": "Hvor billig denne perioden er mot resten av planen: den billigste perioden presser helt mot drift, den dyreste mot hvile.",
    "whynow.driver_comfort_floor": "Komfortgrense",
    "whynow.explain_comfort_floor": "Hvor langt rommet ligger fra midten av komfortområdet, over komfortgrensen: under midten presser mot drift, over midten mot hvile.",
    "whynow.driver_room_lift": "Romløft",
    "whynow.explain_room_lift": "Hvor mye et rom under måltemperaturen løfter komfortgrensen i denne perioden; det presser bare mot drift.",
    "whynow.driver_mold_guard": "Muggvern",
    "whynow.explain_mold_guard": "Hvor mye muggvernet løfter den laveste tillatte temperaturen over komfortminimum i denne perioden; det presser bare mot drift.",
    "whynow.driver_away": "Borte",
    "whynow.explain_away": "Hvor mye bortemodus eller feriekalenderen senker den laveste tillatte temperaturen; det presser bare mot hvile.",
    "whynow.driver_forecast": "Prognose",
    "whynow.explain_forecast": "Været i denne perioden mot de neste 8 timene: kaldere, mer vind eller mer nedbør fremover presser mot drift nå, mer sol fremover mot hvile.",
    "tiles.price_now": "Pris nå",
    "tiles.planned": "Planlagt oppvarming",
    "tiles.planned_title": "Strøm som gjeldende plan bruker til oppvarming over horisonten sin.",
    "tiles.cost": "Plankostnad",
    "tiles.cost_title": "Hva strømmen i gjeldende plan koster over horisonten sin.",
    "tiles.indoor": "Inne",
    "status.heating_space": "Varmer rom",
    "status.heating_dhw": "Varmer varmtvann",
    "status.heating_both": "Varmer rom+varmtvann",
    "status.external_heat": "Ekstern varme oppdaget",
    "status.external_heat_title": "Noe annet enn varmepumpen varmer beholderne. Planlagt oppvarming holdes tilbake så lenge de holder seg varme nok.",
    "status.idle": "Hviler",
    "status.stale": "Planen er utdatert",
    "status.stale_title": "Ingen ny plan på mer enn {minutes} min. I auto- og økonomimodus går pumpen på sin egen kurve til en beregning lykkes.",
    "status.fallback": "Reserve: pumpens egen kurve",
    "status.fallback_title": "Integrasjonen har ingen plan ennå, så pumpen går på sin egen kurve.",
    "status.manual": "Manuell plan til {time}",
    "status.manual_open": "Manuell plan",
    "slots.slot_aria": "{lane} {start}–{end}. Trykk Enter for handlinger, Delete for å fjerne.",
    "slots.lane_aria": "Banen {lane}. Trykk Enter for å legge til en periode.",
    "slots.group_aria": "{lane} {times}. Trykk Enter eller Delete for å velge en periode.",
    "editor.title": "Tittel",
    "editor.space_entity": "Sensor for oppvarmingsplan",
    "editor.dhw_entity": "Sensor for varmtvannsplan",
    "editor.solar_entity": "Sensor for solinnstråling",
    "editor.hours": "Timer som vises",
    "editor.what_if": "Vis timeplanredigereren",
    "editor.show_stats": "Vis nøkkeltallene",
    "editor.show_boost": "Vis boostkontrollene",
    "editor.currency": "Valuta",
    "editor.series": "Serier som vises som standard",
  },

  da: {
    "header.default_title": "Varmepumpeplan",
    "header.enlarge": "Forstør",
    "header.enlarge_chart": "Forstør diagrammet",
    "header.tab_plan": "Plan",
    "header.tab_setup": "Opsætning",
    "header.tab_savings": "Besparelser",
    "header.tab_advisor": "Rådgiver",
    "header.tab_health": "Sundhed",
    "health.inputs": "Input",
    "health.plan": "Plan",
    "health.learning": "Lærer stadig",
    "health.checklist": "Tjekliste til første plan",
    "health.fresh": "Frisk",
    "health.stale": "Forældet",
    "health.p_unavailable": "Utilgængelig",
    "health.p_missing_entity": "Entiteten blev ikke fundet",
    "health.p_not_numeric": "Ikke et tal",
    "health.p_implausible": "Uden for området",
    "health.p_unknown_value": "Ukendt tilstand",
    "health.p_not_boolean": "Ikke et ja/nej-flag",
    "health.p_unknown_unit": "Ukendt enhed",
    "health.p_no_flow": "Ingen flow under drift",
    "health.p_not_configured": "Ikke sat op",
    "health.ago": "{age} siden",
    "health.limit": "grænse {limit}",
    "health.no_age": "ingen aflæsning",
    "health.pill_ok": "Alle input er friske",
    "health.pill_one": "1 inputproblem",
    "health.pill_other": "{n} inputproblemer",
    "health.solved": "Løst for {age} siden",
    "health.next_solve": "Næste beregning om {age}",
    "health.next_due": "Næste beregning er forfalden nu",
    "health.steps": "{n} trin",
    "health.solve_time": "{s} s",
    "health.input_away_presence_entity": "Indikator for fravær",
    "health.input_buffer_room_temp_entity": "Lufttemperaturføler ved buffertanken",
    "health.input_buffer_tank_temp_entity": "Sensor for temperatur i buffertanken",
    "health.input_buffer_tank_temp_entity_system_water": "Sensor for temperatur i systemvandet",
    "health.input_compressor_freq_entity": "Entitet for kompressorfrekvens",
    "health.input_dhw_disinfection_switch_entity": "Pumpens desinfektionskontakt",
    "health.input_dhw_inlet_entity": "Sensor for indløb af koldt vand",
    "health.input_dhw_setpoint_entity": "Setpunktentitet for varmepumpens DHW",
    "health.input_dhw_temp_entity": "Sensor for temperatur i varmtvandsbeholderen",
    "health.input_external_heat_entity": "Sensor på kedel eller aftræk",
    "health.input_hybrid_source_cost_entity": "Prisentitet",
    "health.input_hybrid_source_availability_entity": "Sæsonkontakt",
    "health.input_floor_return_temp_entity": "Sensor for returtemperatur i gulv- eller radiatorkredsen",
    "health.input_floor_return_temp_entity_floor": "Sensor for returtemperatur i gulvvarmen",
    "health.input_floor_return_temp_entity_radiators": "Sensor for returtemperatur i radiatorkredsen",
    "health.input_flow_meter_entity": "Vandflowsensor",
    "health.input_house_flow_meter_entity": "Flowsensor for huskredsen",
    "health.input_house_supply_temp_entity": "Fremløbstemperatur for huskredsen",
    "health.input_house_return_temp_entity": "Returtemperatur for huskredsen",
    "health.input_grid_fee_entity": "Live-sensor for gebyr",
    "health.input_heat_pump_backup_heater_entity": "Reservevarme til rumopvarmning",
    "health.input_heat_pump_duty_entity": "Igangværende drift",
    "health.input_heat_pump_capacity_limited_entity": "Begrænset effekt (nattilstand)",
    "health.input_heat_pump_cop_entity": "COP-sensor for varmepumpen",
    "health.input_heat_pump_defrost_entity": "Afrimning",
    "health.input_heat_pump_dhw_booster_entity": "Elpatron i varmtvandsbeholderen",
    "health.input_heat_pump_energy_entity": "Energimåler for varmepumpen",
    "health.input_heat_pump_fault_entity": "Fejlalarm",
    "health.input_heat_pump_heat_energy_entity": "Varmeenergimåler for varmepumpen",
    "health.input_heat_pump_mode_entity": "Varmepumpens driftstilstand",
    "health.input_space_hysteresis_entity": "Hysterese for opvarmningsstart",
    "health.input_dhw_hysteresis_entity": "Hysterese for start af varmt vand",
    "health.input_heat_pump_online_entity": "Pumpen er online",
    "health.input_heat_pump_power_entity": "Effektmåler for varmepumpen",
    "health.input_heat_pump_return_temp_entity": "Returtemperatur",
    "health.input_heat_pump_supply_temp_entity": "Fremløbstemperatur",
    "health.input_heat_pump_switch_entity": "Til/fra-kontakt til varmepumpen",
    "health.input_heat_pump_thermal_power_entity": "Termisk effektmåler for varmepumpen",
    "health.input_holiday_calendar_entity": "Kalender for helligdagsprofil",
    "health.input_house_power_entity": "Effektmåler for hele huset",
    "health.input_indoor_humidity_entity": "Sensor for fugtighed indendørs",
    "health.input_indoor_temp_entity": "Sensor for indetemperatur",
    "health.input_lower_floor_temp_entity": "Sensor for temperatur på nederste etage",
    "health.input_mixing_valve_target_entity": "Sensor for ventilens mål",
    "health.input_mixing_valve_write_entity": "Ventilens styringsentitet",
    "health.input_heat_curve_displace_entity": "Entitet for varmekurvens forskydning",
    "health.input_outdoor_temp_entity": "Sensor for udetemperatur",
    "health.input_price_entity": "Prissensor (Nord Pool eller lignende)",
    "health.input_pv_export_price_entity": "Entitet for eksportkompensation",
    "health.input_pv_production_entity": "Sensor for solproduktion",
    "health.input_solar_radiation_entity": "Sensor for solstråling",
    "health.input_space_circulation_pump_entity": "Kontakt til varmekredsens cirkulationspumpe",
    "health.input_space_setpoint_entity": "Setpunktentitet for rumopvarmning",
    "health.input_space_setpoint_high_limit_entity": "Styringens sensor for maksimalt setpunkt",
    "health.input_space_setpoint_low_limit_entity": "Styringens sensor for mindste setpunkt",
    "health.input_valve_outlet_temp_entity": "Temperatur efter blandeventilen for brænde/varmepumpe",
    "health.input_vvc_pump_entity": "Kontakt til cirkulationspumpe for varmt vand",
    "health.input_weather_entity": "Vejrprognose",
    "health.input_wood_tank_bottom_entity": "Sensor nederst i brændetanken",
    "health.input_wood_tank_top_entity": "Sensor øverst i brændetanken",
    "health.learn_savings": "Besparelse denne måned",
    "health.learn_savings_why": "Venter på den første måned med bogført besparelse",
    "health.learn_cop": "Varmepumpens COP",
    "health.learn_accuracy": "Forudsigelsesnøjagtighed",
    "health.learn_accuracy_why": "Venter på det første bedømte interval",
    "health.learn_score": "Optimeringsscore",
    "health.model": "Hvad modellen har lært",
    "health.model_heat_loss": "Husets varmetab",
    "health.model_solar": "Solindstråling",
    "health.model_lower": "Underetage",
    "health.model_tank": "Varmtvandsbeholderens afkøling",
    "health.model_cop": "Varmepumpens effektivitet",
    "health.model_gains": "Interne varmetilskud pr. time",
    "health.model_house": "Huset",
    "health.model_lower_floor": "Underetagen",
    "health.model_from": "Lært ud fra {n} målinger.",
    "health.model_estimate": "Stadig indstillingernes estimat: endnu ingen målinger.",
    "health.model_default": "Stadig indstillingernes værdi: endnu ingen målinger.",
    "health.model_learning": "Lærer: {n} af cirka {need} målinger.",
    "health.model_faster": "{what} taber varme {pct} % hurtigere, end indstillingerne estimerede.",
    "health.model_slower": "{what} taber varme {pct} % langsommere, end indstillingerne estimerede.",
    "health.model_as_set": "{what} taber varme, som indstillingerne estimerede.",
    "health.model_w_per_k": "{v} W/K",
    "health.model_window": "Vinduesskala {v}",
    "health.model_share": "{v} % af husets samlede estimat",
    "health.model_per_hour": "{v} °C i timen",
    "health.model_cop_normal": "Normal (COP-skala {v})",
    "health.model_cop_low": "Under sin egen historik",
    "health.model_cop_fine": "Ingen tegn på forringelse.",
    "health.model_cop_alarm": "Den leverer mindre varme pr. kWh end før; tjek filtre, afrimning og flow.",
    "health.model_gains_peak": "Mennesker, madlavning og apparater tilfører op til {kw} kW omkring kl. {hh}:00.",
    "health.support_title": "Ser noget forkert ud?",
    "health.support_detail": "Download diagnostik gemmer en fil til en fejlrapport: den indeholder den seneste diagnose, inputtenes tilstande, den aktuelle plan og det, modellen har lært, uden tokens, navne, personer, kalendere og placeringer.",
    "health.act_diagnostics": "Download diagnostik",
    "health.check_price": "Priskilde tilsluttet",
    "health.check_weather": "Vejrprognose tilgængelig",
    "health.check_indoor": "Indetemperatursensor",
    "health.check_control": "Varmepumpestyring tilsluttet",
    "health.check_power": "Effektmåler på varmepumpen: gør, at besparelser måles i stedet for at blive modelleret",
    "health.check_insight": "Nogle indsigtssensorer er slået fra som standard; Vis viser integrationens entiteter, også de deaktiverede, hvor du kan slå dem til",
    "health.act_assign": "Tildel",
    "health.act_show": "Vis",
    "health.input_other": "Input",
    "health.learner_waiting": "Venter: {why}.",
    "health.learner_wait_colder": "den lærer, når det er koldt nok udenfor",
    "health.learner_wait_darker": "den lærer i de mørke timer",
    "health.learner_wait_sunnier": "den lærer i solskin",
    "health.learner_frozen": "Sat på pause efter en boost indtil {time}.",
    "health.learner_frozen_any": "Sat på pause, mens en boost kører.",
    "health.learner_frozen_other": "Sat på pause, indtil dens input kan bruges igen.",
    "health.learner_waiting_any": "Venter på forhold, den kan lære i.",
    "health.learner_counting": "Lærer: {pct} % af de målinger, den har brug for.",
    "health.learner_eta": "Omkring {d} dage, til den er lært.",
    "health.learner_settling": "Lander på sin værdi: {pct} %.",
    "health.learner_settling_any": "Lander på sin værdi.",
    "health.model_unobservable": "Kan ikke observeres uden effektmåler.",
    "health.cop_measured": "Målt for {age} siden.",
    "health.cop_reason_heat_metered": "Målt med varmemåleren.",
    "health.cop_reason_not_measurable": "COP kan ikke måles på denne installation: den har ingen varmeaflæsning, og uden en er den viste effektivitet modellens egen. En varmeenergimåler eller en varmeeffektmåler, der dækker varmekredsen inklusive varmt brugsvand, ville kunne måle den.",
    "health.cop_reason_estimated_inputs": "COP kan ikke måles på denne installation: dens effekt- eller varmeaflæsning er pumpens eget estimat, så varme i forhold til effekt er producentmodellens COP. En ægte varmemåler og effektmåler, inklusive kredsen til varmt brugsvand, ville kunne måle den.",
    "health.cop_reason_no_heat_reading": "Varmemåleren gav ingen brugbar aflæsning i intervallet.",
    "health.cop_reason_sensor": "Målt med COP-sensoren.",
    "health.cop_reason_sensor_estimate": "COP kan ikke måles på denne installation: COP-sensoren er markeret som pumpens eget estimat. Den træner stadig effektivitetskorrektionen. En COP beregnet ud fra en ægte varmemåler og effektmåler ville kunne måle den.",
    "health.cop_reason_no_cop_reading": "COP-sensoren gav ingen brugbar aflæsning i intervallet.",
    "health.cop_reason_cop_learning_off": "Læring af COP-korrektionen er slået fra i indstillingerne.",
    "health.model_cop_map": "Dit kort (COP-skala {v})",
    "health.cop_map_learns": "Et ydelseskort er i brug: det, der læres, er én korrektionsfaktor på det, COP-skalaen.",
    "health.cop_map_fixed": "Læring er slået fra: planen læser COP fra dit ydelseskort ved den konfigurerede COP-skala, og intet læres.",
    "health.cop_reason_awaiting_draw_evidence": "Venter på at se, om effektforbruget følger planen.",
    "health.cop_reason_no_electric_meter": "Kræver en effekt- eller energimåler på varmepumpen.",
    "health.cop_reason_no_measured_power": "Venter på en effektaflæsning fra varmepumpen.",
    "health.cop_reason_learners_frozen": "Indlæringen er sat på pause.",
    "health.cop_reason_duty_floor": "Varmepumpen kørte for lidt i intervallet til at kunne bedømmes.",
    "health.cop_reason_frost_band": "Sprunget over i frostbåndet, hvor afrimning forvrænger aflæsningen.",
    "health.cop_reason_draw_distorted": "Effektforbruget blev forvrænget af noget andet i intervallet.",
    "health.cop_reason_tracking_gate": "Pumpens effektforbrug i forhold til planen afveg mere end 30 % fra sit seneste gennemsnit i intervallet.",
    "health.cop_reason_draw_off_ask": "Effektforbruget afveg fra det, planen bad om.",
    "health.cop_reason_blended_duty": "Rumvarme og varmt brugsvand delte intervallet, så ingen af dem kan bedømmes.",
    "health.cop_reason_modelled_cop": "Modellens egen effektivitet for intervallet var ubrugelig (0,1 eller lavere), så der var intet at sammenligne med.",
    "health.cop_reason_observed_cop": "Den målte effektivitet lå uden for det sandsynlige område.",
    "health.cop_reason_span_open": "Venter på, at målerens interval lukkes.",
    "health.cop_reason_unaligned_meters": "Varme- og effektmåleren blev ikke aflæst på de samme tidspunkter.",
    "health.cop_reason_counter_reset": "Varmemålerens tæller blev nulstillet.",
    "health.cop_reason_counter_rollover": "Varmemålerens tæller løb rundt.",
    "health.cop_reason_counter_resolution": "Varmemålerens tæller er for grov til intervallet.",
    "health.cop_reason_span_too_long": "Målerens interval blev for langt til at kunne bruges.",
    "health.metric_heat_loss": "Hvor hurtigt huset taber varme, i watt pr. graders forskel mellem inde og ude. Højere betyder et mere utæt hus; uden målinger er det indstillingernes estimat.",
    "health.metric_solar": "Hvor meget af solens varme vinduerne lukker ind i forhold til indstillingerne. Over 1 lukker mere ind; uden målinger er det indstillingernes værdi.",
    "health.metric_lower": "Underetagens varmetab som andel af husets samlede estimat for den: indstillingernes værdi med hele husets indlærte korrektion. Over 100 % taber mere; uden målinger er det 100 %.",
    "health.metric_tank": "Hvor hurtigt varmtvandsbeholderen afkøles, når pumpen er slukket, i °C i timen. Lavere betyder bedre isoleret; uden målinger er det den hastighed, der er angivet i indstillingerne.",
    "health.metric_cop": "Om varmepumpen stadig leverer lige så meget varme pr. kWh som tidligere. En streg betyder, at den endnu ikke overvåges.",
    "health.metric_gains": "Varme fra mennesker, madlavning og apparater pr. time på døgnet, i kW, som planen regner som gratis opvarmning. Højere søjler betyder mere gratis varme; uden målinger regner planen med indstillingen for fast internt varmetilskud.",
    "health.debug_title": "Indsamling til fejlsøgning",
    "health.debug_off": "Fra. Når en fejlrapport beder om det, optager Start en uges cyklusser i diagnosefilen.",
    "health.debug_active": "Indsamler: {rows} poster indtil nu, omkring {days} dage tilbage.",
    "health.debug_final": "Færdig med {rows} poster. Download diagnostik for at beholde dem.",
    "health.debug_confirm": "Starter du igen, kasseres den afsluttede indsamling. Download diagnostik først for at beholde den, og tryk derefter på Start igen.",
    "health.act_debug_start": "Start",
    "advisor.heading": "Sensorer, der ville gøre modellen mere præcis",
    "advisor.empty": "Alle valgfrie temperatursensorer på dette anlæg er allerede konfigureret.",
    "advisor.estimated": "estimeret",
    "advisor.basis_history": "Estimat fra en genafspilning drevet af denne installations målte effektforbrug.",
    "advisor.basis_config": "Estimat fra en genafspilning drevet af konfigurerede standardværdier — endnu intet målt effektforbrug.",
    "advisor.spread_note": "Hvor langt fra hinanden modellens egne temperaturprognoser kan ligge, indtil denne sensor fastlåser dem.",
    "advisor.unpriced_heading": "Prissættes ikke af dette estimat",
    "advisor.reason_weather_backed": "Udetemperaturen kommer allerede fra vejrentiteten; dette estimat kan ikke prissætte den ekstra nøjagtighed fra en lokal føler.",
    "advisor.reason_state_estimate": "Fodrer et tilstandsestimat, ikke en indlært modelparameter.",
    "advisor.reason_no_clamped_parameter": "Dens indlæring tilpasser størrelser, som dette estimat ikke har noget målebånd for.",
    "advisor.act_hint": "Vælg en sensor for at tildele den på siden Opsætning.",
    "advisor.inbox_heading": "Værd at gøre",
    "advisor.inbox_empty": "Intet at gøre: planen er allerede så billig, som dine indstillinger tillader.",
    "advisor.optin_heading": "Flere råd, når de slås til",
    "advisor.value_month": "≈ {value} {currency}/måned",
    "advisor.no_value": "intet estimat",
    "advisor.waiting": "Lærer stadig: {reason}",
    "advisor.unavailable": "Dette råd er ikke tilgængeligt lige nu",
    "advisor.gap_title": "Tilføj en {label}-sensor",
    "advisor.gap_detail": "Modellen prissætter den manglende sensor.",
    "advisor.act_assign": "Tildel sensor",
    "advisor.dhw_title": "Setpunkt for varmt brugsvand {from} → {to} °C",
    "advisor.dhw_detail": "Det billigste setpunkt, der stadig dækker dit største forbrug.",
    "advisor.valve_title": "Ventilmål {to} °C",
    "advisor.valve_detail": "Nu {from} °C. {reason}",
    "advisor.act_apply": "Anvend",
    "advisor.act_settings": "Åbn indstillinger",
    "advisor.degree_title": "Det er billigere at holde huset en grad køligere",
    "advisor.degree_detail": "At holde det en grad varmere koster {up} {currency}/måned mere (et gennemsnit over {days} dage).",
    "advisor.degree_unsettled": "Vises ikke endnu: over de seneste {days} dage blev en grad køligere og en grad varmere ikke prissat i den rækkefølge, som opvarmning følger.",
    "advisor.act_degree": "Prøv i what-if",
    "advisor.optin_degree": "Prisen på en grad",
    "advisor.applied": "Ventilmål sat til {to} °C.",
    "advisor.applied_setpoint": "Setpunkt for varmt brugsvand sat til {to} °C.",
    "advisor.apply_failed": "Kunne ikke anvende: {error}",
    "advisor.refit_title": "Genstart varmetabsmodellen på {to} (nu {from})",
    "advisor.refit_detail": "Gentilpasset ud fra {days} rolige dage ({pairs} intervaller) siden den seneste boost eller gendannelse; omkring ±{band} % usikkerhed. Intet ændres, før du accepterer.",
    "advisor.refit_wait_title": "Gentilpasning af varmetab afventer",
    "advisor.refit_wait_detail": "Prognoserne driver. En gentilpasning kræver {need} rolige dage med grundlag; {days} indtil nu.",
    "advisor.restore_title": "Gendan modellen fra {when}",
    "advisor.restore_detail": "Den seneste kendte gode indlærte tilstand, gemt før driften begyndte.",
    "advisor.act_adopt": "Accepter gentilpasning",
    "advisor.act_restore": "Gendan",
    "advisor.restarted": "Den indlærte model blev genstartet.",
    "advisor.optin_wood": "Brændeovnens timing",
    "advisor.optin_fuse": "Sikringsstørrelse",
    "advisor.optin_frequency": "Kompressorfrekvens",
    "advisor.optin_sensor_off": "slå derefter dens sensor til i entitetsindstillingerne: den er slået fra som standard",
    "advisor.step_tuning": "Konfigurer → Besparelse, elnet og sol → Besparelse eller komfort",
    "advisor.step_building": "Konfigurer → Varmesystem og bygning → Varmesystem og varmelager",
    "advisor.step_grid": "Konfigurer → Besparelse, elnet og sol → Nettariffer og sikringsbeskyttelse → Spidstarif på nettet, derefter Besparelse, elnet og sol → Nettariffer og sikringsbeskyttelse → Sikring og spidsbeskyttelse",
    "advisor.step_metering": "Konfigurer → Sensorer og varmepumpe → Effekt- og solsensorer",
    "advisor.feedback_title": "Tilføj en sensor til varmepumpens effekt, energi, frekvens eller flow",
    "advisor.feedback_detail": "Uden en kan planlæggeren ikke se, hvad pumpen faktisk trækker, og uden den findes der intet pålideligt estimat. Én er nok: {list}.",
    "advisor.feedback_power": "effekt",
    "advisor.feedback_energy": "energi",
    "advisor.feedback_frequency": "kompressorfrekvens",
    "advisor.feedback_flow": "vandmassestrøm",
    "advisor.act_dismiss": "Afvis",
    "setup.assistant_title": "AI-opsætningsassistent",
    "setup.assistant_disclaimer": "Forslag kan være forkerte. Du gennemgår hver ændring på indstillingssiden, før noget gemmes. Ved kopiering og indsættelse forlader kun det anonymiserede opsætningsgrundlag Home Assistant til den assistent, du indsætter det i; komfort- og varmtvandstemperaturer foreslås aldrig.",
    "setup.assistant_btn_export": "Vis hvad der sendes",
    "setup.assistant_answer_ph": "Indsæt assistentens hpo-suggest/1 JSON-svar her...",
    "setup.assistant_btn_validate": "Validér",
    "setup.assistant_btn_apply": "Anvend",
    "setup.assistant_stage_hint": "Anvend klargør forslaget i 5 minutter og åbner Integrationsindstillinger — tryk på Konfigurér for at gennemgå og gemme. Engangsbrug; et forslag der ikke åbnes inden 5 minutter eller åbnes et andet sted skal anvendes igen.",
    "setup.assistant_col_setting": "Indstilling",
    "setup.assistant_col_current": "Nuværende",
    "setup.assistant_col_proposed": "Foreslået",
    "setup.assistant_col_reason": "Begrundelse",
    "setup.assistant_refused_head": "Afvist",
    "setup.assistant_unchanged_head": "Allerede som foreslået",
    "setup.assistant_empty": "Ingen ændringer at anvende.",
    "setup.assistant_applied": "Forslag klargjort i 5 minutter. Åbner indstillinger — tryk på Konfigurér for at gennemgå og gemme.",
    "setup.assistant_err": "Kunne ikke køre assistenthandlingen: {err}",
    "savings.col_month": "Måned",
    "savings.col_baseline": "Baseline",
    "savings.col_actual": "Faktisk",
    "savings.col_savings": "Besparelse",
    "savings.col_pct": "%",
    "savings.estimated": "estimeret",
    "savings.old_basis": "gammelt grundlag",
    "savings.below_meter_floor": "ingen besparelse angivet",
    "savings.meter_floor_note": "Der angives ingen besparelse for en måned, hvor baselinen brugte under halvdelen af den energi, måleren registrerede: en så lav baseline er en fejl, ikke en besparelse.",
    "savings.wood_not_counted": "brænde ikke medregnet",
    "savings.wood_note": "Besparelsen omfatter varme fra brænde. Brændets omkostning er ikke medregnet: prisen eller sensorerne, der anslår den, mangler.",
    "savings.wood_estimated": "Besparelsen fratrækker en anslået brændeomkostning.",
    "savings.hybrid_not_counted": "ekstrakilde ikke talt",
    "savings.hybrid_note": "Besparelsen inkluderer varme fra den ekstra varmekilde. Dens omkostning tælles ikke med: pris eller intervallets modellerede varme mangler.",
    "savings.hybrid_estimated": "Besparelsen trækker brændstofomkostningen for den ekstra varmekilde fra.",
    "savings.empty": "Endnu ingen afsluttede besparelsesmåneder.",
    "receipt.closed": "{month} · afsluttet",
    "receipt.saved": "Sparet {amount} {unit} ({pct}) i forhold til en almindelig termostat",
    "receipt.col_line": "Linje",
    "receipt.col_basis": "Grundlag",
    "receipt.col_cost": "Omkostning",
    "receipt.line_spot": "Spotenergi",
    "receipt.line_grid_fee": "Netenergigebyr",
    "receipt.line_capacity": "Effektafgift",
    "receipt.line_immersion": "Elpatron",
    "receipt.line_dhw_booster": "Elpatron i beholder",
    "receipt.line_backup_heater": "Tilskudsvarme",
    "receipt.line_wear": "Kompressorslid",
    "receipt.total": "I alt",
    "receipt.not_priced": "ikke prissat",
    "receipt.peak": "spids {kw} kW",
    "receipt.starts": "{n} starter",
    "receipt.covers": "Dækker {lines}. Besparelsestallet sammenligner kun spotprisen og netgebyret pr. kWh.",
    "receipt.by_reason": "Hvor pengene gik hen",
    "replay.title": "I går: planen mod virkeligheden",
    "replay.promised": "Lovet af planen kl. {time}",
    "replay.measured": "Målt",
    "replay.indoor": "Indetemperatur",
    "replay.cost": "Omkostning",
    "replay.cost_unit": "{unit}, akkumuleret",
    "replay.summary_temp": "Indendørs afveg i gennemsnit {dev} °C fra det lovede.",
    "replay.summary_cost": "Det kostede {measured} {unit} mod {promised} {unit} lovet.",
    "replay.no_meter": "Ingen effektmåler, så omkostningen blev ikke målt.",
    "header.close": "Luk",
    "series.price": "Elpris",
    "series.dhw_slots": "Opvarmning af brugsvand",
    "series.space_slots": "Rumopvarmning",
    "series.actioned": "Gennemført effekt",
    "series.quiet_silent": "Lydløst vindue",
    "series.quiet_off": "Slukket vindue",
    "tooltip.actioned": "Gennemført",
    "series.outdoor": "Udetemperatur",
    "series.dhw_temp": "Temperatur i varmtvandsbeholder",
    "series.house_temp": "Husets temperatur",
    "series.solar": "Solindstråling",
    "series.heat_space": "Varmepris, rumopvarmning",
    "series.heat_dhw": "Varmepris, varmt vand",
    "series.heat_source": "Varmepris, ekstern kilde",
    "series.heat_note": "Elpris ÷ planlagt COP ved trinnets start, før dellasttab.",
    "series.heat_source_note": "Ekstern varmekildes omkostning pr. leveret kWh varme.",
    "series.heat_unit": "/kWh varme",
    "wood.alert": "Det er billigere at fyre med brænde end i mindst én resterende varmepumpetime.",
    "away.toggle": "Ude",
    "away.return": "Hjem",
    "away.status_presence": "Ude (tilstedeværelse)",
    "boost.dhw": "Boost af varmt brugsvand",
    "boost.space": "Boost af opvarmning",
    "boost.pill": "{hours} t",
    "boost.start_dhw": "Boost varmt brugsvand i {hours} timer",
    "boost.start_space": "Boost opvarmning i {hours} timer",
    "boost.starting": "Starter…",
    "boost.left": "{left} tilbage · til {time}",
    "boost.ending": "Afslutter…",
    "boost.running": "Kører",
    "boost.extend": "+1 t",
    "boost.stop": "Stop",
    "boost.blocked_dhw": "Varmt brugsvand er blokeret; et boost ophæver blokeringen",
    "boost.blocked_space": "Rumopvarmning er blokeret; et boost ophæver blokeringen",
    "boost.mode_on": "Boost-tilstand er slået til for hele planen",
    "boost.block": "Bloker",
    "boost.block_sub": "Opvarmning, køling og varmt brugsvand",
    "boost.block_sub_nodhw": "Opvarmning og køling",
    "boost.start_block": "Bloker i {hours} timer",
    "boost.free_dhw": "Varmt brugsvand er ikke blokeret",
    "boost.free_space": "Opvarmning er ikke blokeret",
    "boost.held": "Holdt tilbage: {reason}",
    "boost.cooling_continues": "Køling fortsætter: der er ikke konfigureret nogen forsyningskontakt",
    "boost.no_entry": "Dette kort kan ikke se, hvilken varmepumpe det hører til, så det sendte intet boost; genindlæs siden og prøv igen",
    "setup.tanks": "Beholdere",
    "setup.tank_dhw": "Varmtvandsbeholder",
    "setup.tank_wood": "Brændetank",
    "series.upper_floor": "Øverste etage",
    "series.lower_floor": "Underetage",
    "series.lower_floor_modelled": "Underetage (modelleret)",
    "legend.multi_trace_title": "{label} ({unit}) — også tegnet: {names}. Hold musen over diagrammet for at aflæse hver kurve.",
    "series.dhw_band": "Varmt brugsvand, forventet fejl",
    "series.dhw_band_note": "Stiplet: modellens forventede fejl, som vokser, jo længere frem det går. Udeblir, indtil der er nok historik.",
    "series.dhw_band_note_floored": "Stiplet: modellens forventede fejl, som vokser, jo længere frem det går. Inden for et behovsvindue er den nedre kant sat til vinduets minimum. Udeblir, indtil der er nok historik.",
    "plan.now": "nu",
    "plan.now_temp": "{temp} °C",
    "plan.space_blocked": "Ingen rumopvarmning i pumpens aktuelle tilstand: husets kurve er planens løfte, ikke det, pumpen udfører.",
    "plan.estimated_prices": "estimerede priser",
    "plan.zoom_out": "Zoom ud",
    "plan.zoom_in": "Zoom ind",
    "plan.show_whole_plan": "Vis hele planen",
    "plan.history_loading": "Indlæser historik…",
    "plan.history_unavailable": "Ingen registreret historik for disse sensorer — recorderen er måske slukket, eller fortiden blev aldrig registreret.",
    "plan.price_estimated": "Prisen er estimeret, endnu ikke offentliggjort",
    "plan.shared_step_tooltip": "Delt trin: pumpen skifter mellem kredse — varmt brugsvand først. Samlet {kw} kW holder sig under pumpens maksimum.",
    "plan.shared_band_title": "Rumopvarmning og varmt brugsvand deler disse kvarterer: pumpen skifter mellem kredse inden for hvert trin, varmt brugsvand først. Deres samlede effekt overstiger aldrig varmepumpens maksimum — det er tidsdeling, ikke dobbeltbooking.",
    "reasons.comfort_floor": "Holder minimumstemperaturen",
    "reasons.room_floor": "Hæver bunden for et rum under sit mål",
    "reasons.cheap_price": "Billigste timer",
    "reasons.preheat_weather": "Forvarmer inden koldere vejr",
    "reasons.scheduled": "Holder huset på målet",
    "reasons.terminal_value": "Efterlader huset varmt ud over horisonten",
    "reasons.solar_surplus": "Bruger solcelleoverskud",
    "reasons.dhw_window": "Lader beholderen op inden for et vindue for varmt brugsvand",
    "reasons.dhw_ready": "Gør beholderen klar til et behovsvindue",
    "reasons.dhw_preheat": "Lader beholderen op uden for vinduerne for varmt brugsvand",
    "reasons.legionella": "Anti-legionella-cyklus",
    "reasons.manual_plan": "Du planlagde dette",
    "reasons.pump_mode": "Sat på pause af pumpens driftstilstand (indstilles på selve enheden)",
    "reasons.pump_mode_dhw": "Intet varmt brugsvand: pumpens driftstilstand -- indstillet på selve enheden -- kan ikke opvarme vand (kun varme eller køling). Skift enheden til en tilstand, der omfatter varmt brugsvand.",
    "reasons.pump_mode_space": "Ingen opvarmning: pumpens driftstilstand -- indstillet på selve enheden -- kan ikke opvarme rum (kun varmt brugsvand eller køling). Skift enheden til en opvarmningstilstand.",
    "reasons.idle": "Opvarmer ikke",
    "reasons.boost": "Et boost, du slog til",
    "reasons.block": "En blokering, du slog til",
    "reasons.comfort_mode": "Komforttilstand, du valgte",
    "reasons.system_identification": "Måler huset (trinresponstest)",
    "reasons.untagged": "Intet planlagt trin at henføre det til",
    "why.space_off": "Rumopvarmning slukket",
    "why.dhw_off": "Varmt brugsvand slukket",
    "why.both_off": "Rumopvarmning og varmt brugsvand slukket",
    "why.likely": "Sandsynligvis fordi:",
    "why.because": "Fordi:",
    "why.sub_other": "den anden kanal har kapaciteten",
    "why.sub_fuse": "sikringsgrænsen begrænser opvarmningen",
    "why.sub_solar": "planen venter på solenergi",
    "why.sub_dearer": "denne time er dyrere end de timer, planen bruger",
    "why.sub_coasting": "temperaturen er over bunden, så planen ruller på restvarmen",
    "why.price_rank": "{price} {unit} hører til de dyreste {pct} % af planen (billigste {min})",
    "why.coast_space": "huset ruller på varme lagret {from}–{to}",
    "why.coast_dhw": "beholderen blev opvarmet {from}–{to}",
    "why.next_space": "den næste opvarmning er kl. {time} til {price} {unit}",
    "why.next_dhw": "den næste opvarmning af varmt brugsvand er kl. {time} til {price} {unit}",
    "why.tank_above": "beholderen er på {temp} °C, over minimum for varmt brugsvand på {min} °C",
    "why.solar_ahead": "et solcelleoverskud på op til {kw} kW forventes fra {time}",
    "slots.lane_dhw": "Varmt brugsvand",
    "slots.lane_space": "Opvarmning",
    "slots.lane_wood": "Brænde",
    "menu.remove_slot_dhw": "Fjern dette tidsrum for varmt brugsvand",
    "menu.remove_slot_space": "Fjern dette opvarmningstidsrum",
    "menu.add_slot_dhw": "Tilføj et tidsrum for varmt brugsvand her",
    "menu.add_slot_space": "Tilføj et opvarmningstidsrum her",
    "menu.remove_slot_at_dhw": "Fjern varmtvandstidsrummet {start}–{end}",
    "menu.remove_slot_at_space": "Fjern opvarmningstidsrummet {start}–{end}",
    "slots.no_plan_to_pin": "Ingen plan at fastlåse endnu.",
    "slots.applying": "Anvender…",
    "slots.until_suffix": " indtil {expiry}",
    "slots.pinned_result": "Fastlåst{until}. Disse tidsrum bevares, medmindre det ville bringe huset eller beholderen under deres grænser.",
    "slots.clearing": "Rydder…",
    "slots.back_to_auto_result": "Tilbage til automatisk planlægning.",
    "slots.released_one": "{n} plantrin blev frigivet for at beskytte huset eller beholderen.",
    "slots.released_other": "{n} plantrin blev frigivet for at beskytte huset eller beholderen.",
    "slots.pinned_status": "Dine tidsrum er fastlåst{until}.",
    "whatif.todays_slots": "Dagens tidsrum",
    "whatif.slots_hint": "Træk et tidsrum langs dets bane nederst i diagrammet for at flytte det, træk i en af kanterne for at ændre størrelsen, eller højreklik på en bane for at tilføje og fjerne tidsrum. Anvend låser dem de næste {hours} timer.",
    "whatif.zoom_limit_hint": "Zoomet ind — redigering stopper ved den synlige kant. Træk et tidsrum mod kanten for at panorere, eller {button}.",
    "whatif.show_whole_plan_button": "vis hele planen",
    "whatif.apply_plan": "Anvend denne plan",
    "whatif.undo_changes": "Fortryd mine ændringer",
    "whatif.back_to_auto": "Tilbage til automatisk",
    "whatif.usual_schedule": "Min sædvanlige tidsplan",
    "whatif.schedule_hint": "Det er de tilbagevendende timer, optimeringen planlægger efter hver dag, ikke kun i dag.",
    "whatif.heating_hours": "Opvarmningstimer",
    "whatif.day_from": "Dag fra",
    "whatif.day_start_aria": "Opvarmningsdagen starter",
    "whatif.day_to": "til",
    "whatif.day_end_aria": "Opvarmningsdagen slutter",
    "whatif.setback_hint": "Uden for disse timer gælder natsænkning.",
    "whatif.dhw_windows": "Vinduer for varmt brugsvand",
    "whatif.window_start_aria": "Vindue {n} start",
    "whatif.window_end_aria": "Vindue {n} slut",
    "whatif.remove": "Fjern",
    "whatif.remove_window_aria": "Fjern vindue {n}",
    "whatif.window_days_aria": "Vindue {n} dage",
    "whatif.days_daily": "Hver dag",
    "whatif.days_weekdays": "Hverdage",
    "whatif.days_weekend": "Weekend",
    "whatif.days_monday": "Mandag",
    "whatif.days_tuesday": "Tirsdag",
    "whatif.days_wednesday": "Onsdag",
    "whatif.days_thursday": "Torsdag",
    "whatif.days_friday": "Fredag",
    "whatif.days_saturday": "Lørdag",
    "whatif.days_sunday": "Søndag",
    "whatif.no_windows_hint": "Ingen vinduer: optimeringen planlægger varmt brugsvand ud fra dit indlærte forbrugsmønster eller holder det klar døgnet rundt, når tidsplanen for varmt brugsvand er slået fra.",
    "whatif.add_window": "+ Tilføj vindue",
    "whatif.quiet_windows": "Lydløse vinduer",
    "whatif.quiet_hint": "Lydløs begrænser kompressoren i de timer. Slukket betyder, at planen ikke planlægger rumopvarmning eller varmt brugsvand i vinduet — der skrives intet ekstra.",
    "whatif.quiet_action_silent": "Lydløs",
    "whatif.quiet_action_off": "Slukket",
    "whatif.quiet_action_aria": "Vindue {n} handling",
    "whatif.quiet_not_enforced": "ikke håndhævet",
    "whatif.quiet_frac": "Effekt bevaret i lydløs tilstand",
    "whatif.quiet_frac_note": "Effektandelen er stadig 1,0, så lydløse rækker begrænser intet, før du sænker den, medmindre en effekt- eller kompressorfrekvensaflæsning sætter grænsen.",
    "whatif.add_quiet": "+ Tilføj vindue",
    "whatif.no_quiet_hint": "Ingen lydløse eller slukkede vinduer.",
    "whatif.wood": "Brændefyring",
    "whatif.wood_liters": "Liter",
    "whatif.add_wood_slot": "Tilføj et tidsrum for brænde",
    "whatif.simulate": "Simuler disse tidsrum",
    "whatif.save_schedule": "Gem som min tidsplan",
    "whatif.reset": "Nulstil",
    "whatif.idle_status": "Ændr en indstilling for at se, hvad det ville koste. Simulering ændrer intet; gemning erstatter din konfigurerede tidsplan.",
    "whatif.temperatures": "Temperaturer",
    "whatif.temperatures_hint": "Hvor varmt huset holdes i løbet af opvarmningsdagen, og hvor langt varmtvandsbeholderen må køle ned inden for et behovsvindue. Begge prissættes på samme måde som tidsplanen ovenfor.",
    "whatif.comfort_temp": "Komforttemperatur",
    "whatif.dhw_min": "Minimum for varmt brugsvand",
    "whatif.dhw_min_aria": "Minimumstemperatur for varmt brugsvand",
    "whatif.cap_no_setpoint": "Begrænset til {t}&nbsp;°C, langt nok under setpunktet for varmt brugsvand til, at beholderen har et bånd at arbejde i.",
    "whatif.cap_with_setpoint": "Begrænset til {t}&nbsp;°C: et bånd på {band}&nbsp;°C under setpunktet på {setpoint}&nbsp;°C, så beholderen har plads at arbejde i i stedet for at jage sit mål.",
    "whatif.clamped_warning": "Dit gemte minimum på {a}&nbsp;°C ligger over denne grænse, så skyderen viser {b}&nbsp;°C. Gemning lagrer den lavere værdi.",
    "whatif.confirm_overwrite": "Bekræft: overskriv min tidsplan",
    "whatif.confirm_hint": "Dette erstatter dine konfigurerede opvarmningstimer, vinduer for varmt brugsvand og temperaturer og genindlæser integrationen. Tryk igen for at bekræfte.",
    "whatif.saving": "Gemmer…",
    "whatif.saved_result": "Gemt. Optimeringen genindlæses og planlægger efter den nye tidsplan.",
    "whatif.simulating": "Regner ud, hvad det ville koste…",
    "whatif.same_cost": "<b>Omtrent samme omkostning</b> som den nuværende plan, {basis}.",
    "whatif.cheaper_per_month": "<b class=\"cheaper\">{amount} mindre pr. måned</b> end den nuværende plan, {basis}.",
    "whatif.dearer_per_month": "<b class=\"dearer\">{amount} mere pr. måned</b> end den nuværende plan, {basis}.",
    "whatif.basis_plans": "i stabil tilstand",
    "whatif.basis_schedule": "et estimat ved dagens gennemsnitlige vejr og pris, som udelader optimeringens forskydning af forbrug",
    "whatif.min_room_temp": "Koldeste i huset: {t} °C",
    "whatif.min_dhw_temp": "Laveste beholdertemperatur: {t} °C",
    "whatif.compressor_starts_one": "{n} kompressorstart",
    "whatif.compressor_starts_other": "{n} kompressorstarter",
    "whatif.rate_limited": "<i>(tidligere estimat; simuleringer er hastighedsbegrænsede)</i>",
    "stats.no_plan_to_compare": "Ingen plandata at sammenligne med endnu.",
    "stats.cheaper": "billigere",
    "stats.dearer": "dyrere",
    "stats.the_same": "det samme",
    "stats.delta_detail": "{verdict} end den gemte plan ({planned} → {edited}&nbsp;{currency}, estimeret)",
    "stats.delta_detail_same": "det samme som den gemte plan ({planned} → {edited}&nbsp;{currency}, estimeret)",
    "time.tomorrow": "{time} i morgen",
    "time.on_weekday": "{time} på {weekday}",
    "setup.not_published": "Beskrivelsen af opsætningen er endnu ikke udgivet. Den vises sammen med plansensorerne, når integrationen er indlæst.",
    "setup.editing_hint": "Træk en boks for at flytte den, træk en port for at forbinde to bokse, eller klik på et rør for at fjerne det. Kun en tegning, der svarer til et understøttet layout, kan gemmes.",
    "setup.assign_hint": "Klik på en sensor for at tildele den eller rydde den. En tom plads er en sensor, som denne opsætning kunne bruge og ikke har; den vises med vilje.",
    "setup.done_editing": "Færdig med redigering",
    "setup.edit_layout": "Rediger layout",
    "setup.save_layout": "Gem layout",
    "setup.undo_layout": "Fortryd",
    "setup.undo_layout_aria": "Fortryd ændringerne, og gå tilbage til det layout, der er i brug, mens du bliver i editoren",
    "setup.tidy_layout": "Ryd op",
    "setup.tidy_layout_aria": "Arranger boksene pænt i deres kolonner igen",
    "setup.verdict_match": "Svarer til {label}.",
    "setup.verdict_req": "{label} — {requirement}.",
    "setup.verdict_not_modelled": "{label} — kendt, men endnu ikke modelleret, så det kan ikke vælges.",
    "setup.verdict_needs": "{label} — kræver {requirement}.",
    "setup.verdict_cannot_store": "{label} — den nuværende konfiguration kan ikke gemme dette layout.",
    "setup.no_catalog": "Der blev ikke udgivet noget layoutkatalog for dette system.",
    "setup.verdict_no_match": "Intet understøttet layout passer. Tættest på: {label}.",
    "setup.verdict_extra_edges": "Ikke med: {edges}.",
    "setup.verdict_missing_edges": "Mangler: {edges}.",
    "setup.saved_reloading": "Gemte {label}. Genindlæser…",
    "setup.svg_aria": "Konfigureret system",
    "setup.pipe_remove_aria": "{label} — tryk på Enter eller Delete for at fjerne denne forbindelse",
    "setup.box_move_aria": "{label} — piletasterne flytter denne boks, Enter starter en forbindelse til en anden boks",
    "setup.box_connect_from_aria": "{label} — forbinder; tryk på Enter på en anden boks for at forbinde den, Escape for at annullere",
    "places.heat_pump": "Varmepumpe",
    "places.buffer_tank": "Buffertank",
    "places.mixing_valve": "Blandeventil",
    "places.upper_zone": "Øverste etage",
    "places.lower_zone": "Underetage",
    "places.wood_tank": "Brændetank",
    "places.wood_valve": "Blandeventil til brænde",
    "places.dhw_tank": "Varmtvandsbeholder",
    "places.slab_shunt": "Gulvshunt",
    "setup.box_hp_tank": "Varmepumpetank",
    "setup.box_buffer_tank": "Buffertank",
    "setup.box_system_water": "Systemvand",
    "setup.box_4way_valve": "4-vejs blandeventil",
    "setup.box_mixing_valve": "Blandeventil",
    "setup.box_outside": "Ude",
    "setup.box_heat_pump": "Varmepumpe",
    "setup.box_wood_tank": "Brændekedeltank ({v} L)",
    "setup.wood_caption": "modelleret som varme ind i varmepumpetanken",
    "setup.buffer_stores": "lagrer op til {t} °C",
    "setup.buffer_too_small": "for lille til at lagre",
    "setup.no_valve_caption": "ingen blandeventil: afgivelsen drosles ikke",
    "setup.box_dhw_tank": "Varmtvandsbeholder",
    "setup.dhw_combi_caption": "produceres i buffertanken (kombi)",
    "setup.dhw_coil_caption": "genopfyldes gennem en spiral i brændetanken",
    "setup.dhw_coil_preheats": "forvarmer brugsvandet fra hanen",
    "setup.dhw_coil_off": "spiral konfigureret, ikke modelleret",
    "setup.dhw_coil_off_why": "kræver layoutet med to tanke",
    "setup.dhw_coil_none": "ingen spiral til varmt brugsvand",
    "setup.dhw_coil_none_why": "kun varme fra brænde",
    "setup.box_upper_floor": "Øverste etage",
    "setup.box_house": "Hus",
    "setup.box_lower_floor": "Underetage (gulv)",
    "setup.box_lower_floor_radiators": "Underetage (radiatorer)",
    "setup.unavailable": "utilgængelig",
    "setup.source_weather": "vejrprognose",
    "setup.not_configured": "ikke konfigureret",
    "setup.click_to_assign_title": "{label} — klik for at tildele",
    "setup.unset_count": "{n} valgfrie input er ikke sat",
    "setup.unset_count_one": "1 valgfrit input er ikke sat",
    "setup.fold_show": "Vis de {n} usatte input",
    "setup.fold_hide": "Skjul de {n} usatte input",
    "setup.configure": "Konfigurer",
    "setup.configure_page": "Konfigurer: {page}",
    "setup.configure_dest": "Konfigurer åbner denne integration i Indstillinger → Enheder og tjenester. Home Assistant har intet link ind til en indstillingsside, så vælg derfra Konfigurer → {find} (eller den tilsvarende gruppe) → den side, der er nævnt på knappen.",
    "setup.page_find_setting": "Find en indstilling",
    "setup.type_outside": "udeluft",
    "setup.type_heat_source": "varmekilde",
    "setup.type_valve": "blandeventil",
    "setup.type_store": "varmelager",
    "setup.type_hot_water": "varmtvandsbeholder",
    "setup.type_coil": "varmelager med spiral til varmt brugsvand",
    "setup.type_coil_off": "varmelager med en spiral til varmt brugsvand, som ikke er modelleret",
    "setup.type_radiator": "radiatorkreds",
    "setup.type_slab": "gulvvarmekreds i gulvet",
    "setup.page_entities": "Sensorer og entiteter",
    "setup.page_entities_pump": "Varmepumpetelemetri",
    "setup.page_building": "Varmesystem og varmelager",
    "setup.page_hot_water_tank": "Varmtvandsbeholder og indløb",
    "setup.picker_aria": "Entitet til {slot}",
    "setup.picker_none": "(ikke konfigureret)",
    "setup.assign": "Tildel",
    "setup.cancel": "Annuller",
    "setup.picker_count": "{n} matchende {domains}-entiteter.",
    "setup.picker_filter_placeholder": "Skriv for at indsnævre listen…",
    "setup.picker_filter_aria": "Filtrer entiteter til {slot}",
    "setup.picker_showing": "Viser {n} af {total} — skriv for at indsnævre.",
    "setup.picker_no_match": "Intet matcher \"{q}\".",
    "setup.picker_missing": "ikke tilgængelig lige nu",
    "setup.confirm_clear": "Bekræft: ryd denne sensor",
    "setup.confirm_clear_hint": "Dette fjerner {entity} fra \"{label}\" og genindlæser integrationen. Tryk på Tildel igen for at bekræfte.",
    "setup.assigned_reloading": "Tildelte {entity}. Genindlæser…",
    "setup.cleared_reloading": "Ryddet. Genindlæser…",
    "setup.manual_setpoint": "Manuelt setpunkt (°C)",
    "setup.manual_setpoint_aria": "Manuelt ventilsetpunkt i grader celsius",
    "setup.manual_setpoint_hint": "Bruges, når der ikke er tildelt nogen målsensor. 0 bruger toppen af komfortbåndet.",
    "setup.setpoint_reloading": "Setpunkt {n} °C. Genindlæser…",
    "errors.not_connected": "Ikke forbundet til Home Assistant.",
    "errors.invalid_window_time": "Vinduet \"{window}\" er ikke et gyldigt tidspunkt.",
    "errors.day_start_equals_end": "Opvarmningsdagen starter og slutter på samme time, hvilket ville efterlade slet ingen komfortperiode.",
    "errors.could_not_apply": "Kunne ikke anvende: {err}",
    "errors.could_not_clear": "Kunne ikke rydde: {err}",
    "errors.could_not_save": "Kunne ikke gemme: {err}",
    "errors.could_not_simulate": "Kunne ikke simulere: {err}",
    "errors.no_answer": "Intet svar fra optimeringen.",
    "errors.could_not_save_layout": "Kunne ikke gemme layoutet: {err}",
    "errors.could_not_assign": "Kunne ikke tildele: {err}",
    "errors.diag_space": "Rumopvarmning",
    "errors.diag_dhw": "Varmt brugsvand",
    "errors.no_plan_data": "Der er endnu ingen plandata.",
    "errors.diag_not_found": "{label}: ingen entitet fundet. Ledte efter <code>{id}</code>. Tjek entitets-id'et under Udviklerværktøjer &gt; Tilstande, og angiv <code>{kind}_entity</code> i kortets konfiguration.",
    "errors.diag_unavailable": "{label}: <code>{id}</code> er {state}.",
    "errors.diag_no_forecast": "{label}: <code>{id}</code> har endnu ingen prognoseattribut. Den vises efter den første optimeringskørsel.",
    "errors.diag_empty_forecast": "{label}: <code>{id}</code> offentliggjorde en tom prognose.",
    "errors.diag_out_of_window": "{label}: <code>{id}</code> har {n} punkter, men ingen af dem ligger i det valgte vindue.",
    "errors.cfg_not_object": "heatpump-optimizer-card: konfigurationen skal være et objekt",
    "errors.cfg_space_entity": "heatpump-optimizer-card: 'space_entity' skal være en streng med et entitets-id",
    "errors.cfg_dhw_entity": "heatpump-optimizer-card: 'dhw_entity' skal være en streng med et entitets-id",
    "errors.cfg_solar_entity": "heatpump-optimizer-card: 'solar_entity' skal være en streng med et entitets-id",
    "errors.cfg_what_if": "heatpump-optimizer-card: 'what_if' skal være true eller false",
    "errors.cfg_hours": "heatpump-optimizer-card: 'hours' skal være et tal mellem 1 og 168",
    "errors.cfg_title": "heatpump-optimizer-card: 'title' skal være en streng",
    "errors.cfg_series": "heatpump-optimizer-card: 'series' skal være et map",
    "errors.cfg_series_unknown": "heatpump-optimizer-card: ukendt serie '{k}' i 'series'",
    "errors.cfg_series_visibility": "heatpump-optimizer-card: synligheden for serien '{k}' skal være true eller false",
    "errors.cfg_show_stats": "heatpump-optimizer-card: 'show_stats' skal være true eller false",
    "errors.cfg_show_boost": "heatpump-optimizer-card: 'show_boost' skal være true eller false",
    "headline.savings": "Forventet besparelse",
    "headline.savings_title": "Estimeret besparelse ved den nuværende plan i forhold til uoptimeret opvarmning.",
    "headline.savings_caveat": "i forhold til uoptimeret opvarmning",
    "headline.score": "Optimeringsscore",
    "headline.score_title": "Hvor godt hele anlægget er sat op og kører, 0–100.",
    "headline.score_click_hint": "Klik for at se, hvad scoren består af.",
    "score.part_overall": "Gennemsnittet af varmepumpens og kørslens scorer, de af dem der har grundlag. Husets score vises, men indgår ikke i gennemsnittet. Ikke en score i sig selv.",
    "score.part_envelope": "Hus: klimaskærmens varmetab i W/K, korrigeret for termisk masse, i forhold til det typiske for den konfigurerede hustype og byggeperiode. 50 er typisk for den type og periode; over er tættere, under er mere utæt. Aldrig 0 — det er kun, når der ingen data er.",
    "score.part_machine": "Varmepumpe: den målte COP — afgivet varme pr. kWh elektricitet, fra en varmemåler over en effektmåler, ingen af dem et estimat — i hvert 3 °C-udebånd, i forhold til pumpens egen historik i det bånd. 100 er at matche sin historik; hvert point under er en varig COP-mangel (se COP-sundhedsdiagnostikken). Et bånd overvåges, når det har 20 målinger; ingen karakter endnu betyder, at intet bånd har det — ikke et nul. Uden en målt varmeaflæsning er der slet ingen karakter.",
    "score.part_operation": "Kørsel: om planen køber på de billige timer. Hver dags energi prissættes mod den dags flade gennemsnitlige spotpris — at købe 20 % under det flade giver 100, ved eller over det flade giver 0 — og karakteren er gennemsnittet af de seneste dage. Ingen karakter betyder, at ingen prissat dag er bedømt endnu — ikke et nul.",
    "score.no_evidence": "Intet grundlag endnu — ikke et nul.",
    "score.reason_no_house_model": "Ingen husmodel: termisk masse eller varmetab er ikke konfigureret.",
    "score.reason_heat_loss_learning": "Lærer stadig husets varmetab.",
    "score.reason_heat_loss_refit_disagrees": "Det indlærte varmetab er uenigt med de seneste dage; en gentilpasning er tilgængelig.",
    "score.reason_cop_watch_learning": "Endnu ikke nok COP-data til at overvåge varmepumpen.",
    "score.reason_cop_unmeasurable": "COP kan ikke måles på denne installation, så varmepumpen bedømmes ikke: den kræver en varmeenergimåler eller en varmeeffektmåler, der dækker varmekredsen, og en effektmåler, ingen af dem et estimat.",
    "score.reason_no_scored_day": "Venter på den første bedømte dag.",
    "score.reason_free_price_reset": "Nulstillet efter en række dage med gratis pris; venter på en prissat dag.",
    "score.reason_first_scored_day": "Venter på den første bedømte dag.",
    "score.label_envelope": "Hus",
    "score.driver_loss_vs_typical": "konfigureret varmetab i forhold til typisk for typen og perioden",
    "score.driver_learned_heat_loss": "indlært varmetab i forhold til konfigureret",
    "score.driver_thermal_mass": "korrektion for termisk masse",
    "score.driver_typical": "typisk for dens type og periode",
    "score.driver_cop_shortfall": "COP under sin egen historik",
    "score.driver_cheap_hours": "energi købt under dagens gennemsnitspris",
    "score.driver_dear_hours": "energi købt over dagens gennemsnitspris",
    "score.driver_earlier_days": "dage bedømt, før disse drivere blev gemt",
    "score.driver_typical_machine": "matcher sin egen COP-historik",
    "score.driver_typical_operation": "købt til dagens flade gennemsnitspris",
    "score.evidence_bands": "målinger pr. udebånd, {required} kræves: {bands}",
    "score.evidence_band": "{lo} til {hi} °C: {n} målinger",
    "score.evidence_band_dhw": "{lo} til {hi} °C varmt brugsvand: {n} målinger",
    "score.evidence_empty": "endnu ingen COP-målinger",
    "score.evidence_frozen": "{n} afvist, mens indlæringen var frosset",
    "score.label_machine": "Varmepumpe",
    "score.label_operation": "Kørsel",
    "headline.savings_pct": "({pct} %)",
    "fold.narrative_title": "Plan efter årsag",
    "fold.narrative_total": "{kwh} kWh · {cost} i alt",
    "fold.hint": "Klik for at vise eller skjule detaljerne.",
    "whynow.title": "Hvorfor nu",
    "whynow.metric": "De årsager, der vejer på denne times plan. Hver række er én årsag: pilen viser, om den skubber varmepumpen til at køre eller til at hvile, og procenten er dens andel af det samlede skub i denne time. En høj andel betyder, at årsagen skubber hårdest; planen afvejer hele dagens timer samlet, så varmepumpen stadig kan gøre det modsatte i denne time. Ingen data betyder, at optimeringen endnu ikke har nogen plan for denne time, for eksempel før den første beregning, eller mens prisprognosen mangler.",
    "whynow.no_data": "Ingen data",
    "whynow.all_neutral": "Ingen af årsagerne har effekt nu.",
    "whynow.dir_run": "skubber mod at køre",
    "whynow.dir_idle": "skubber mod at hvile",
    "whynow.dir_neutral": "ingen effekt nu",
    "whynow.weight": "{sign}{w} %",
    "whynow.driver_price_rank": "Prisrang",
    "whynow.explain_price_rank": "Hvor billigt dette tidsrum er i forhold til resten af planen: det billigste tidsrum skubber helt mod at køre, det dyreste mod at hvile.",
    "whynow.driver_comfort_floor": "Komfortbund",
    "whynow.explain_comfort_floor": "Hvor langt rummet er fra midten af sit komfortbånd, over komfortbunden: under midten skubber mod at køre, over den mod at hvile.",
    "whynow.driver_room_lift": "Rumløft",
    "whynow.explain_room_lift": "Hvor meget et rum under sit mål løfter komfortbunden i dette tidsrum; det skubber kun mod at køre.",
    "whynow.driver_mold_guard": "Skimmelbeskyttelse",
    "whynow.explain_mold_guard": "Hvor meget skimmelbeskyttelsen løfter den laveste tilladte temperatur over komfortminimummet i dette tidsrum; det skubber kun mod at køre.",
    "whynow.driver_away": "Ude",
    "whynow.explain_away": "Hvor meget fraværstilstanden eller ferieskemaet sænker den laveste tilladte temperatur; det skubber kun mod at hvile.",
    "whynow.driver_forecast": "Prognose",
    "whynow.explain_forecast": "Dette tidsrums vejr i forhold til de næste 8 timer: koldere, blæsende eller vådere vejr forude skubber mod at køre nu, mere sol forude mod at hvile.",
    "tiles.price_now": "Pris nu",
    "tiles.planned": "Planlagt opvarmning",
    "tiles.planned_title": "Elektricitet, som den nuværende plan bruger til opvarmning over sin horisont.",
    "tiles.cost": "Plan-omkostning",
    "tiles.cost_title": "Hvad den nuværende plans elektricitet koster over sin horisont.",
    "tiles.indoor": "Inde",
    "status.heating_space": "Opvarmer rum",
    "status.heating_dhw": "Opvarmer varmt brugsvand",
    "status.heating_both": "Opvarmer rum + varmt brugsvand",
    "status.external_heat": "Ekstern varme registreret",
    "status.external_heat_title": "Noget andet end varmepumpen opvarmer tankene. Planlagt opvarmning holdes tilbage, så længe de forbliver varme nok.",
    "status.idle": "Hviler",
    "status.stale": "Planen er forældet",
    "status.stale_title": "Ingen ny plan i mere end {minutes} min. I auto- og økonomitilstand kører pumpen efter sin egen kurve, indtil en beregning lykkes.",
    "status.fallback": "Reserve: pumpens egen kurve",
    "status.fallback_title": "Integrationen har endnu ingen plan, så pumpen kører efter sin egen kurve.",
    "status.manual": "Manuel plan indtil {time}",
    "status.manual_open": "Manuel plan",
    "slots.slot_aria": "{lane} {start}–{end}. Tryk på Enter for handlinger, Delete for at fjerne.",
    "slots.lane_aria": "Banen {lane}. Tryk på Enter for at tilføje et tidsrum.",
    "slots.group_aria": "{lane} {times}. Tryk på Enter eller Delete for at vælge et tidsrum.",
    "editor.title": "Titel",
    "editor.space_entity": "Plansensor til rumopvarmning",
    "editor.dhw_entity": "Plansensor til varmt brugsvand",
    "editor.solar_entity": "Sensor til solindstråling",
    "editor.hours": "Timer, der vises",
    "editor.what_if": "Vis tidsplaneditoren",
    "editor.show_stats": "Vis nøgletallene",
    "editor.show_boost": "Vis boost-knapperne",
    "editor.currency": "Valuta",
    "editor.series": "Serier, der vises som standard",
  },
};

// The active language. Module-level rather than per-instance because Home
// Assistant has exactly one frontend language per session, and helpers
// outside the class (fmtExpiry, edgeLabel) need it too.
let ACTIVE_LANG = "en";

/** "sv-SE" -> "sv", "de-AT" -> "de"; anything without a dictionary falls back to English. */
function setLanguage(raw) {
  const code = String(raw || "en").toLowerCase().split(/[-_]/)[0];
  ACTIVE_LANG = STRINGS[code] ? code : "en";
}

/** The translation for `key`, with `{name}` placeholders interpolated.
 *
 * Missing keys fall back to English, then to the key itself -- a visible
 * key on screen beats a silently blank label.
 */
function L(key, vars) {
  const dict = STRINGS[ACTIVE_LANG] || STRINGS.en;
  let text = dict[key];
  if (text === undefined) text = STRINGS.en[key];
  if (text === undefined) return key;
  if (vars) {
    text = text.replace(/\{(\w+)\}/g, (match, name) =>
      vars[name] === undefined ? match : String(vars[name])
    );
  }
  return text;
}

/** The line a failed service call shows, in the viewer's language
 * (D4-s3-01). Home Assistant formats a raised integration exception's
 * `message` from the English translations before it knows who is looking.
 * It sends the exception's `translation_domain`, `translation_key` and
 * `translation_placeholders` beside it. `hass.localize` turns those into the
 * viewer's own text once the card has loaded the backend's `exceptions`
 * category (`HeatpumpOptimizerCard`'s `set hass`). A rejection with no
 * key, or a key the loaded translations do not hold, keeps the message. */
function serviceFailureText(hass, err) {
  if (err && err.translation_domain && err.translation_key &&
      hass && typeof hass.localize === "function") {
    const text = hass.localize(
      `component.${err.translation_domain}.exceptions.${err.translation_key}.message`,
      err.translation_placeholders || {}
    );
    if (text) return text;
  }
  return (err && err.message) || String(err);
}

function isoToDatetimeLocal(iso) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(
    d.getHours()
  )}:${p(d.getMinutes())}`;
}

const DEFAULTS = {
  // No default title here: the default is localized, so it is resolved at
  // render time (`_title`) rather than baked into the config at setConfig
  // time, where the language is not yet known.
  // Entity ids are derived from the device name ("Heat Pump Optimizer"), since
  // the plan sensors use has_entity_name. These are the ids a default install
  // produces; if they are absent the card auto-discovers by the `plan_kind`
  // attribute, so a renamed entity still works with no config change. #1333
  // moved the two ids below into the plan_ family (new installs only); an
  // existing install keeps its pre-#1333 id and resolves through `plan_kind`
  // or the legacy suffix (`PLAN_ID_SUFFIXES` below).
  space_entity: "sensor.heat_pump_optimizer_plan_space_heating",
  dhw_entity: "sensor.heat_pump_optimizer_plan_dhw_heating",
  solar_entity: "sensor.heat_pump_optimizer_solar_irradiance",
  hours: 24,
  // The schedule editor lives in the expanded view. On by default: opening it
  // and editing costs nothing, because the draft is held in the card. Only the
  // "Simulate" button runs a solve on the Home Assistant host, and only "Save"
  // changes any configuration. Set `what_if: false` to hide the panel entirely.
  what_if: true,
  // The stat tiles under the title (price now, planned heating, plan cost,
  // indoor temperature) and the headline row (projected savings, optimization
  // score, plan narrative), each drawn from what the integration publishes. A
  // tile or row with no sensor behind it is simply not rendered, so it costs
  // nothing and is on by default.
  show_stats: true,
  // The boost row (pills, then a countdown) under the tiles, when this
  // card's entry has a boost switch. Set `show_boost: false` to hide it.
  show_boost: true,
};

// Series metadata. `axis` selects one of four value scales: temp / power /
// price / solar; `panel` the one of the chart's three stacked panels
// (R9-UI-4, concept A: CHART_PANELS) the series is drawn in. `sensor` selects
// which forecast the values come from ("space", "dhw", "solar", or "either"
// meaning prefer space then fall back to dhw). `field` is the forecast
// attribute key. `color` is the light-card colour and `colorDark` the dark
// one: the palette of record (DESIGN.md section 4, archived on the round-9
// alt tag, tvofi's D3), measured per panel by tests/card.mjs against 3:1 on
// its own card and against deuteranope, protanope and tritanope confusion
// (D4). Both reach the markup through the `--hpo-series-<key>` tokens
// (`seriesPaint`), so a theme switch repaints without a redraw.
const SERIES_DEFS = [
  {
    key: "price",
    labelKey: "series.price",
    axis: "price",
    // The rendered unit is dynamic (`seriesUnit()`): the currency comes from
    // the card config, the plan sensor or Home Assistant. This is only the
    // fallback shape.
    unit: "SEK/kWh",
    panel: "price",
    color: "#4a3aa7",
    colorDark: "#9085e9",
    sensor: "either",
    field: "price",
    style: "stepArea",
    // R9-UI-3 (DESIGN.md section 3): the two area fills sit under the
    // heating bars, so they drop to a wash and the bars are the loudest mark.
    areaOpacity: 0.16,
  },
  {
    key: "dhw_slots",
    labelKey: "series.dhw_slots",
    axis: "power",
    unit: "kW",
    panel: "power",
    color: "#d2403f",
    colorDark: "#e66767",
    sensor: "dhw",
    field: "dhw_power",
    style: "stepBars",
  },
  {
    key: "space_slots",
    labelKey: "series.space_slots",
    axis: "power",
    unit: "kW",
    panel: "power",
    color: "#2a78d6",
    colorDark: "#3987e5",
    sensor: "space",
    field: "space_power",
    style: "stepBars",
  },
  {
    // The pump's own record of what it actually ran, left of "now" (the
    // history pan): heat_pump_action's MODE, drawn as the band along the
    // power panel's base (renderChart, `actionRuns`). Its recorded power_kw
    // draws on the space/DHW slot series themselves since bug 7, so this
    // series carries no points of its own and its chip toggles the band.
    // Green-teal rather than another blue or red, so it clears the power
    // panel's colour-vision pairs (tests/card.mjs, D4).
    key: "actioned",
    labelKey: "series.actioned",
    axis: "power",
    unit: "kW",
    panel: "power",
    color: "#008a70",
    colorDark: "#22a383",
    sensor: "action",
    field: "action_power",
    style: "stepBars",
  },
  {
    // R9-SW-3 (#1912): the user's quiet windows, drawn as a band in the
    // power panel from the plan sensor's resolved actions. Style `band`
    // is not a seriesPath branch, so an empty chip is skipped and the
    // eight-series legend stays eight when no rows exist.
    key: "quiet_silent",
    labelKey: "series.quiet_silent",
    axis: "power",
    unit: "kW",
    panel: "power",
    color: "#6b2fa0",
    colorDark: "#9333ea",
    sensor: "action",
    field: "quiet_silent",
    style: "band",
  },
  {
    key: "quiet_off",
    labelKey: "series.quiet_off",
    axis: "power",
    unit: "kW",
    panel: "power",
    color: "#5c5346",
    colorDark: "#c4b8a0",
    sensor: "action",
    field: "quiet_off",
    style: "band",
    dash: "4 3",
  },
  {
    key: "outdoor",
    labelKey: "series.outdoor",
    axis: "temp",
    unit: "\u00b0C",
    panel: "temps",
    color: "#3b7dd8",
    colorDark: "#4b95e8",
    sensor: "either",
    field: "outdoor",
    style: "smooth",
  },
  {
    key: "dhw_temp",
    labelKey: "series.dhw_temp",
    axis: "temp",
    unit: "\u00b0C",
    panel: "temps",
    color: "#c2477a",
    colorDark: "#d55181",
    sensor: "dhw",
    field: "dhw_temp",
    // v5.2.0: the model's own expected error for the tank, published per
    // step by the coordinator. Carried as `extra`, so it is drawn, hidden
    // and coloured by exactly the machinery the room's zone traces use --
    // dashed through the same `line.primary` branch, toggled by the same
    // one chip, dropped by the same duplicate rule when it has no width.
    extra: ["dhw_temp_lo", "dhw_temp_hi"],
    // Both edges answer to the BAND's name, never to the tank curve's.
    // Without this `lineLabel()` falls back to `def.labelKey` and any
    // consumer that names a trace calls a dashed error edge "DHW tank
    // temperature" — a second, wrong absolute temperature. It matters
    // beyond this file's own legend: a legend that draws one chip per
    // SERIES and lists the rest of its traces in the chip's title reaches
    // those names through exactly this key.
    extraLabels: {
      dhw_temp_lo: "series.dhw_band",
      dhw_temp_hi: "series.dhw_band",
    },
    // ... but named as ONE thing, because it is one thing. The room's two
    // extras are two real predicted temperatures and get a row and a chip
    // each; these two are the edges of a single symmetric envelope, and
    // reporting them as two absolute temperatures would say something
    // nobody asked and imply a second zone that does not exist. `band`
    // is what tells the legend and the tooltip to collapse the pair.
    band: {
      lo: "dhw_temp_lo",
      hi: "dhw_temp_hi",
      labelKey: "series.dhw_band",
      noteKey: "series.dhw_band_note",
    },
    style: "smooth",
  },
  {
    key: "house_temp",
    labelKey: "series.house_temp",
    axis: "temp",
    unit: "\u00b0C",
    panel: "temps",
    color: "#008300",
    colorDark: "#1f9d1f",
    sensor: "space",
    field: "room",
    extra: ["upper", "lower"],
    // What each extra trace is called. Without this the zones inherit the
    // series label and the chart claims three different temperatures are all
    // "House temperature".
    extraLabels: {
      upper: "series.upper_floor",
      lower: "series.lower_floor",
    },
    style: "smooth",
  },
  {
    // Drawn in the price panel as a RELATIVE curve with no axis of its own
    // (R9-UI-4, DESIGN.md section 4): its W/m² scale tops out at
    // SOLAR_PANEL_SHARE of the panel, so it shows when the sun is up without
    // competing with the price it sits behind. The tooltip still reads W/m².
    key: "solar",
    labelKey: "series.solar",
    axis: "solar",
    unit: "W/m\u00b2",
    panel: "price",
    color: "#d4561f",
    colorDark: "#d95926",
    sensor: "solar",
    field: "ghi",
    areaOpacity: 0.1,
    // The dash is the second channel that survives monochrome and every
    // form of colour blindness, and it says "relative, not a second price":
    // price and solar are the only pair drawn by the same `stepArea` branch
    // of seriesPath, so shape alone does not tell them apart (#558 C1).
    dash: "6 3",
    style: "stepArea",
  },
  // The heat price (#4167, requested by rasenschachmatt): the step's
  // electricity price over the COP the plan priced its heat at, published
  // per row by the integration, so the card divides nothing. One series per
  // channel, since space heat and hot water run at different COPs in one
  // step. `hiddenByDefault` keeps every existing card's chart as it was
  // until the user turns one on; `chipNeedsData` drops the chip where the
  // install has no such price (no hot-water channel, a combi store, cooling).
  {
    key: "heat_space",
    labelKey: "series.heat_space",
    axis: "price",
    unitKey: "series.heat_unit",
    noteKey: "series.heat_note",
    panel: "price",
    color: "#0b7d8c",
    colorDark: "#2bb3c4",
    sensor: "space",
    field: "heat_price",
    areaOpacity: 0,
    style: "stepArea",
    hiddenByDefault: true,
    chipNeedsData: true,
  },
  {
    key: "heat_dhw",
    labelKey: "series.heat_dhw",
    axis: "price",
    unitKey: "series.heat_unit",
    noteKey: "series.heat_note",
    panel: "price",
    color: "#a8326e",
    colorDark: "#e0609a",
    sensor: "dhw",
    field: "heat_price",
    areaOpacity: 0,
    dash: "2 2",
    style: "stepArea",
    hiddenByDefault: true,
    chipNeedsData: true,
  },
  {
    key: "heat_source",
    labelKey: "series.heat_source",
    axis: "price",
    unitKey: "series.heat_unit",
    noteKey: "series.heat_source_note",
    panel: "price",
    color: "#14532d",
    colorDark: "#86efac",
    sensor: "space",
    field: "heat_source_price",
    areaOpacity: 0,
    dash: "6 3",
    style: "stepArea",
    hiddenByDefault: true,
    chipNeedsData: true,
  },
];

const VIEW_W = 900;
const VIEW_H = 380;
// Aspect ratio of the plot, used to size the dialog so the chart fills it
// without the non-uniform scaling that would distort the axis labels.
const VIEW_RATIO = VIEW_W / VIEW_H;
const EXPAND_ICON =
  '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">' +
  '<path fill="currentColor" d="M10 21v-2H6.4l4.5-4.5-1.4-1.4L5 17.6V14H3v7h7zm4-18v2h3.6l-4.5 4.5 1.4 1.4L19 6.4V10h2V3h-7z"/></svg>';
// The "dusk" mark (R9-UI-1's identity, decided by tvofi 2026-09-30, D1): a
// price line stepping down through the cheap hours with the heat pooled in
// the lowest step, on a 48-unit lattice. Painted by class from the token
// layer below, so the line follows the theme (fjord on light, glacier on
// dark) and the pool stays ember in both.
const DUSK_MARK =
  '<svg class="hpo-mark" viewBox="0 0 48 48" aria-hidden="true" focusable="false">' +
  '<path class="mark-pool" d="M20 22 V26 H27 V35 H36 V22 Z"/>' +
  '<path class="mark-line" d="M6 12 H13 V19 H20 V26 H27 V35 H36 V13 H42"/></svg>';
const CLOSE_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">' +
  '<path fill="currentColor" d="M19 6.41 17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>';
// One value axis per panel, on the left (R9-UI-4), so the plot no longer
// pays for a second left axis or the two right-hand ones.
const MARGIN = { top: 16, right: 20, bottom: 34, left: 52 };
// R9-UI-4 (tvofi's D2, concept A; DESIGN.md section 4, archived on the round-9
// alt tag): three panels stacked on the chart's one time axis, each with
// its own value scale, gridlines and unit. `axes` are the value scales a
// panel draws (SERIES_DEFS' `axis`); `share` divides the height between the
// panels that have a visible series. All three live inside the ONE chart svg
// each copy draws, with the one x-scale, so the lane editor's hit-test, pan,
// wheel and the inline and dialog copies -- which read only x -- are
// untouched by the split.
const CHART_PANELS = [
  { key: "price", axes: ["price", "solar"], share: 0.27 },
  { key: "power", axes: ["power"], share: 0.33 },
  { key: "temps", axes: ["temp"], share: 0.4 },
];
// The irradiance curve is relative in the price panel: its scale's top sits
// this far up the panel, so it never reaches the price line's headroom.
const SOLAR_PANEL_SHARE = 0.6;
// #1495: how far the house/upper/lower traces are dimmed while space heating
// is blocked, so a promise the pump cannot execute reads as a hint, not a plan.
const SPACE_BLOCKED_OPACITY = 0.35;

// The chart is drawn in a fixed 900x380 coordinate system and stretched to
// whatever width it is given, so text sized in these units already grows with
// the chart: the same label renders around 6px in a dashboard column and around
// 20px once the chart fills a dialog. That scaling is wanted and is not what
// these constants control.
//
// What they must respect is the layout. Every position in the chart -- the
// margins above, the axis tick spacing, the legend rows -- is authored in the
// same units against a font of roughly this size. Raising the font without
// moving everything else makes labels collide, so treat these as part of the
// geometry rather than as a free preference.
const FONT_BASE = 10;
const FONT_EXPANDED = 15;

// D4-01: viewBox-unit fonts shrink with the container, and a phone-width
// dashboard tile rendered the axis text at ~3.2 px -- glyph outlines gone,
// unreadable. The compact chart therefore floors its rendered size: the
// font in viewBox units grows as the measured width falls, so
//   rendered px  =  font units  x  measured width / VIEW_W
// never drops below this floor. The boosted font carries the layout with
// it (margins scale by font / FONT_EXPANDED, the largest font the authored
// margins already accommodate), so labels keep their relative space and
// the axis just reads bigger on small tiles instead of colliding. The
// expanded dialog renders near the full viewBox width already and keeps
// FONT_EXPANDED.
const MIN_AXIS_FONT_PX = 8;
// The cap exists so a pathological 60 px-wide host degrades to a legible
// axis rather than to a chart that is all margin. It must still clear the
// floor at the narrowest real tile (~257 px at 8 px), or phones would ride
// the cap below the floor the constant exists to guarantee.
const MAX_COMPACT_FONT = 28;
// What `ha-card` takes off the host before the chart gets it: a 1 px border
// and 12 px of padding on each side. Only ever a first guess, for the paint
// that happens before there is a chart to measure -- `_refitCharts` then
// corrects it against the rendered svg.
const CARD_CHROME_PX = 26;
// How far the drawn width may drift from the width a render assumed before
// that render is redone. Below half a pixel nothing visible moves, and a
// browser's sub-pixel layout jitter must not start a render.
const CHART_WIDTH_EPS_PX = 0.5;

/** Chart font in viewBox units for the width the chart is actually drawn at.
 *
 * `baseUnits` is the size the layout is authored for -- FONT_BASE inline,
 * FONT_EXPANDED in the dialog -- and the floor only ever raises it. The
 * dialog used to be exempt from the floor entirely, which put its axis text
 * at 5.60 px on a phone (#256).
 *
 * D4-01 (#256): the floor used to be computed from the HOST's width, which
 * is 26 px wider than the svg inside it (`ha-card`'s 1 px border and 12 px
 * padding each side), so it landed at 7.42 px on a 359 px phone tile and
 * never at 8. The caller now measures the chart's own box. Unmeasured hosts
 * (the DOM stub's constant rect, a paint before layout) still fall back to
 * `baseUnits`; `_refitCharts` re-renders once a real width is knowable.
 */
function chartFontUnits(measuredWidthPx, baseUnits) {
  const base = baseUnits || FONT_BASE;
  if (!measuredWidthPx || measuredWidthPx <= 0) return base;
  const floored = (MIN_AXIS_FONT_PX * VIEW_W) / measuredWidthPx;
  return Math.min(MAX_COMPACT_FONT, Math.max(base, floored));
}

// Estimating how wide a rendered label will be, so labels can be thinned out
// before they collide. Characters of the default sans-serif face average a
// little over half an em at the sizes this chart uses.
const CHAR_WIDTH_EM = 0.55;
// Label intervals that divide 24, so labels fall on the same clock times every
// day instead of drifting across midnight.
const TIME_LABEL_STEPS = [1, 2, 3, 4, 6, 8, 12, 24];
// Both grids, over `--secondary-text-color`. Composites to 1.47:1 on HA's
// light card and 1.70:1 on its dark one -- above the plot frame's own
// 1.315:1, so the grid is resolvable, and far below WCAG 1.4.11's 3:1, which
// a gridline deliberately does not get: the values are carried by the axis
// LABELS, and a grid at 3:1 would compete with the series it exists to help
// read (#558 C1).
const GRID_OPACITY = 0.3;

// The editable lanes along the bottom of the plot, in viewBox units. Slots are
// dragged here rather than on the power bars themselves: the bars vary in
// height with power, which makes them an awkward and inconsistent hit target,
// whereas a lane is a constant band that reads as a timeline.
const LANE_H = 15;
const LANE_GAP = 3;
const LANE_BOTTOM_INSET = 3;
const WOOD_LANE_COLOR = "#7a4510";
// R4-D4-01 (#935): the lane labels are authored at 0.8 em of the chart font
// -- secondary text beside the axis -- but a ratio of the axis font rides the
// axis floor down: wherever that floor bound, the labels rendered at 0.8 of
// it (6.4 px on a phone). `renderChart` therefore floors them through the
// same `chartFontUnits` pass with this em-fraction as their base, so the
// authored ratio survives where there is room and the 8 px floor takes over
// where there is not.
const LANE_LABEL_EM = 0.8;
// D4-02 (#257): a lane and a slot are targets a finger or a mouse has to
// land on, and a viewBox unit is not a pixel -- 15 units came out 5.5 px
// tall on a phone. The editor therefore sizes its targets in PIXELS, from
// the scale the chart is actually drawn at: WCAG 2.2 SC 2.5.8's 24 px
// minimum, and the 44 px a touch surface wants under a coarse pointer.
const TARGET_MIN_PX = 24;
const TARGET_MIN_PX_COARSE = 44;
// The minimum is a floor, and a target that lands at 23.97 px because the
// chart moved half a pixel between being measured and being drawn has missed
// it. Half a pixel of slack costs nothing and makes the floor hold through
// the sub-pixel layout the browser actually performs.
const TARGET_SLACK_PX = 0.5;
const _targetMinPx = () =>
  (_coarsePointer() ? TARGET_MIN_PX_COARSE : TARGET_MIN_PX) + TARGET_SLACK_PX;
// How close to an edge a grab counts as a resize rather than a move. Under
// a coarse pointer (touch) the hit zone widens to something a finger can
// actually land on; the drawn geometry is unchanged.
const LANE_EDGE_GRAB = 6;
const LANE_EDGE_GRAB_COARSE = 16;

/** Hit extents for one lane's slots: each target grown to `minTarget`
 * around its ink, never across another slot's TARGET (P9-rca4, P9-f61c).
 *
 * Growth used to stop at the neighbour's ink, so two close slots each
 * claimed the same gap and their targets overlapped: a pointer between
 * them hit whichever was drawn last, and a slot boxed in between two such
 * neighbours abutted neither of their targets, so it fell outside WCAG
 * 2.5.8's spacing exception (17.4 px at 375 px, shared_steps).
 *
 * So the targets are laid out together. Each starts at the floor, centred
 * on its ink and kept inside the plot; then two overlapping neighbours push
 * each other apart, each sliding no further than keeps its own ink covered,
 * until nothing moves. Whatever overlap is left belongs to slots with no
 * room to slide: their shared edge is put in the empty lane between their
 * inks, so each abuts the other -- the boxed-in case, where no layout gives
 * one more without taking a neighbour's. A run that does not grow (locked,
 * or a read-only chart) keeps its ink, and a neighbour stops at that ink.
 *
 * `drawn` is the lane's runs with their clamped ink `x1..x2` and `shown`;
 * `grows(d)` says whether a run gets a target. Returns `{left, right}` per
 * index. */
function slotHitExtents(drawn, plotL, plotR, minTarget, grows) {
  const out = drawn.map((d) => ({ left: d.x1, right: d.x2 }));
  const order = shownByX(drawn);
  const free = order.map((i) => grows(drawn[i]));
  const t = order.map((i, p) => {
    const d = drawn[i];
    const w = Math.max(1, d.x2 - d.x1);
    if (!free[p] || w >= minTarget) return { l: d.x1, r: d.x1 + w };
    // Half the deficit each side; what the plot edge refuses one side goes
    // to the other.
    const need = minTarget - w;
    let gl = Math.min(need / 2, Math.max(0, d.x1 - plotL));
    const gr = Math.min(need - gl, Math.max(0, plotR - d.x2));
    gl = Math.min(need - gr, Math.max(0, d.x1 - plotL));
    return { l: d.x1 - gl, r: d.x2 + gr };
  });
  const ink = (p) => drawn[order[p]];
  // How far target p may slide left / right and still cover its ink.
  const roomL = (p) => (free[p] ? Math.max(0, Math.min(t[p].r - ink(p).x2, t[p].l - plotL)) : 0);
  const roomR = (p) => (free[p] ? Math.max(0, Math.min(ink(p).x1 - t[p].l, plotR - t[p].r)) : 0);
  for (let pass = 0; pass < 4 * order.length + 4; pass++) {
    let moved = false;
    for (let p = 0; p + 1 < order.length; p++) {
      const o = t[p].r - t[p + 1].l;
      if (o <= 1e-6) continue;
      const cl = roomL(p), cr = roomR(p + 1);
      let dl = Math.min(cl, o / 2);
      const dr = Math.min(cr, o - dl);
      dl = Math.min(cl, o - dr);
      if (dl + dr <= 1e-6) continue;
      t[p].l -= dl; t[p].r -= dl;
      t[p + 1].l += dr; t[p + 1].r += dr;
      moved = true;
    }
    if (!moved) break;
  }
  for (let p = 0; p + 1 < order.length; p++) {
    if (t[p].r <= t[p + 1].l) continue;
    const lo = ink(p).x2, hi = Math.max(lo, ink(p + 1).x1);
    const edge = !free[p] ? lo : !free[p + 1] ? hi
      : Math.max(lo, Math.min(hi, (t[p].r + t[p + 1].l) / 2));
    t[p].r = Math.max(ink(p).x2, Math.min(t[p].r, edge));
    t[p + 1].l = Math.min(ink(p + 1).x1, Math.max(t[p + 1].l, edge));
  }
  order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });
  return out;
}

/** The indexes of a lane's shown runs, left to right. */
function shownByX(drawn) {
  return drawn.map((d, i) => i).filter((i) => drawn[i].shown)
    .sort((a, b) => drawn[a].x1 - drawn[b].x1);
}

/** The lane's targets, where a slot boxed in under the floor shares one.
 *
 * `slotHitExtents` keeps every target off every other slot's ink, so a run
 * whose space between its neighbours' inks is under `minTarget` cannot reach
 * it alone (41 px at 375 px, shared_steps). Rather than let a target cover a
 * foreign ink -- a press on that ink would then act on the wrong slot -- the
 * run shares one target with a free neighbour, and a press on it asks which.
 *
 * One merge per layout: the free target furthest under the floor that has a
 * free neighbour joins it across the smaller ink gap (ties left), then all
 * are laid out again, since the merge frees room the others may need. A
 * locked run never joins. Returns `{left, right, members}` per target, in x
 * order, `members` the runs' indexes in `drawn`. */
function slotHitGroups(drawn, plotL, plotR, minTarget, grows) {
  const items = shownByX(drawn).map((i) =>
    ({ x1: drawn[i].x1, x2: drawn[i].x2, shown: true, free: !!grows(drawn[i]), members: [i] }));
  for (;;) {
    const hits = slotHitExtents(items, plotL, plotR, minTarget, (it) => it.free);
    const width = (p) => hits[p].right - hits[p].left;
    const joins = (p) => p >= 0 && p < items.length && items[p].free;
    let worst = -1;
    items.forEach((it, p) => {
      if (!it.free || width(p) >= minTarget - 1e-6) return;
      if (!joins(p - 1) && !joins(p + 1)) return;
      if (worst < 0 || width(p) < width(worst)) worst = p;
    });
    if (worst < 0) {
      return items.map((it, p) => ({ left: hits[p].left, right: hits[p].right, members: it.members }));
    }
    const gapL = joins(worst - 1) ? items[worst].x1 - items[worst - 1].x2 : Infinity;
    const gapR = joins(worst + 1) ? items[worst + 1].x1 - items[worst].x2 : Infinity;
    const q = gapL <= gapR ? worst - 1 : worst;
    const a = items[q], b = items[q + 1];
    items.splice(q, 2, { x1: a.x1, x2: b.x2, shown: true, free: true, members: a.members.concat(b.members) });
  }
}

/** The runs a pressed lane element routes to: a shared target's members, a
 * slot's (or its handle's) own index, else `null` -- a press on the lane. */
function targetMembers(data) {
  if (data && data.members) return String(data.members).split(" ").map(Number);
  if (data && data.index !== undefined) return [Number(data.index)];
  return null;
}
const _coarsePointer = () => {
  try {
    return !!(
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(pointer: coarse)").matches
    );
  } catch (err) {
    return false;
  }
};
// The card's only animation is a decorative fade on the zoom controls; a user
// who asked the OS for reduced motion gets none of it. Read at render time
// (the style block is rebuilt on every render), with a CSS media query as the
// belt to this suspender for changes between renders.
const _reducedMotion = () => {
  try {
    return !!(
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    );
  } catch (err) {
    return false;
  }
};
const PLAN_STEP_MS = 15 * 60000;

// The headline row's sensors, found by entity-id suffix. Unlike the plan
// sensors these publish no `plan_kind`-style marker to discover them by, so
// the id suffix — stable under has_entity_name for any device name — is the
// contract. Order matters only to the re-render signature. #1227 prefixed
// four of these keys with their family (`predicted_savings` ->
// `plan_predicted_savings`) for NEW installs only; the unique ids are
// untouched, so an existing install keeps its pre-#1227 registry ids.
// `statEntity` therefore also knows each renamed sensor's old suffix
// (LEGACY_STAT_SUFFIXES below) and tries it after the current one, so both
// id generations resolve.
const HEADLINE_SUFFIXES = [
  "_plan_predicted_savings",
  "_plan_savings_percentage",
  "_plan_optimization_score",
  "_plan_narrative",
];
// The pre-#1227 suffix of every headline stat #1227 renamed, keyed by the
// suffix the card asks for. A lookup tries the current suffix first and the
// legacy one after, on the derivation path and in the global scan alike
// (the legacy suffix also ends-matches the new id, so an install that
// somehow carries both resolves to the family-prefixed one, which sorts
// first). Suffixes not listed here — `_plan_narrative` — never moved. The
// price sensor is no headline stat, but the history pan derives it the same
// way and #1227 renamed it too.
const LEGACY_STAT_SUFFIXES = {
  "_plan_predicted_savings": "_predicted_savings",
  "_plan_savings_percentage": "_savings_percentage",
  "_plan_optimization_score": "_optimization_score",
  "_plan_monthly_savings": "_monthly_savings",
  "_cost_current_electricity_price": "_current_electricity_price",
};
// The `statEntity` suffixes whose sensor this install creates only with an
// optional part: the tank probe (entity.py's DHWEntityMixin, #1542) and the
// hot-water and mixing-valve advisors. Without the part the derivation from
// this card's own plan sensor finds nothing, and a suffix scan would read
// another entry's or another integration's sensor of that name as this
// install's own, which no shape tells apart. So `statEntity` reads them
// through the derivation only, the rule `HistorySource.entityIds` keeps for
// both optional probes (D12 pass 3, P3-G5).
const DERIVE_ONLY_SUFFIXES = new Set([
  "_dhw_temperature",
  "_dhw_setpoint_advisor",
  "_valve_target_recommendation",
]);
// #1333 renamed the two plan sensors' suggested object ids for new installs
// only (`space_heating_plan` -> `plan_space_heating`, `dhw_heating_plan` ->
// `plan_dhw_heating`); an existing install keeps its pre-#1333 registry id.
// Each family therefore has two forms, current first, and both are needed in
// two places that want slightly different strings:
//
//   * discovery (`resolveEntity`) matches a plan id's END, and must also
//     catch a bare `sensor.space_heating_plan`-shaped id (a slim fixture, or
//     a hand-renamed entity that kept the old slug), so it takes the bare
//     suffix -- no leading separator;
//   * derivation (the headline stats and the history view's actuals) STRIPS
//     the resolved plan id's own suffix before appending a sibling's, so it
//     needs the form carrying the separator that precedes the family token.
//
// Order matters in both: the current form leads, so a fresh install resolves
// through it and the legacy entry is only the fallback.
const PLAN_ID_SUFFIXES = {
  space: ["plan_space_heating", "space_heating_plan"],
  dhw: ["plan_dhw_heating", "dhw_heating_plan"],
};
const PLAN_ID_DERIVE = {
  space: ["_plan_space_heating", "_space_heating_plan"],
  dhw: ["_plan_dhw_heating", "_dhw_heating_plan"],
};
// Slot-drag edge auto-pan: how close to the plot edge (screen px) engages it,
// and how often the parked pointer advances the view.
const AUTOPAN_MARGIN_PX = 28;
const AUTOPAN_INTERVAL_MS = 90;

// How far ahead a hand-arranged plan may be pinned. The integration owns this
// number and publishes it as `manual_plan_window_hours`; this is only the value
// used before the first plan has been received. A copy that could drift from the
// service's expiry default is exactly the bug the published attribute prevents.
const MANUAL_PLAN_WINDOW_FALLBACK_H = 20;

// How far ahead of the server's clock the browser's may run before "Apply this
// plan" sends a slot the service refuses: the card trims at its own `now` plus
// the window, the service at the server's. One plan step, because runs start
// on step boundaries: holding back a run that starts within the last step costs
// at most one step's pin before the expiry, and tolerates a clock a step fast.
const APPLY_CLOCK_SKEW_MS = PLAN_STEP_MS;

// Range of the hot water minimum slider. The floor matches the options flow so
// the two editors of the same setting agree. There is deliberately no margin
// constant here: the *ceiling* is computed by the integration and published as
// `dhw_min_temperature_max`, because the backend has to validate against the
// same number and a copy in the card would be free to drift from it. The
// fallback is only reached before the first plan is published.
const DHW_MIN_FLOOR = 35;
const DHW_MIN_FALLBACK = 45;

// Pan and zoom over the plan window (item 23).
//
// Forward-only over the PLAN, deliberately: there is no history of what the
// plan used to say to scroll back into, because both plan sensors declare
// `forecast` unrecorded. The past the card CAN scroll back into is the
// actuals' own recorded history (HistorySource below), and that pan is
// bounded by the constants after these. Over the plan the window stays
// confined to [now, end of plan], and zooming out stops at the plan's real
// extent rather than at the configured plot width -- past the horizon there
// is empty space, not more plan.
const VIEW_MIN_SPAN_MS = 2 * 3600 * 1000;
const VIEW_ZOOM_STEP = 1.4;

// How far back the plan chart may be panned into the recorder's own past
// (the owner's pan-back request), and the fetch-window granularity it is
// loaded in. The span is a product decision, not a config key: 48 h answers
// "what did the pump actually do yesterday and the day before" without
// asking the recorder for a month. The chunk is the lazy unit -- a quick
// peek back costs one 12 h window, never the whole span.
const HISTORY_SPAN_MS = 48 * 3600 * 1000;
const HISTORY_CHUNK_MS = 12 * 3600 * 1000;

// The temperature axis never spans less than this many kelvin, so the
// recorder's 0.1 K steps read as the small moves they are.
const TEMP_AXIS_MIN_SPAN = 2;

// The heat_pump_action modes in which the pump is executing heating (the
// optimizer's own ladder: eco/normal/pre_heat/boost by commanded power,
// hot_water when only the tank runs, comfort/boost from the manual modes,
// system_identification running its experiment). off and idle are the pump
// NOT heating; unknown says nothing. The actioned band draws the first set
// only.
const ACTION_HEATING_MODES = new Set([
  "boost", "comfort", "eco", "hot_water", "normal", "pre_heat",
  "system_identification",
]);

// The expanded dialog's chrome is sized from one font size, set from the
// dialog's measured width so it grows with the chart it sits beside. The
// floor is the card's own 14 px base (R10-CARD-VOICE, the harmony study's
// H1): an ENLARGED view that set its em chrome under the tile's was smaller
// than the tile until the dialog reached 1333 px. The ceiling is what the
// dialog's 1700 px width cap can reach, 1700 x 0.0105 = 17.85; the 21 it
// used to be could never be reached (C3).
const DIALOG_FONT_RATIO = 0.0105;
const DIALOG_FONT_PX_MIN = 14;
const DIALOG_FONT_PX_MAX = 18;

// How many entities the setup page's picker will RENDER at once. A large
// installation has thousands, and a select with thousands of options is both
// slow to build and useless to scroll. Since v5.1.4 this is a render bound
// and nothing else: it is applied after the picker's text filter, so any
// entity on the install is reachable by typing a few characters of its name
// or its id, and the footnote says when the list is standing on more than it
// shows.
const PICKER_MAX_OPTIONS = 200;

// The setup diagram's viewBox width, and how far down a dragged box may be
// parked. Both are needed outside the drawing itself: the layout editor turns
// pointer coordinates into viewBox units, which only works against the same
// width the drawing used.
const SETUP_W = 720;
const SETUP_MAX_Y = 2000;
// One box's width. Module-level because the caption wrapper needs it before
// the layout below has run.
const SETUP_COL_W = 200;

// How far the drawing's text sits inside a card, so nothing is pressed
// against the border it is written in. v5.1.4 put this at 16 against the
// hand-drawn contour's walls at x+2 and x+w-2; the card's border is at x and
// x+w, so 16 now leaves a full 16 units of margin. The box width (200), the
// column abscissae and the row arithmetic are unchanged.
const SETUP_PAD = 16;
// The gutter kept between a row's label and its right-anchored value, and the
// narrowest label worth keeping whole. Below `SETUP_MIN_LABEL_W` the row stops
// squeezing the label and shortens the VALUE instead -- see `fitSlotRow`.
const SETUP_ROW_GAP = 8;
const SETUP_MIN_LABEL_W = 78;
// How many lines a slot row's label may wrap to before its tail is cut
// (R10-UX-SETUP). Two fits every label the places actually publish ("Lower
// floor temperature", "Hot water circulation temperature") with the value
// beside it; a third would start to cost more height than the name is worth.
const SETUP_ROW_LINES = 2;
// The card's corner radius, in viewBox units: `--hpo-radius-m` (12 px) at the
// scale this diagram is authored at, so a card is as round as a tile.
const SETUP_CARD_R = 10;
// One precision per unit on the diagram (R10-UX-SETUP). Home Assistant
// formats every entity at the precision that entity sets for itself, so the
// same diagram carried "19.30 °C" beside "20.8 °C": two spellings of one unit
// read as two different amounts of evidence about the same house. A unit NOT
// named here keeps Home Assistant's own spelling -- inventing a precision for
// a unit nobody chose is how a wrong number gets published.
const SETUP_UNIT_DECIMALS = {
  "°C": 1, "°F": 1, "K": 1, "%": 1, "W/m²": 0, "W/m2": 0,
};
// The Configure button every card ends with (R10-CARD-VOICE): "Configure"
// over the name of the options page it means, both on the drawing's 11-unit
// tier (the harmony study's H2), this much padding inside the button's
// border, and the button sitting half a pad above the card's bottom edge.
// SETUP_CHIP_H is the button with a one-line page name; a name wider than the
// button's inside ("Heating system and heat storage" is 164 units at 11 in a
// 152-unit inside) wraps, and each further line adds SETUP_CHIP_LINE.
const SETUP_CHIP_H = 30;
const SETUP_CHIP_LINE = 12;
const SETUP_CHIP_PAD = 8;
// The type disc on a card's outer top corner (R10-CARD-VOICE, the owner's
// prototype 1): its radius, and the glyph each place type draws in it, on a
// 10-unit grid centred on the disc. The wood tank's glyph is the coil's
// spring whenever a hot-water coil is configured in it. The disc is 18 units
// across; its glyph strokes at 1.5 (the card's icon and pipe tier, H2) and
// its rim at 1 (the box outline tier), in `.type-badge`.
const SETUP_BADGE_R = 9;
const SETUP_BADGE_GLYPH = {
  outside: `<path d="M-1.5-4.4 v5.4 a2.1 2.1 0 1 0 3 0 V-4.4 a1.5 1.5 0 0 0-3 0" /><path d="M0-2.4 v4" />`,
  heat_source: `<rect x="-4" y="-4" width="8" height="8" rx="1.6" /><circle cx="0" cy="0" r="2.2" /><path d="M0-2.2 V0 M1.9 1.1 L0 0 M-1.9 1.1 L0 0" />`,
  valve: `<path d="M-4-3 L4 3 L4-3 L-4 3 Z" />`,
  store: `<path d="M-4-3 v4.6 a4 2.4 0 0 0 8 0 V-3" /><ellipse cx="0" cy="-3" rx="4" ry="1.5" />`,
  hot_water: `<path d="M-4-3 v4.6 a4 2.4 0 0 0 8 0 V-3" /><ellipse cx="0" cy="-3" rx="4" ry="1.5" /><path d="M0-0.6 c1.3 1.7 2.1 2.6 2.1 3.5 a2.1 2.1 0 0 1-4.2 0 C-2.1 2 -1.3 1.1 0-0.6 z" />`,
  coil: `<path d="M-4.6 0 c1.3-2.9 2.6-2.9 3.9 0 s2.6 2.9 3.9 0" /><circle cx="-5" cy="0" r="0.9" /><circle cx="5" cy="0" r="0.9" />`,
  radiator: `<rect x="-4.5" y="-3" width="9" height="5" rx="1" /><path d="M-3-3 v5 M-1-3 v5 M1-3 v5 M3-3 v5" />`,
  slab: `<path d="M-5 0 h10 v2.2 h-10 z" /><path d="M-5 4.4 l1.2-1.2 M-3.2 4.4 l1.2-1.2 M-1.4 4.4 l1.2-1.2 M0.4 4.4 l1.2-1.2 M2.2 4.4 l1.2-1.2" />`,
};
// Each place's type, by place id. The wood tank is a store until a coil is
// configured in it, which `setupSvgHtml` decides; a place the backend added
// ahead of this map draws no disc rather than a wrong one.
const SETUP_PLACE_TYPE = {
  outdoor: "outside",
  heat_pump: "heat_source",
  mixing_valve: "valve",
  buffer_tank: "store",
  wood_tank: "store",
  dhw_tank: "hot_water",
  upper_zone: "radiator",
  lower_zone: "slab",
};
// A zone's type is its configured emitter where `describe_setup` publishes
// one in `zone_emitters` (R11 D12 P2-G4); the positional type above stands
// only where the install gave no answer.
const SETUP_EMITTER_TYPE = { floor: "slab", radiators: "radiator" };

// ---- Text metrics for the setup drawing -----------------------------------
//
// SVG text neither wraps nor measures itself before it is on screen, so the
// layout has to know how wide a string will render BEFORE it writes it.
// `getComputedTextLength` needs a live, laid-out element; this is the cheap
// substitute: per-glyph advance widths for the sans-serif face the diagram
// is drawn in, as a fraction of the font size, from Helvetica/Arial metrics
// (the faces every platform this runs on falls back to agree within a few
// percent, and the layout only needs to know "does this fit").
//
// The estimate this replaces was a character COUNT -- "a label longer than
// 15 characters is too long" -- which prices an "i" and a "W" the same. It
// under-measured `123 W/m² · Open-Meteo` (proportional digits, a middot, a
// superscript two) badly enough that the right-anchored value ran straight
// through the label beside it on the reporter's install.
const GLYPH_W = (() => {
  const m = new Map();
  const put = (chars, w) => {
    for (const c of chars) m.set(c, w);
  };
  put("ijl", 0.22);
  put(" .,:;!'", 0.28);
  put("ft/I()[]|", 0.3);
  put("r-·²\u00ad", 0.34);
  put("°", 0.4);
  put("ckvxyzsJ", 0.51);
  put("abdeghnopqu0123456789$?L", 0.56);
  put("åäöéèüáà", 0.56);
  put("w", 0.72);
  put("ABEFKPSTVXYZ&", 0.68);
  put("CDGHNOQRU+=<>", 0.74);
  put("mM%@", 0.86);
  put("W", 0.94);
  put("…—", 1.0);
  return m;
})();
const GLYPH_W_DEFAULT = 0.58;
// Semibold text (the values and the titles) sets a few percent wider than
// the regular face at the same size.
const GLYPH_BOLD_FACTOR = 1.06;

/** Rendered width of `s` at `size` px, in viewBox units.
 *
 * Per-glyph, where the chart's `textWidth` is a flat `length * CHAR_WIDTH_EM`:
 * a row here carries a value beside a label, so the two have to be MEASURED
 * against each other and a character count cannot tell "iiii" from "WWWW".
 * The two functions are deliberately not merged -- the axis only needs to know
 * whether a tick label clears its neighbour, this needs to know exactly how
 * much room is left -- and neither may take the other's name: declarations
 * hoist, so a second `textWidth` would silently win and leave this table
 * unused (which is what D7-s3-02 found it doing).
 */
function setupTextW(s, size, bold) {
  let em = 0;
  for (const c of String(s)) em += GLYPH_W.has(c) ? GLYPH_W.get(c) : GLYPH_W_DEFAULT;
  return em * size * (bold ? GLYPH_BOLD_FACTOR : 1);
}

/** `s` shortened with an ellipsis until it fits `width`, or "" if nothing does.
 *
 * Trailing spaces are dropped before the ellipsis is added: "Lower floor …"
 * reads as a typo, "Lower floor…" reads as a name that continues.
 */
function ellipsize(s, width, size, bold) {
  const full = String(s);
  if (setupTextW(full, size, bold) <= width) return full;
  const dots = setupTextW("…", size, bold);
  let out = "";
  let w = dots;
  for (const c of full) {
    const cw = setupTextW(c, size, bold);
    if (w + cw > width) break;
    out += c;
    w += cw;
  }
  out = out.replace(/[\s·-]+$/, "");
  return out ? `${out}…` : "";
}

/** `text` broken into at most `maxLines` lines: the first fitted to `firstW`,
 * the rest to `restW`, at word boundaries.
 *
 * SVG text does not wrap itself, so where a line ends is the drawing's to
 * decide and this is the rule that decides it. A single word wider than the
 * line it opens still opens it -- breaking a word mid-token reads worse than
 * a line the reader can measure, and `ellipsize` is where such a line is
 * finally cut. Whatever did not fit the last line is dropped, and the last
 * line then says so with an ellipsis, so a label that continues still reads
 * as a name rather than as a name that ended there.
 */
function wrapText(text, firstW, restW, maxLines, size) {
  const wide = (s) => setupTextW(s, size, false);
  const words = String(text).split(/\s+/).filter(Boolean);
  const lines = [];
  let cur = "";
  let room = firstW;
  let cut = null;
  for (let i = 0; i < words.length; i++) {
    const grown = cur ? `${cur} ${words[i]}` : words[i];
    if (!cur || wide(grown) <= room) {
      cur = grown;
      continue;
    }
    if (lines.length + 1 >= maxLines) {
      cut = words.slice(i).join(" ");
      break;
    }
    lines.push(cur);
    cur = words[i];
    room = restW;
  }
  const lastRoom = lines.length ? restW : firstW;
  if (cut !== null) {
    lines.push(ellipsize(`${cur} ${cut}`, lastRoom, size, false) || cur);
    return lines;
  }
  if (cur) lines.push(cur);
  const at = lines.length - 1;
  const room0 = at === 0 ? firstW : restW;
  if (at >= 0 && wide(lines[at]) > room0) {
    lines[at] = ellipsize(lines[at], room0, size, false);
  }
  return lines.filter(Boolean);
}

/** `formatted` ("19.30 °C", "19,30 °C") at the precision its UNIT is drawn
 * with (R10-UX-SETUP); anything else is returned as it came.
 *
 * The separator is the one the input used, so a comma-decimal language keeps
 * its comma; the number itself is parsed and re-rendered rather than the
 * string sliced, so "19.30" cannot come back as "19.3" by accident of where
 * the unit happens to sit.
 */
function onePrecision(formatted, unit) {
  const places = SETUP_UNIT_DECIMALS[unit];
  if (places === undefined) return formatted;
  const text = String(formatted);
  const at = unit ? text.lastIndexOf(unit) : -1;
  const raw = at > 0 ? text.slice(0, at) : text;
  const tail = at > 0 ? text.slice(at) : "";
  // What sits between the number and its unit -- and whether anything does --
  // is the formatter's, not ours: "19.30 °C" keeps its space and "19.30°C"
  // keeps its lack of one.
  const digit = raw.replace(/\s+$/, "");
  const m = /^(-?\d+(?:[.,]\d+)?)$/.exec(digit);
  if (!m) return formatted;
  const sep = m[1].includes(",") ? "," : ".";
  const fixed = Number(m[1].replace(",", ".")).toFixed(places);
  return `${sep === "," ? fixed.replace(".", ",") : fixed}${
    raw.slice(digit.length)}${tail}`;
}

/** Fit one slot row's label and right-anchored value into `inner` units.
 *
 * The two share one 200-unit row, and one of them has to give when they do
 * not both fit. R10-UX-SETUP: the label WRAPS instead of being cut. v5.1.4
 * ellipsized it into whatever the value left, which is what the owner's
 * screenshot shows as "Hot water temperat…" and "Lower floor …": a name that
 * continues is a name the reader cannot recognize, and the row had the
 * vertical room for a second line all along. The value keeps the first
 * line's right end, and the label takes what is left of that line and the
 * whole width of the next.
 *
 * The value still shortens before the label does, and never by cutting the
 * reading itself: `values` is the ladder of acceptable spellings, longest
 * first ("123 W/m² · Open-Meteo", then "123 W/m²"), and the longest one that
 * leaves the label `SETUP_MIN_LABEL_W` wins. Only a value that cannot even
 * leave the label that much is cut, and only past that does the label lose
 * its tail.
 */
function fitSlotRow(label, values, inner, size) {
  const alts = (Array.isArray(values) ? values : [values]).filter(
    (v) => v !== undefined && v !== null
  );
  const labelW = setupTextW(label, size, false);
  // The label never demands more room than it actually needs, so a short
  // label ("Valve target") can keep a long value whole.
  const reserve = Math.min(labelW, SETUP_MIN_LABEL_W);
  let value = alts[alts.length - 1];
  for (const alt of alts) {
    if (setupTextW(alt, size, true) <= inner - SETUP_ROW_GAP - reserve) {
      value = alt;
      break;
    }
  }
  // A single value so long that even the shortest spelling swamps the row
  // (a sensor whose state is a sentence) is cut as a last resort: an
  // unreadable row still beats two overlapping strings.
  // The bound the ladder just used, so a value the ladder accepted is never
  // cut here: only one that fit no spelling at all is, and then down to the
  // room the label's own minimum reserves.
  let valueW = setupTextW(value, size, true);
  if (valueW > inner - SETUP_ROW_GAP - reserve) {
    value = ellipsize(value, inner - SETUP_ROW_GAP - reserve, size, true);
    valueW = setupTextW(value, size, true);
  }
  return {
    value,
    lines: wrapText(label, inner - SETUP_ROW_GAP - valueW, inner,
      SETUP_ROW_LINES, size),
    // What the row would have said with unlimited room, for the tooltip.
    full: alts[0],
    shortened: value !== alts[0],
  };
}

// The setup drawing's visual vocabulary (R10-UX-SETUP). One flat card per
// place, in the product's own materials: the surface, border, radius and type
// scale the Plan, Savings, Advisor and Health tabs already use.
//
// v4.3.0's vocabulary painted a silhouette per place -- a cloud, a gabled
// house, a domed cylinder, a fan shroud, a bowtie across the valve -- as a
// `setup-contour` path laid over the geometry carrier. On screen that is a
// second, hand-drawn visual language beside the flat tabs, and two outlines
// where the carrier rect's own edge showed through the open parts of the
// silhouette: the owner's 2026-10-14 screenshot names it as sketchy boxes
// with wobbly double borders, and the valve's bowtie sat on the first row's
// label. The card is painted by CSS on the carrier rect itself, so a box has
// exactly ONE border, and it is opaque -- a pipe routed behind a card is
// covered by it rather than drawn across the card's text.
//
// The rect stays the geometry carrier the drag editor and the tests read
// (`setup-box`), and it is now also the paint; `.setup-contour`, `.setup-accent`
// silhouettes and `.setup-coil` are gone with the vocabulary that drew them.
// One pipe detail survives as a rule rather than as ink: a pipe endpoint stops
// ON the card's border, so nothing pulls inside the box to meet a shape.
const SETUP_INSET = 0;
// The title/rows divider under a card's header, shared by every card. Every
// card has something under it -- at the least its Configure button
// (R10-CARD-VOICE) -- so every card draws one; the row-less 32-unit card
// that once drew none is gone. Both ends follow `SETUP_PAD`, so the rule
// under a title starts where the title starts.
const shapeDivider = (x, y, w) => ({
  d: `M ${x + SETUP_PAD} ${y + 21.5} L ${x + w - SETUP_PAD} ${y + 21.5}`,
  cls: "setup-accent divider",
});

// Human names for the places pipes connect. Only the layout editor's
// rejection line uses them -- every box already carries its own title -- so a
// place added on the backend without a label here degrades to its id rather
// than disappearing. This is the only such map: the backend's copy was read
// by nothing but the apply_topology schema, which is what made a dragged
// Outside box unsaveable, and it went with that fix (#546).
const PLACE_LABELS = {
  heat_pump: "places.heat_pump",
  buffer_tank: "places.buffer_tank",
  mixing_valve: "places.mixing_valve",
  upper_zone: "places.upper_zone",
  lower_zone: "places.lower_zone",
  wood_tank: "places.wood_tank",
  wood_valve: "places.wood_valve",
  dhw_tank: "places.dhw_tank",
  slab_shunt: "places.slab_shunt",
};

/** A place id as something a person can read; unknown ids stay as-is. A
 * buffer the model does not run as a store (`topo.buffer.is_store` false) is
 * named by that role, as its box is titled (R11 D12 G6). */
function placeLabel(id, topo) {
  if (id === "buffer_tank" && topo && topo.buffer && topo.buffer.is_store === false) {
    return L("setup.box_system_water");
  }
  return PLACE_LABELS[id] ? L(PLACE_LABELS[id]) : id;
}

/** "mixing_valve>lower_zone" as something a person can read. */
function edgeLabel(name, topo) {
  const [a, b] = String(name).split(">");
  return `${placeLabel(a, topo)} → ${placeLabel(b, topo)}`;
}

// The options page each place's inputs are configured on, by place id, as the
// key of the page's name in this file's STRINGS (R10-UX-SETUP's folded
// "Configure" control).
//
// R10-DEEPLINK's carry is the reason it is a NAME and not a URL: Home
// Assistant has no route into an options-flow step -- `haLink("options")`
// lands on the integration page with this entry highlighted, and that page's
// own Configure opens the flow -- so copy that points at a step has to say
// which step it means. These are the names `_OPTION_PAGES` gives those steps
// in config_flow.py, and `tests/card.mjs` pins each one against
// `translations/en.json`'s own menu label, so the card cannot drift from the
// flow it points at (the class #2222 is about).
const SETUP_CONFIGURE_PAGE = {
  outdoor: "setup.page_entities",
  upper_zone: "setup.page_entities",
  lower_zone: "setup.page_entities",
  heat_pump: "setup.page_entities_pump",
  buffer_tank: "setup.page_building",
  mixing_valve: "setup.page_building",
  wood_tank: "setup.page_building",
  dhw_tank: "setup.page_hot_water_tank",
};

// Human-readable labels for the plan reason codes the optimizer publishes.
// Without these an unexpected slot is indistinguishable from a bug.
const REASON_LABELS = {
  comfort_floor: "reasons.comfort_floor",
  room_floor: "reasons.room_floor",
  cheap_price: "reasons.cheap_price",
  preheat_weather: "reasons.preheat_weather",
  scheduled: "reasons.scheduled",
  terminal_value: "reasons.terminal_value",
  solar_surplus: "reasons.solar_surplus",
  dhw_window: "reasons.dhw_window",
  dhw_ready: "reasons.dhw_ready",
  dhw_preheat: "reasons.dhw_preheat",
  legionella: "reasons.legionella",
  manual_plan: "reasons.manual_plan",
  pump_mode: "reasons.pump_mode",
  idle: "reasons.idle",
  // The settlement's whole-action causes (R10-SAV-REASONS, #2256): energy a
  // receipt books under them is the overlay's or the experiment's, not a step's.
  boost: "reasons.boost",
  block: "reasons.block",
  comfort_mode: "reasons.comfort_mode",
  system_identification: "reasons.system_identification",
  untagged: "reasons.untagged",
};

/** Whether two point series are the same curve, to the plotted precision.
 *
 * Values arrive rounded to two decimals from the integration, so an exact
 * comparison is the right one: a genuinely separate zone differs by far more
 * than that, and a copy differs by nothing at all.
 */
function samePoints(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) {
    if (a[i].t !== b[i].t || a[i].v !== b[i].v) return false;
  }
  return true;
}

/** The swatch for one trace: solid for a solid stroke, dashed for a dashed one.
 *
 * The chart already distinguishes them by stroke, so the tooltip dot has to
 * as well — otherwise two rows in the same colour look like the same line
 * reported twice. The tooltip asks it of an extra trace, which is dashed
 * because it is an extra; the legend asks it of the series' own `dash`,
 * which a series carries when colour alone cannot separate it from another
 * drawn the same way (#558 C1). A legend chip that drew a dashed series
 * solid would hide the very channel that distinguishes it.
 */
function dotStyle(color, dashed) {
  return dashed
    ? `background:repeating-linear-gradient(90deg,${color} 0 3px,transparent 3px 6px)`
    : `background:${color}`;
}

/** Stop a click inside the panel from reaching the card's expand handler. */
function stop(ev) {
  if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
}

/** True when two measured widths differ enough to be worth re-rendering for.
 *
 * Sub-pixel jitter from fractional layout would otherwise re-render on every
 * resize callback for no visible gain.
 */
function significantlyDifferent(next, previous) {
  if (!next) return false;
  if (!previous) return true;
  return Math.abs(next - previous) > 1.5;
}

/** "7" -> "07:00", for a time input. */
function hhmm(hour) {
  const h = Math.max(0, Math.min(23, Math.round(Number(hour) || 0)));
  return `${String(h).padStart(2, "0")}:00`;
}

/** "07:30" -> 7.5, or `fallback` when it is not a time. */
function hourOf(value, fallback) {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(value || "").trim());
  if (!m) return fallback;
  const h = Number(m[1]);
  const min = Number(m[2]);
  if (h > 23 || min > 59) return fallback;
  return h + min / 60;
}

/** `24:00` written the way a time input can hold it.
 *
 * The integration renders a window that runs to the end of the day as
 * `20:00-24:00` on purpose (`dhw_schedule.format_windows`), and reads
 * `20:00-00:00` straight back to the same window -- the round trip is
 * lossless, and `00:00-00:00` is its own documented spelling of a full day.
 * There is no 24:00 in an `<input type="time">`, and `hourOf` parses those,
 * so the conversion happens once here rather than by loosening a parser that
 * would then accept 24:00 from the user as well.
 *
 * Only 24:00 exactly: 24:30 is not a time at all, and turning it into 00:30
 * would invent a window nobody asked for.
 */
function endOfDayAsMidnight(value) {
  return String(value).trim() === "24:00" ? "00:00" : value;
}

/** The day selector a window carries, canonicalised the way the integration's
 * `dhw_schedule` reads it: "daily" (the default, and what a range without one
 * means), "weekdays", "weekend", or a day list such as "Tu-Fr" or "Sa,Su" --
 * kept, capitalised as the integration renders it. `null` for anything else. */
const DAY_TOKENS = ["mo", "tu", "we", "th", "fr", "sa", "su"];
function daySelector(token) {
  const t = String(token || "").trim().toLowerCase();
  if (!t || t === "daily" || t === "everyday" || t === "all") return "daily";
  if (t === "weekdays") return "weekdays";
  if (t === "weekend" || t === "weekends") return "weekend";
  const compact = t.replace(/\s+/g, "");
  if (!/^[a-z]{2}(?:[-,][a-z]{2})*$/.test(compact)) return null;
  if (!compact.split(/[-,]/).every((d) => DAY_TOKENS.includes(d))) return null;
  return compact.replace(/[a-z]{2}/g, (d) => d[0].toUpperCase() + d[1]);
}

/** '06:00-08:30, 17:00-22:00' -> [{days, start, end}, ...]
 *
 * A weekly spec (v6.2.5) puts a day selector before a range -- "weekdays
 * 06:00-08:30, weekend 08:00-09:30"; "Mo 05:30-07:00, Tu-Fr 06:00-08:00,
 * Sa,Su 08:00-09:30" -- and is read here the way `parse_weekly_windows`
 * reads it: the comma is both the segment separator and, inside a day list,
 * the day separator, so a chunk with no digits that parses as day names is
 * the next chunk's selector. A range without a selector is "daily", which is
 * what every flat spec is. */
function parseWindows(spec) {
  if (typeof spec !== "string" || !spec.trim()) return [];
  const chunks = [];
  let pending = "";
  for (const raw of spec.replace(/[;\n]/g, ",").split(",")) {
    const chunk = raw.trim();
    if (!chunk) continue;
    if (!/\d/.test(chunk) && daySelector(chunk)) {
      pending = pending ? `${pending},${chunk}` : chunk;
      continue;
    }
    chunks.push(pending ? `${pending},${chunk}` : chunk);
    pending = "";
  }
  const out = [];
  for (const chunk of chunks) {
    let days = "daily";
    let range = chunk.replace(/[\u2013\u2014]/g, "-");
    const m = /^([A-Za-z][A-Za-z,\s-]*?)\s+(?=\d)/.exec(range);
    if (m) {
      const sel = daySelector(m[1]);
      if (sel) {
        days = sel;
        range = range.slice(m[0].length);
      }
    }
    const r = /^\s*(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})\s*$/.exec(range);
    if (r) out.push({ days, start: r[1], end: r[2] });
  }
  return out;
}

/** A window's range as the integration's parser and the card's messages spell it. */
function windowRange(w) {
  return `${w.start}-${w.end}`;
}

/** The inverse, in the format the integration's parser expects: the selector
 * before its range, and none for "daily" -- a flat spec stays a flat spec. */
function formatWindows(windows) {
  return (windows || [])
    .map((w) => {
      const days = w.days && w.days !== "daily" ? `${w.days} ` : "";
      return `${days}${windowRange(w)}`;
    })
    .join(", ");
}

/** Quiet specs the service call should send. Empty strings are the clear:
 * `_canonical_quiet_updates({})` is `{}` (an omitted key leaves the stored
 * spec), and both specs as `""` writes those empties. Same as `dhw_windows`
 * in `overrides()`: an empty draft is the user removing the last window. */
function quietServiceFields(draft) {
  const silent = formatWindows(
    (draft.quietWindows || []).filter((w) => w.action !== "off")
  );
  const off = formatWindows(
    (draft.quietWindows || []).filter((w) => w.action === "off")
  );
  return {
    quiet_silent_windows: silent,
    quiet_off_windows: off,
    silent_mode_power_fraction: Number.isFinite(Number(draft.silentFraction))
      ? Number(draft.silentFraction)
      : 1,
  };
}

const QUIET_DAY_NAMES = [
  "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
];

/** Same-day intervals for one spec, wrap split the way `windows_for_day` does. */
function windowsOnDay(spec, day) {
  const out = [];
  for (const w of parseWindows(spec || "")) {
    if (!daysNamed(w.days).includes(day)) continue;
    const start = hhmmToHour(w.start);
    const end = hhmmToHour(w.end);
    if (start == null || end == null) continue;
    if (start < end) out.push([start, end]);
    else if (start > end) {
      out.push([start, 24]);
      if (end > 0) out.push([0, end]);
    } else if (start === 0) {
      out.push([0, 24]);
    }
  }
  return out;
}

/** The first cross-spec overlap the card must refuse, or null.
 *
 * Mirrors `quiet_windows.overlap_problem`: an off window may not overlap a
 * hot-water window on the same day; silent and off may not overlap; silent
 * may overlap hot water. */
function quietOverlapProblem(silentSpec, offSpec, dhwSpec) {
  const fmt = (h) => {
    const minutes = Math.round(h * 60) % (24 * 60);
    const hh = String(Math.floor(minutes / 60)).padStart(2, "0");
    const mm = String(minutes % 60).padStart(2, "0");
    return `${hh}:${mm}`;
  };
  const span = (w) => `${fmt(w[0])}-${fmt(w[1])}`;
  const overlaps = (a, b) => a[0] < b[1] && b[0] < a[1];
  for (let day = 0; day < 7; day++) {
    const offDay = windowsOnDay(offSpec, day);
    if (!offDay.length) continue;
    // Hot-water windows first, then silent ones: the first clash is the one reported.
    const others = [
      ["hot-water", windowsOnDay(dhwSpec, day)],
      ["silent", windowsOnDay(silentSpec, day)],
    ];
    for (const window of offDay) {
      for (const [kind, windows] of others) {
        for (const other of windows) {
          if (overlaps(window, other)) {
            return (
              `off window ${span(window)} overlaps ` +
              `the ${kind} window ${span(other)} ` +
              `on ${QUIET_DAY_NAMES[day]}`
            );
          }
        }
      }
    }
  }
  return null;
}

/** Consecutive silent/off steps on the forecast clock, as chart band runs. */
function quietRunsFromActions(forecast, actions) {
  if (!Array.isArray(actions) || !forecast || !forecast.length) return [];
  const step = forecastStepMs(forecast);
  const n = Math.min(actions.length, forecast.length);
  const runs = [];
  let cur = null;
  for (let i = 0; i < n; i++) {
    const code = Number(actions[i]) || 0;
    const name = code === 1 ? "silent" : code === 2 ? "off" : null;
    const t = Date.parse(forecast[i].t);
    if (!name || !Number.isFinite(t)) {
      cur = null;
      continue;
    }
    if (cur && cur.action === name) {
      cur.end = t + step;
    } else {
      cur = { action: name, start: t, end: t + step };
      runs.push(cur);
    }
  }
  return runs;
}

/** Display-only window list. `"always"` is a full-day horizon; anything
 * `parseWindows` cannot read is no guaranteed clock window. `24:00` stays
 * 24.0 — do not fold it to midnight here. */
function displayWindows(spec) {
  if (typeof spec !== "string") return [];
  const raw = spec.trim();
  if (!raw) return [];
  if (raw.toLowerCase() === "always") {
    return [{ days: "daily", start: "00:00", end: "24:00" }];
  }
  return parseWindows(raw);
}

function hhmmToHour(value) {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(value).trim());
  if (!m) return null;
  return Number(m[1]) + Number(m[2]) / 60;
}

/** Monday-first weekday indices for a `parseWindows` day selector. */
function daysNamed(selector) {
  const t = String(selector || "").trim().toLowerCase();
  if (!t || t === "daily" || t === "everyday" || t === "all") {
    return [0, 1, 2, 3, 4, 5, 6];
  }
  if (t === "weekdays") return [0, 1, 2, 3, 4];
  if (t === "weekend" || t === "weekends") return [5, 6];
  const compact = t.replace(/\s+/g, "");
  const tokens = DAY_TOKENS;
  if (!/^[a-z]{2}(?:[-,][a-z]{2})*$/.test(compact)) return [];
  const hyphen = compact.split("-");
  if (hyphen.length === 2 && hyphen[0].length === 2 && hyphen[1].length === 2) {
    const lo = tokens.indexOf(hyphen[0]);
    const hi = tokens.indexOf(hyphen[1]);
    if (lo < 0 || hi < 0) return [];
    const span = ((hi - lo) % 7 + 7) % 7 + 1;
    return Array.from({ length: span }, (_, k) => (lo + k) % 7)
      .sort((a, b) => a - b);
  }
  const days = [];
  for (const part of compact.split(",")) {
    const i = tokens.indexOf(part);
    if (i < 0) return [];
    days.push(i);
  }
  return [...new Set(days)].sort((a, b) => a - b);
}

function hourInRange(h, start, end) {
  if (start < end) {
    if (start <= h && h < end) return true;
    return end >= 24 && h >= start;
  }
  if (start > end) return h >= start || h < end;
  return start === 0;
}

/** Whether the clock at `t` is in a window. With `stepMin`, a window opens at
 * the start of the plan step it falls in, as the plan binds it
 * (`dhw_schedule.binding_windows`, #4242): 13:40 opens at 13:30. */
function clockInDemandWindow(t, windows, stepMin = 0) {
  if (!windows || !windows.length) return false;
  const ms = typeof t === "number" ? t : Date.parse(t);
  if (!Number.isFinite(ms)) return false;
  const d = new Date(ms);
  const h = d.getHours() + d.getMinutes() / 60 + d.getSeconds() / 3600;
  const mon = d.getDay() === 0 ? 6 : d.getDay() - 1;
  for (const w of windows) {
    if (!daysNamed(w.days).includes(mon)) continue;
    const typed = hhmmToHour(w.start);
    const minutes = typed == null ? null : Math.round(typed * 60);
    const start = minutes == null || !(stepMin > 0) ? typed : (minutes - (minutes % stepMin)) / 60;
    const end = hhmmToHour(w.end);
    if (start == null || end == null) continue;
    if (hourInRange(h, start, end)) return true;
  }
  return false;
}

function forecastStepMs(fc) {
  if (fc && fc.length >= 2) {
    const a = Date.parse(fc[0].t);
    const b = Date.parse(fc[1].t);
    if (Number.isFinite(a) && Number.isFinite(b) && b > a) return b - a;
  }
  return 15 * 60 * 1000;
}

function finiteProbe(probe) {
  if (probe === null || probe === undefined || probe === "") return null;
  const v = Number(probe);
  return Number.isFinite(v) ? v : null;
}

/** Display-only DHW overlay: true σ(0) at the probe, then clip in-window
 * `lo` to the guaranteed-window min. Does not mutate `dhwFc`. Option 2
 * (collapse-after-heat) is not applied. */
function overlayDhwDisplay(dhwFc, opts = {}) {
  const out = (Array.isArray(dhwFc) ? dhwFc : []).map((p) => ({ ...p }));
  const stepMin = Math.round(forecastStepMs(out) / 60000);
  const probe = finiteProbe(opts.probe);
  const now = Number(opts.now);
  if (probe != null && Number.isFinite(now)) {
    const centre = Math.round(probe * 100) / 100;
    const step = forecastStepMs(out);
    const firstT = out.length ? Date.parse(out[0].t) : NaN;
    const live = Number.isFinite(firstT) && Math.abs(now - firstT) <= step;
    if (live) {
      out[0] = {
        ...out[0],
        dhw_temp: centre,
        dhw_temp_lo: null,
        dhw_temp_hi: null,
      };
    } else {
      out.unshift({
        t: new Date(now).toISOString(),
        dhw_temp: centre,
        dhw_temp_lo: null,
        dhw_temp_hi: null,
      });
    }
  }
  const W = Number(opts.windowMin);
  const windows = displayWindows(opts.windowsSpec);
  if (windows.length && Number.isFinite(W)) {
    for (const p of out) {
      if (p.dhw_temp_lo == null || p.dhw_temp == null || p.dhw_temp < W) {
        continue;
      }
      if (!clockInDemandWindow(p.t, windows, stepMin)) continue;
      p.dhw_temp_lo = Math.max(p.dhw_temp_lo, W);
    }
  }
  return out;
}

/** The day selector's options: the three named sets, then the seven weekdays
 * Monday-first (matching `DAY_TOKENS` and the backend's `dhw_windows_mon..sun`
 * keys), plus the window's own selector when it is a day list the picker does
 * not offer, so a schedule typed in the options flow survives a round trip
 * through the card. A weekday is offered by its day token ("Mo"), the value
 * `parseWindows` reads back and `formatWindows` writes out. */
function daysOptionsHtml(days) {
  const current = days || "daily";
  const named = [
    ["daily", L("whatif.days_daily")],
    ["weekdays", L("whatif.days_weekdays")],
    ["weekend", L("whatif.days_weekend")],
    ["Mo", L("whatif.days_monday")],
    ["Tu", L("whatif.days_tuesday")],
    ["We", L("whatif.days_wednesday")],
    ["Th", L("whatif.days_thursday")],
    ["Fr", L("whatif.days_friday")],
    ["Sa", L("whatif.days_saturday")],
    ["Su", L("whatif.days_sunday")],
  ];
  const out = named.map(
    ([value, label]) =>
      `<option value="${value}"${value === current ? " selected" : ""}>${esc(label)}</option>`
  );
  if (!named.some(([value]) => value === current)) {
    out.unshift(`<option value="${esc(current)}" selected>${esc(current)}</option>`);
  }
  return out.join("");
}

function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// D4-s1-03: a native <select>'s listbox clips an option's text at a fixed
// PIXEL width (measured by the actual font, never a character count) and
// never ellipsises it, so whatever the browser cuts is simply gone. Keeping
// any visible head before an internal ellipsis just moves the guess: the
// real-browser P9 grid proved a JS-computed "keep this many characters of
// head" can itself sit past where the true pixel clip lands (this project's
// OWN default plan-sensor ids, "...plan_SPACE_heating" / "...plan_DHW_heating",
// clipped at 31 real characters -- short of the ~36-character head the prior
// per-id budget assumed safe). The only placement immune to an unknown clip
// width is putting the disambiguator FIRST: strip the prefix an id shares
// with its riskiest sibling off the FRONT, replacing it with a single
// leading "…", so whatever survives even a narrow clip starts with the part
// that is actually unique. A leading ellipsis costs one character no matter
// how wide the shared prefix was, unlike a kept head, which grows with it.
const PICKER_LABEL_ID_BUDGET = 30;
const PICKER_LABEL_ID_TAIL = 8;
const PICKER_LABEL_RISK_THRESHOLD = 12;
const PICKER_LABEL_STRIP_MIN_TAIL = 6;

function commonPrefixLen(a, b) {
  const n = Math.min(a.length, b.length);
  let i = 0;
  while (i < n && a[i] === b[i]) i += 1;
  return i;
}

function middleEllipsis(s, max = PICKER_LABEL_ID_BUDGET, keepEnd = PICKER_LABEL_ID_TAIL) {
  if (s.length <= max) return s;
  const start = Math.max(0, max - keepEnd - 1);
  return `${s.slice(0, start)}…${s.slice(s.length - keepEnd)}`;
}

function pickerLabelIds(ids) {
  const out = {};
  for (const id of ids) {
    let risk = 0;
    for (const other of ids) {
      if (other === id) continue;
      const shared = commonPrefixLen(id, other);
      if (shared > risk) risk = shared;
    }
    if (risk >= PICKER_LABEL_RISK_THRESHOLD) {
      // A sibling shares enough of this id's front that any head-preserving
      // truncation risks landing before they part ways -- strip that shared
      // run off the front instead, so the differentiator sits right after
      // the leading "…" regardless of clip width. Always keep at least a
      // handful of the id's own trailing characters, even when risk covers
      // almost the whole id (an HA auto-suffix twin differing only by a
      // trailing "_2").
      const stripLen = Math.min(risk, Math.max(0, id.length - PICKER_LABEL_STRIP_MIN_TAIL));
      out[id] = stripLen > 0 ? `…${id.slice(stripLen)}` : id;
    } else {
      // No sibling shares a risky prefix -- a plain length-budgeted
      // middle-ellipsis is enough, and keeps more context for a merely-long
      // but non-colliding id than stripping its front would.
      out[id] = middleEllipsis(id);
    }
  }
  return out;
}

function niceNum(range, round) {
  const exponent = Math.floor(Math.log10(range || 1));
  const fraction = range / Math.pow(10, exponent);
  let niceFraction;
  if (round) {
    if (fraction < 1.5) niceFraction = 1;
    else if (fraction < 3) niceFraction = 2;
    else if (fraction < 7) niceFraction = 5;
    else niceFraction = 10;
  } else {
    if (fraction <= 1) niceFraction = 1;
    else if (fraction <= 2) niceFraction = 2;
    else if (fraction <= 5) niceFraction = 5;
    else niceFraction = 10;
  }
  return niceFraction * Math.pow(10, exponent);
}

// Return { min, max, ticks[] } for a "nice" axis covering [lo, hi].
function niceAxis(lo, hi, maxTicks) {
  if (!isFinite(lo) || !isFinite(hi)) return { min: 0, max: 1, ticks: [0, 1] };
  if (lo === hi) {
    lo -= 1;
    hi += 1;
  }
  const range = niceNum(hi - lo, false);
  const step = niceNum(range / Math.max(1, maxTicks - 1), true);
  const niceMin = Math.floor(lo / step) * step;
  const niceMax = Math.ceil(hi / step) * step;
  const ticks = [];
  for (let v = niceMin; v <= niceMax + step * 0.5; v += step) {
    ticks.push(Math.round(v * 1e6) / 1e6);
  }
  return { min: niceMin, max: niceMax, ticks };
}

function clampNum(v, lo, hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

/** An expiry for prose.
 *
 * A pinned plan now lasts 20 hours from the moment it is applied, so the expiry
 * usually falls on the following day. Under the old midnight rule the day was
 * implicit and a bare "until 08:30" was unambiguous; it no longer is, so say
 * which day whenever it is not today.
 *
 * Dates are formatted in ACTIVE_LANG, not the browser locale: this string is
 * embedded in prose translated per hass.language, and a browser set to
 * another language would otherwise yield "Låst till 17:00 på Friday".
 */
function fmtExpiry(when) {
  const time = when.toLocaleTimeString(ACTIVE_LANG, {
    hour: "2-digit",
    minute: "2-digit",
  });
  const today = new Date();
  const sameDay =
    when.getFullYear() === today.getFullYear() &&
    when.getMonth() === today.getMonth() &&
    when.getDate() === today.getDate();
  if (sameDay) return time;
  const tomorrow = new Date(today);
  tomorrow.setDate(tomorrow.getDate() + 1);
  const isTomorrow =
    when.getFullYear() === tomorrow.getFullYear() &&
    when.getMonth() === tomorrow.getMonth() &&
    when.getDate() === tomorrow.getDate();
  if (isTomorrow) return L("time.tomorrow", { time });
  return L("time.on_weekday", {
    time,
    weekday: when.toLocaleDateString(ACTIVE_LANG, { weekday: "long" }),
  });
}

/** A temperature for prose: no trailing ".0" on whole degrees. */
function fmtTemp(v) {
  return Number.isInteger(v) ? String(v) : v.toFixed(1);
}

function fmtTick(v) {
  if (Math.abs(v) >= 10) return v.toFixed(0);
  if (Number.isInteger(v)) return String(v);
  return v.toFixed(1);
}

/** Rough rendered width of a chart label, in the chart's viewBox units.
 *
 * The one owner of the chart's label-width rule (ARCH2-s5 C1): both places
 * that ask how wide a tick label will be -- the axis pitch and the edge clamp
 * -- go through here, because the two had drifted and only one of them knew
 * about the boosted compact font (D4-01), which grows a label without moving
 * its tick.
 */
function textWidth(str, size) {
  return str.length * size * CHAR_WIDTH_EM;
}

/** Editing model for hand-arranged run slots.
 *
 * The plan is published per timestep, but nobody thinks in timesteps: a user
 * thinks "hot water runs from 04:00 to 06:00". So the steps are collapsed into
 * runs, all editing happens on runs, and the result is only ever expanded back
 * to steps when a cost is needed.
 *
 * Everything here is pure and knows nothing about the DOM or the chart, which
 * is what makes the dragging logic testable at all -- the geometry can be
 * exercised without a browser, and a pointer event ends up being nothing more
 * than a delta in milliseconds.
 *
 * Times are epoch milliseconds throughout. Runs are always kept sorted, gap-
 * free of overlaps, and inside the horizon, so no caller has to defend itself
 * against a half-edited arrangement.
 */
const SlotModel = {
  /** Collapse per-step power into contiguous runs of "on". */
  runsFrom(forecast, field, threshold = 0.05, stepMs = 15 * 60000) {
    const runs = [];
    let run = null;
    for (const point of forecast || []) {
      const t = Date.parse(point.t);
      if (!Number.isFinite(t)) continue;
      const on = Number(point[field]) > threshold;
      if (on && !run) run = { start: t, end: t + stepMs };
      else if (on && run) run.end = t + stepMs;
      else if (!on && run) {
        runs.push(run);
        run = null;
      }
    }
    if (run) runs.push(run);
    return runs;
  },

  /** Round to the planning grid. Anything finer cannot be acted on anyway. */
  snap(ms, stepMs) {
    return Math.round(ms / stepMs) * stepMs;
  },

  /** Sort, drop empties and merge what now touches.
   *
   * Dragging one run across another is a normal gesture, not an error, so
   * overlaps are resolved by merging rather than by refusing the move.
   *
   * This deliberately does *not* clamp to the editable range. That range
   * begins at the present, so clamping every run to it would haul slots that
   * have already run forward into the future and merge them together --
   * rewriting history to make room for an edit. Only the run being edited is
   * constrained, by the caller that knows which one that is.
   */
  normalize(runs, stepMs) {
    const clean = (runs || [])
      .map((r) => ({ start: r.start, end: r.end }))
      .filter((r) => r.end - r.start >= stepMs)
      .sort((a, b) => a.start - b.start);

    const out = [];
    for (const run of clean) {
      const last = out[out.length - 1];
      if (last && run.start <= last.end) last.end = Math.max(last.end, run.end);
      else out.push({ ...run });
    }
    return out;
  },

  /** Slide a whole run, keeping its length. */
  move(runs, index, deltaMs, stepMs, bounds) {
    const run = runs[index];
    if (!run) return runs;
    const length = run.end - run.start;
    const [lo, hi] = bounds;
    let start = this.snap(run.start + deltaMs, stepMs);
    // Clamp the run as a unit; letting the start clamp alone would silently
    // stretch or shrink it at the horizon edges.
    start = Math.max(lo, Math.min(hi - length, start));
    const moved = runs.map((r, i) =>
      i === index ? { start, end: start + length } : r
    );
    return this.normalize(moved, stepMs);
  },

  /** Drag one end of a run. The other end stays put. */
  resize(runs, index, edge, deltaMs, stepMs, bounds) {
    const run = runs[index];
    if (!run) return runs;
    const next = { ...run };
    const [lo, hi] = bounds;
    if (edge === "start") {
      next.start = Math.max(
        lo,
        Math.min(this.snap(run.start + deltaMs, stepMs), run.end - stepMs)
      );
    } else {
      next.end = Math.min(
        hi,
        Math.max(this.snap(run.end + deltaMs, stepMs), run.start + stepMs)
      );
    }
    const resized = runs.map((r, i) => (i === index ? next : r));
    return this.normalize(resized, stepMs);
  },

  /** Add a run at a point, sized to fit whatever gap it lands in. */
  add(runs, atMs, stepMs, bounds, preferredMs = 60 * 60000) {
    const [lo, hi] = bounds;
    const at = Math.max(lo, Math.min(hi - stepMs, this.snap(atMs, stepMs)));
    // Grow up to the preferred length but stop at the next run, so adding
    // between two runs does not silently swallow the one after it.
    const following = runs.find((r) => r.start >= at);
    const limit = following ? following.start : hi;
    const end = Math.min(at + preferredMs, limit, hi);
    if (end - at < stepMs) return runs;
    return this.normalize([...runs, { start: at, end }], stepMs);
  },

  remove(runs, index) {
    return runs.filter((_, i) => i !== index);
  },

  /** Index of the run containing a time, or -1. */
  indexAt(runs, ms) {
    return runs.findIndex((r) => ms >= r.start && ms < r.end);
  },

  /** Typical power of a channel while it is running.
   *
   * The arrangement says when to run, not how hard; the optimizer still picks
   * the magnitude. For an estimate, what the plan already does while running
   * is a far better guide than a nameplate rating.
   */
  typicalPower(forecast, field, threshold = 0.05) {
    const on = (forecast || [])
      .map((p) => Number(p[field]))
      .filter((v) => Number.isFinite(v) && v > threshold);
    if (!on.length) return 0;
    return on.reduce((a, b) => a + b, 0) / on.length;
  },

  /** Cost of running a channel over these runs, at the horizon's prices. */
  cost(runs, forecast, powerKw, stepMs) {
    if (!powerKw) return 0;
    const dtHours = stepMs / 3600000;
    let total = 0;
    for (const point of forecast || []) {
      const t = Date.parse(point.t);
      const price = Number(point.price);
      if (!Number.isFinite(t) || !Number.isFinite(price)) continue;
      // A step counts when its midpoint is covered, so a run that starts
      // mid-step is not double-counted at both ends.
      const mid = t + stepMs / 2;
      if (runs.some((r) => mid >= r.start && mid < r.end)) {
        total += powerKw * dtHours * price;
      }
    }
    return total;
  },
};


// The setup diagram, as one top-level function (#95): its own rendering
// path, taking the layout-editing state explicitly instead of reaching
// back into the class. Returns the svg markup and the laid-out boxes --
// the geometry carrier the drag editor and the QA renderer read.
/** A drawn edge's key, `from>to`: the diagram's data-edge, the rejected set's and the editor's. */
const edgeKey = (e) => `${e[0]}>${e[1]}`;

function setupSvgHtml(topo, ctx) {
  let boxesOut = null;
  // The width this diagram is drawn at, in CSS px, through the ctx thunk;
  // 0 before the canvas has ever been laid out (D4-01).
  const drawnWidth = ctx.setupWidth ? ctx.setupWidth() : 0;
  const editing = ctx.editing;
  const W = SETUP_W;
  // ViewBox units per CSS pixel at the width this drawing lands in, 0 until
  // the canvas has been laid out once (the chart's #256 contract). Every
  // target in here converts its pixel floor through this one value.
  const unitsPerPx = drawnWidth > 0 ? W / drawnWidth : 0;
  const r2 = (n) => Math.round(n * 100) / 100;
  // Whether the model runs the wood tank as its own store (issue #40).
  // Published by `describe_setup`; absent on older descriptions, where
  // false is the right answer because that is the model they ran.
  const twoTank = !!topo.two_tank_modelled;
  // The wood valve stopped being a box in v4.0.0 (#40 feedback, item 3):
  // its one slot lives on the 4-way valve or the wood tank now. An old
  // coordinator can still publish the slot at the removed place, so the
  // same re-homing is applied here rather than letting the slot vanish.
  const normPlace = (p) =>
    p === "wood_valve" ? (twoTank ? "mixing_valve" : "wood_tank") : p;
  const slotsAt = (place) =>
    topo.slots.filter((s) => normPlace(s.place) === place);
  const boxes = [];
  // SVG text does not wrap, and a caption longer than the box runs
  // straight past its border — measured in a real browser, the no-valve
  // caption overflowed by 19 viewBox units. Captions are therefore
  // wrapped here, before layout, where the box height still follows the
  // line count. The rule is the measured width of the row's text area
  // (v5.1.4 -- it was a 34-character count, which cannot tell "iiii"
  // from "WWWW" and had to be re-guessed every time the padding moved).
  // A caption is one line of prose and reads badly broken mid-phrase, so
  // it is allowed to lean into the right padding before it wraps: what it
  // must not do is reach the card's border. Eight units clear of it.
  const captionW = SETUP_COL_W - SETUP_PAD - 8;
  const wrapExtra = (s, size = 12) => {
    const lines = [];
    let cur = "";
    for (const w of String(s).split(/\s+/)) {
      const next = cur ? `${cur} ${w}` : w;
      if (setupTextW(next, size, false) > captionW && cur) {
        lines.push(cur);
        cur = w;
      } else cur = next;
    }
    if (cur) lines.push(cur);
    return lines;
  };
  // A box is a titled list of slot rows; its height follows its contents.
  // The first place is the box's identity -- the id edges and saved
  // positions name it by -- and any others are slots that live on the same
  // physical thing (the floor loop's return probe is on the slab).
  // `lead` is prose that qualifies the whole box and reads before its rows
  // (the hot water tank's coil state); `extra` is a note that follows them.
  const box = (col, title, places, extra, lead) => {
    const rows = [];
    for (const p of places) {
      for (const s of slotsAt(p)) rows.push(s);
    }
    boxes.push({
      col, title, rows, place: places[0],
      extra: (extra || []).flatMap((x) => wrapExtra(x)),
      // On the drawing's 11-unit tier, the coil wording's own (H2).
      lead: (lead || []).flatMap((x) => wrapExtra(x, 11)),
    });
  };

  const valve =
    topo.valve_mode && topo.valve_mode !== "none";
  // The hot water tank refills through a coil in the wood tank (v3.15.1).
  // `describe_setup` only sets `dhw_wood_coil` when the coil can actually
  // preheat anything, so the drawing follows the flag rather than re-deriving
  // the conditions and risking a picture the model disagrees with. The option
  // switched on WITHOUT that model is its own state (R10-CARD-VOICE): it used
  // to draw exactly what no option draws, so the owner who had just switched
  // it on was told nothing. Absent on older descriptions, read as no coil.
  const dhwCoil = !!topo.dhw_wood_coil;
  const coilState = dhwCoil
    ? "active"
    : topo.dhw_wood_coil_configured ? "off" : "none";
  // With two modelled stores the names have to say which tank is which,
  // and the one valve is the physical 4-way device the wood tank, the
  // heat-pump tank and both floors all meet at.
  const tankTitle = L(twoTank ? "setup.box_hp_tank" : "setup.box_buffer_tank");
  const valveTitle = L(
    twoTank ? "setup.box_4way_valve" : "setup.box_mixing_valve"
  );
  box(0, L("setup.box_outside"), ["outdoor"]);
  box(0, L("setup.box_heat_pump"), ["heat_pump"]);
  if (topo.wood && topo.wood.present) {
    // Honest caption: while wood heat is a single-tank abstraction the
    // drawing must say so rather than let the separate box imply
    // separately modelled physics. Under the two-tank model the box is
    // the physics, so the caption comes off (issue #40).
    box(0, L("setup.box_wood_tank", { v: Math.round(topo.wood.volume_l) }),
      ["wood_tank"],
      twoTank ? [] : [L("setup.wood_caption")]);
  }
  const buf = topo.buffer || {};
  const bufExtra = valve
    ? [buf.is_store
        ? L("setup.buffer_stores", { t: Math.round(buf.max_temp) })
        : L("setup.buffer_too_small")]
    : [L("setup.no_valve_caption")];
  if (valve) {
    box(1, `${valveTitle} (${esc(String(topo.valve_mode))})`,
      ["mixing_valve"]);
  }
  // Water the optimizer cannot plan around -- no buffer at all is modelled as
  // 35 L of loop water -- is named by that role, not as a tank (R11 D12 G6).
  const bufTitle = buf.is_store ? tankTitle : L("setup.box_system_water");
  box(1, `${bufTitle} (${Math.round(buf.volume_l || 0)} L)`,
    ["buffer_tank"], bufExtra);
  // Where a coil is possible at all -- a wood tank and a hot water tank --
  // the hot water box says which of the three states it is in, in words, so
  // the wood tank's disc is never the only carrier of it.
  const coilWords = {
    active: ["setup.dhw_coil_caption", "setup.dhw_coil_preheats"],
    off: ["setup.dhw_coil_off", "setup.dhw_coil_off_why"],
    none: ["setup.dhw_coil_none", "setup.dhw_coil_none_why"],
  };
  // A combi store (#3225) makes hot water from the buffer's own water: the
  // box says so, and its pipe leaves the buffer rather than the pump.
  const combi = topo.dhw_source === "combi";
  if (topo.dhw) box(1, L("setup.box_dhw_tank"), ["dhw_tank"],
    combi ? [L("setup.dhw_combi_caption")] : [],
    topo.wood && topo.wood.present ? coilWords[coilState].map((k) => L(k)) : []);
  box(2, L(topo.two_zone ? "setup.box_upper_floor" : "setup.box_house"),
    ["upper_zone"]);
  if (topo.two_zone) {
    const lowerEmitter = (topo.zone_emitters || {}).lower_zone;
    box(2, L(lowerEmitter === "radiators"
      ? "setup.box_lower_floor_radiators" : "setup.box_lower_floor"),
    ["lower_zone", "floor_loop"]);
  }

  // ---- what each box draws ------------------------------------------------
  //
  // Done before the layout, because a box's height follows the text it will
  // hold and not the number of slots it has: a label wraps to a second line
  // (R10-UX-SETUP, `fitSlotRow`) and a folded block is its own two.
  const rowH = 17;
  const pad = 8;
  const colW = SETUP_COL_W;
  const inner = colW - 2 * SETUP_PAD;
  // The slot keys whose folded block the reader has opened. A Set of keys
  // rather than of boxes, so a deep link that names one slot opens the block
  // that slot is in without having to know which box that is.
  const openKeys = ctx.unsetOpen || new Set();

  for (const b of boxes) {
    const liveRows = [];
    const unsetRows = [];
    for (const s of b.rows) {
      let reading = ctx.slotLive(s);
      // A value the plan actively uses must never read as absent: with no
      // radiation sensor the irradiance still comes from Open-Meteo or
      // the weather forecast, and the box says which.
      if (reading === null && s.key === "solar_radiation_entity") {
        reading = ctx.solarFallback();
      }
      if (reading === null) {
        unsetRows.push({ slot: s });
      } else {
        // Spellings of this value from longest to shortest, for the row to
        // choose between. Anything tagged with its provenance after a
        // middot ("123 W/m² · Open-Meteo") can fall back to the reading on
        // its own; the tag then rides in the row's tooltip, where it is
        // still one hover away, instead of overwriting the label.
        const alts = reading.includes(" · ")
          ? [reading, reading.split(" · ")[0]]
          : [reading];
        liveRows.push({ slot: s, fit: fitSlotRow(s.label, alts, inner, 12) });
      }
    }
    for (const row of unsetRows) {
      row.fit = fitSlotRow(row.slot.label, [L("setup.not_configured")], inner, 12);
    }
    b.liveRows = liveRows;
    b.unsetRows = unsetRows;
    // Open when ANY of the box's unset slots was asked for by name.
    // The fold's own open state. It is not `open`: that is the navigation
    // primitive's name, which `tests/card.mjs`'s census refuses anywhere but
    // `navigateTo` and the dialog's own `open()`, so an unrelated boolean
    // carrying it would be a namesake the census cannot tell from a link.
    b.foldOpen = unsetRows.some((r) => openKeys.has(r.slot.key));
    // The folded block is ALWAYS drawn when there are unset slots -- its own
    // count line is what opens and closes the rows --
    // so its rows are counted once here, wrapped once, and drawn from the
    // same lines. Counting them anywhere else is how a box loses its last
    // caption off the bottom of the drawing.
    b.foldLines = unsetRows.length
      ? wrapText(L(
          unsetRows.length === 1 ? "setup.unset_count_one" : "setup.unset_count",
          { n: unsetRows.length }
        ), inner, inner, 2, 12)
      : null;
    const lines = (rows) => rows.reduce((n, r) => n + r.fit.lines.length, 0);
    // Every card ends with its Configure button (R10-CARD-VOICE), whether or
    // not any of its inputs is unset: a fully configured box is still the
    // way to the page that owns it. A place this card has no options page
    // for (one the backend added ahead of it) names the place instead: a
    // button that cannot say which step it opens says what it is for,
    // rather than "undefined".
    const page = SETUP_CONFIGURE_PAGE[b.place];
    b.cfgPage = page ? L(page) : placeLabel(b.place, topo);
    const cfgW = inner - 2 * SETUP_CHIP_PAD;
    b.cfgLines = wrapText(b.cfgPage, cfgW, cfgW, 3, 11);
    b.cfgH = SETUP_CHIP_H + SETUP_CHIP_LINE * (b.cfgLines.length - 1);
    b.h = 24 + pad + rowH * (
      b.lead.length + lines(liveRows) + lines(b.foldOpen ? unsetRows : []) +
      b.extra.length + (b.foldLines ? b.foldLines.length : 0)
    ) + b.cfgH + 2;
  }

  // ---- where the boxes go -------------------------------------------------
  //
  // Three columns, top to bottom. A phone gets a legible drawing rather than
  // a reflowed one: the canvas scrolls sideways under 600 px (the media query
  // in the stylesheet, #40 feedback item 1), so the viewBox is never squeezed
  // below the size this layout was authored at and a 12-unit row stays a
  // tappable row. What the card does pay there is reaching half the system at
  // a time -- which is what "labels fit or wrap at every width" is about, and
  // what the row wrapping below answers.
  const colX = [16, 260, 504];
  const colY = [16, 16, 16];
  for (const b of boxes) {
    b.x = colX[b.col];
    b.y = colY[b.col];
    colY[b.col] = b.y + b.h + 14;
  }
  let H = Math.max(...colY) + 4;
  // Cosmetic positions (v3.16.0): the column layout above still runs, so a
  // position for one box leaves every other box where it was, and a place
  // that no longer has a box is simply ignored rather than erroring. The
  // editor's own working positions win over the stored ones while it is
  // open, which is what makes a drag visible.
  const stored =
    topo.positions && typeof topo.positions === "object" ? topo.positions : {};
  const placed = editing
    ? { ...stored, ...(ctx.edit.positions || {}) }
    : stored;
  for (const b of boxes) {
    const at = placed[b.place];
    if (!Array.isArray(at) || at.length < 2) continue;
    const x = Number(at[0]);
    const y = Number(at[1]);
    if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
    // Clamped to the drawing: a box parked outside the viewBox is a box
    // nobody can drag back.
    b.x = Math.max(0, Math.min(W - colW, x));
    b.y = Math.max(0, Math.min(SETUP_MAX_Y, y));
    H = Math.max(H, b.y + b.h + 4);
  }
  // Where the boxes ended up, for the editor's drop tests.
  boxesOut = boxes.map((b) => ({
    place: b.place, x: b.x, y: b.y, w: colW, h: b.h, col: b.col,
  }));

  const parts = [];
  // Connections first, under the boxes: pump and furnace feed the buffer
  // column, which feeds the house column. A pipe is drawn BEFORE the cards
  // and the cards are opaque, so a pipe routed behind one is covered by it
  // rather than drawn across its text.
  const anchor = (b) => ({ x: b.x + colW - SETUP_INSET, y: b.y + b.h / 2 });
  const to = (b) => ({ x: b.x + SETUP_INSET, y: b.y + b.h / 2 });
  // Boxes are found by their place id, never by their (localized) title:
  // matching on display text is exactly what would silently drop pipes the
  // moment a title is translated.
  const findPlace = (p) => boxes.find((b) => b.place === p);
  // Endpoint dots weld pipe to card, and one midpoint chevron says which way
  // the water flows (skipped on rejected pipes -- an arrow on a connection
  // that cannot exist would endorse it). None of these carry `data-edge`: the
  // tests scrape it to read the drawn topology, and must keep seeing exactly
  // one occurrence per pipe.
  const pipeDots = (fx, fy, tx, ty) =>
    `<circle class="setup-pipe-dot" cx="${fx}" cy="${fy}" r="2" />` +
    `<circle class="setup-pipe-dot" cx="${tx}" cy="${ty}" r="2" />`;
  // Apex 2 units ahead of the midpoint, tails 3 behind and 3 to each side.
  const flowGlyph = (mx, my, ux, uy) => {
    const nx = -uy;
    const ny = ux;
    const r = (n) => Math.round(n * 1000) / 1000;
    return `<path class="setup-flow" d="M ${r(mx - 3 * ux + 3 * nx)} ${
      r(my - 3 * uy + 3 * ny)} L ${r(mx + 2 * ux)} ${r(my + 2 * uy)} L ${
      r(mx - 3 * ux - 3 * nx)} ${r(my - 3 * uy - 3 * ny)}" />`;
  };
  const pipeDeco = (fx, fy, tx, ty, vertical, s, invalid) => {
    const dots = pipeDots(fx, fy, tx, ty);
    if (invalid) return dots;
    // The chevron sits at the pipe's midpoint and must lie ALONG it.
    // Both branches used to draw an axis-aligned glyph -- horizontal for
    // every cross-column pipe, vertical for every stacked one -- so on
    // the many pipes whose ends differ in height the arrow crossed the
    // pipe at right angles instead of pointing down it.
    //
    // A cross-column pipe is the cubic `M f C f+40 fy, tx-40 ty, t`, and
    // for it both the midpoint and the direction are exact:
    //   B(0.5)  = (P0 + 3P1 + 3P2 + P3) / 8 = ((fx+tx)/2, (fy+ty)/2)
    //             -- the control handles cancel, so the midpoint is the
    //             chord's midpoint, which is where the glyph already was.
    //   B'(0.5) = 3[(P1-P0)/4 + (P2-P1)/2 + (P3-P2)/4]
    //           ∝ (dx/2 - 20, dy/2)
    //             -- horizontal only when dy is 0. The -20 is the two
    //             40-unit handles pulling back against the run.
    // A stacked pipe is a straight segment, so its direction is simply
    // the flow: `s` is +1 when the box the water leaves is the upper one.
    const mx = (fx + tx) / 2;
    const my = (fy + ty) / 2;
    let ux = 0;
    let uy = s;
    if (!vertical) {
      const vx = (tx - fx) / 2 - 20;
      const vy = (ty - fy) / 2;
      const len = Math.hypot(vx, vy);
      // A tangent of zero length has no direction to draw along; fall
      // back to the caller's left/right hint rather than dividing by 0.
      if (len < 1e-6) {
        ux = s;
        uy = 0;
      } else {
        ux = vx / len;
        uy = vy / len;
      }
    }
    return `${dots}${flowGlyph(mx, my, ux, uy)}`;
  };
  // A pipe is a removable connection only while the editor is open --
  // `removeEdge` (LayoutEditor.onClick/onKeyDown) is a no-op otherwise, so a
  // focus stop that does nothing outside editing would be a keyboard trap
  // with no purpose. D4-s1-04: this is the pipe half of the layout editor's
  // keyboard route -- Enter, Space and Delete all mirror the click that
  // already removes a pipe.
  const pipeKb = editing
    ? (edge) =>
        ` tabindex="0" role="button" aria-label="${esc(
          L("setup.pipe_remove_aria", { label: edgeLabel(edge, topo) })
        )}"`
    : () => "";
  // The coil's pipe carries mains water, not heating water, so it is the one
  // pipe drawn in the accent (R10-CARD-VOICE); `wood-dhw` is its name in the
  // stale-payload fallback below.
  const line = (a, b, edge, cls) => {
    if (!a || !b) return "";
    const invalid = cls === " invalid";
    const extra = (cls || "") +
      (edge === "wood_tank>dhw_tank" || edge === "wood-dhw" ? " coil-pipe" : "");
    // A pipe with no edge name is drawn but is not a connection of the
    // model's: nothing reads it as topology, and the editor cannot remove it.
    const edgeAttr = edge ? ` data-edge="${edge}"${pipeKb(edge)}` : "";
    // While editing, a pipe is a click target, and its 3.5-unit stroke is a
    // few pixels wide (D4-s1-01). An invisible twin on the same path takes
    // the pointer at `_targetMinPx()`, as `.layout-port-hit` does for the
    // ports; it carries `data-hit-edge`, not `data-edge`, so the drawn
    // topology and the pipe's keyboard stop stay the visible path's. Pipes
    // are drawn before the boxes and ports, so either still wins where the
    // band overlaps it.
    // The twin follows the pipe's ornament, which editing hides.
    const hitW = unitsPerPx > 0 ? Math.max(3.5, _targetMinPx() * unitsPerPx) : 3.5;
    const pipe = (d, deco) => `<path class="setup-pipe${extra}"${edgeAttr}
      d="${d}" />` + deco + (editing && edge
      ? `<path class="layout-pipe-hit" data-hit-edge="${edge}" d="${d}"
      stroke-width="${r2(hitW)}" aria-hidden="true" />`
      : "");
    if (a.x === b.x) {
      const upper = a.y < b.y ? a : b;
      const lower = a.y < b.y ? b : a;
      const x = a.x + 24;
      const yTop = upper.y + upper.h - SETUP_INSET;
      const yBot = lower.y + SETUP_INSET;
      return pipe(`M ${x} ${yTop}
        L ${x} ${yBot}`,
        pipeDeco(x, yTop, x, yBot, true, a === upper ? 1 : -1, invalid));
    }
    const f = anchor(a);
    const t = to(b);
    return pipe(`M ${f.x} ${f.y}
      C ${f.x + 40} ${f.y},
        ${t.x - 40} ${t.y}, ${t.x} ${t.y}`,
      pipeDeco(f.x, f.y, t.x, t.y, false, t.x > f.x ? 1 : -1, invalid));
  };
  const bufferBox = findPlace("buffer_tank");
  const houseBox = findPlace("upper_zone");
  // One shared flow serves every circuit: whatever regulates the supply —
  // the mixing valve when one exists, the raw tank when not — feeds BOTH
  // floors in parallel. Drawing the lower floor from the tank while a
  // valve throttled the upper one contradicted the model, which computes
  // one t_mix and delivers both circuits from it (issue #40).
  const supplyBox = valve ? findPlace("mixing_valve") : bufferBox;
  const supplyName = valve ? "valve" : "buffer";

  // The place each edge endpoint is drawn at. Two places fold: the
  // two-tank layout has no separate wood valve (its outlet probe is a slot
  // on the one 4-way device), and the lower floor's box carries the floor
  // loop. A place with no box drops its pipes rather than drawing them
  // into empty space -- `slab_shunt` has no box on any modelled layout.
  const byPlace = new Map();
  for (const b of boxes) if (b.place) byPlace.set(b.place, b);
  // An old coordinator's edge list can still name the removed wood-valve
  // place; anchor those pipes where the slot went, so a stale payload
  // degrades to the new drawing instead of dropping its wood chain.
  if (!byPlace.has("wood_valve")) {
    const home = byPlace.get(twoTank ? "mixing_valve" : "wood_tank");
    if (home) byPlace.set("wood_valve", home);
  }

  // The coil helix that used to mark the wood tank's wall is gone with the
  // silhouette vocabulary; the coil is carried by its own pipe, the wood
  // tank's disc and the words on the tank being preheated.
  const drawnEdges = editing
    ? ctx.edit.edges
    : Array.isArray(topo.edges)
      ? topo.edges
      : null;
  const pipe = (a, b, edge, cls) => parts.push(line(a, b, edge, cls));
  if (drawnEdges) {
    const rejected = new Set(
      editing && Array.isArray(ctx.edit.invalid)
        ? ctx.edit.invalid
        : []
    );
    const matched = editing && ctx.edit.match ? " layout-match" : "";
    for (const e of drawnEdges) {
      const edge = edgeKey(e);
      pipe(byPlace.get(e[0]), byPlace.get(e[1]), edge,
        rejected.has(edge) ? " invalid" : matched);
    }
    // The connection being dragged, from its box to the pointer.
    const drag = editing ? ctx.edit.drag : null;
    if (drag && drag.kind === "edge" && byPlace.has(drag.from)) {
      const src = byPlace.get(drag.from);
      parts.push(`<path class="layout-ghost"
        d="M ${src.x + colW / 2} ${src.y + src.h / 2}
        L ${drag.x} ${drag.y}" />`);
    }
  } else {
    pipe(findPlace("heat_pump"), bufferBox, "hp-buffer");
    if (twoTank) {
      // Both stores feed the same 4-way valve; there is no wood-side valve
      // and no path that pours the wood tank into the heat-pump tank.
      pipe(findPlace("wood_tank"), supplyBox, "wood-valve");
    } else {
      // Tank to tank: the wood-side blending valve stopped being a box of
      // its own in v4.0.0 (#40 feedback, item 3).
      pipe(findPlace("wood_tank"), bufferBox, "wood-buffer");
    }
    // A second, separate path out of the wood tank: mains water on its way
    // into the hot water tank, not heating water on its way to the house.
    // No other edge stands for it, so without this pipe the diagram shows a
    // hot water tank that the wood tank cannot reach.
    if (dhwCoil) {
      pipe(findPlace("wood_tank"), findPlace("dhw_tank"), "wood-dhw");
    }
    pipe(supplyBox, houseBox, `${supplyName}-upper`);
    if (valve) pipe(bufferBox, supplyBox, "buffer-valve");
    if (topo.two_zone) pipe(supplyBox, findPlace("lower_zone"),
      `${supplyName}-lower`);
    // Electric hot water: the pump heats the DHW tank on every layout
    // (#40 feedback, item 2) — stale payloads deserve the pipe too.
    if (topo.dhw) {
      if (topo.dhw_source === "combi") {
        pipe(bufferBox, findPlace("dhw_tank"), "buffer-dhw");
      } else {
        pipe(findPlace("heat_pump"), findPlace("dhw_tank"), "hp-dhw");
      }
    }
  }

  // A coil configured but not modelled is drawn where it physically is, dashed
  // and muted: not an edge (no `data-edge`, so the drawn topology the tests
  // and the editor read is still exactly the model's), and not while editing,
  // where only connections the editor can save are drawn.
  if (coilState === "off" && !editing) {
    pipe(findPlace("wood_tank"), findPlace("dhw_tank"), null, " coil-pipe off");
  }

  // The card's own control, drawn in the chip's border colour and on the
  // drawing's own 11-unit type tier. It is NOT the legend chip's size: the
  // drawing scales with its width, so its label renders 8.6 px at 375 and
  // 18.2 px at 1280 against the chip's 12-12.9 (the harmony study's C2).
  //
  // R10-CARD-VOICE made it a two-line button the card's full inner width:
  // "Configure" over the name of the options page it means, because that name
  // is the only part of the destination the card can honestly give (Home
  // Assistant has no route into an options step; `openHaLink` opens the
  // entry, whose own Configure starts the flow).
  //
  // The button is a control, so it owes the same pointer minimum every other
  // target on the page does (SC 2.5.8, D4-01). Its own height is 30 units --
  // 23.3 CSS px at a phone width -- so an invisible twin takes the pointer at
  // `_targetMinPx()`, exactly as the row hit rects and the editor's ports do.
  // The paint sits OVER the twin with `pointer-events: none`, so the twin is
  // what is clicked and `:hover` on it is what lights the button.
  const chip = (x, yTop, h, pageLines, attr, aria) => {
    const w = colW - 2 * SETUP_PAD;
    const hitH = unitsPerPx > 0
      ? Math.max(h, _targetMinPx() * unitsPerPx)
      : h;
    const hitY = yTop - (hitH - h) / 2;
    return `<rect class="setup-chip-hit" ${attr}
      tabindex="${ctx.picking ? "-1" : "0"}" role="button"
      aria-label="${esc(aria)}" x="${x}" y="${r2(hitY)}"
      width="${w}" height="${r2(hitH)}"
      rx="${SETUP_CARD_R - 1}"><title>${esc(aria)}</title></rect>
      <rect class="setup-chip" x="${x}" y="${r2(yTop)}" width="${w}"
        height="${h}" rx="${SETUP_CARD_R - 1}" />
      <text class="setup-chip-label" x="${x + SETUP_CHIP_PAD}"
        y="${r2(yTop + 13)}">${esc(L("setup.configure"))}</text>
      <text class="setup-chip-page" x="${x + SETUP_CHIP_PAD}"
        y="${r2(yTop + 25)}">${pageLines.map((t, i) =>
          `<tspan x="${x + SETUP_CHIP_PAD}" y="${r2(yTop + 25 + i * SETUP_CHIP_LINE)}">${esc(t)}</tspan>`
        ).join("")}</text>`;
  };

  for (const b of boxes) {
    const rows = [];
    // A text element per row, with one tspan per wrapped line: SVG text does
    // not wrap, so where a line ends is the drawing's to decide and
    // `fitSlotRow` has already measured it. The value keeps the FIRST line's
    // right end -- it is the reading, and a reading split across lines is not
    // one -- and the label takes what is left of that line and the whole
    // width of the next.
    let y = b.y + 20 + rowH;
    const rowHtml = (row, cls) => {
      const fit = row.fit;
      const title = L("setup.click_to_assign_title", { label: row.slot.label });
      const full = fit.shortened ? `${title} — ${fit.full}` : title;
      const lines = fit.lines.length ? fit.lines : [""];
      const out = [`<text class="${cls}" x="${b.x + SETUP_PAD}" y="${y}">` +
        lines.map((t, i) =>
          `<tspan x="${b.x + SETUP_PAD}" y="${y + i * rowH}">${esc(t)}</tspan>`
        ).join("") +
        `<tspan class="setup-value" x="${b.x + colW - SETUP_PAD}" y="${y}"
          text-anchor="end">${esc(fit.value)}</tspan></text>`];
      // A transparent rect over the row, not a handler on the text: text
      // is a thin target, and the gap between label and value would not
      // respond at all -- which reads as a diagram that is only sometimes
      // clickable.
      const hitBase = rowH * lines.length - 2;
      // SC 2.5.8's minimum is owed to every pointer, not only to touch
      // (D4-01): the floor used to sit behind `_coarsePointer()`, and the
      // coarse branch converted px to viewBox units with `SETUP_W / 280`
      // -- a render width nothing here uses, so un-gating it as it stood
      // would have drawn rows a multiple of their own pitch tall.
      // `height` counts viewBox units, and the conversion is `W /
      // drawnWidth`: the same scale `point(ev)` hit-tests with, which
      // makes the rendered height the floor itself. `drawnWidth` is 0
      // until the canvas has been laid out once; that render keeps the
      // authored height and `_refitCharts` re-renders it once the browser
      // has a width (the chart's #256 contract).
      const hitH = unitsPerPx > 0
        ? Math.max(hitBase, _targetMinPx() * unitsPerPx)
        : hitBase;

      const hitY = y - rowH + 5 - (hitH - hitBase) / 2;
      // While the picker is open it covers the diagram, and it follows the
      // svg in the markup: rows left in the Tab order would send focus down
      // through the covered diagram and back up into the picker (#1522).
      // -1, not `inert`: a click on another row still retargets the picker,
      // and closing it restores focus to a row by script.
      out.push(`<rect class="setup-hit" data-key="${esc(row.slot.key)}"
        tabindex="${ctx.picking ? "-1" : "0"}" role="button" aria-label="${esc(full)}"
        x="${b.x + 4}" y="${hitY}" width="${colW - 8}"
        height="${hitH}" rx="3">
        <title>${esc(full)}</title></rect>`);
      y += rowH * lines.length;
      return out.join("");
    };
    for (const ln of b.lead) {
      rows.push(`<text class="setup-slot extra lead" x="${b.x + SETUP_PAD}"
        y="${y}">${esc(ln)}</text>`);
      y += rowH;
    }
    for (const row of b.liveRows) rows.push(rowHtml(row, "setup-slot"));
    // The unset slots of this box, folded into ONE muted block
    // (R10-UX-SETUP): they used to render as "not configured" rows in the
    // same weight as the readings, which crowds the readings out of the
    // diagram drawn around them. The block says how many there are and opens
    // this box's rows in place, so nothing the diagram could do is off the
    // page; the way to Home Assistant's own options page for them is the
    // card's Configure button, below.
    if (b.unsetRows.length) {
      const n = b.unsetRows.length;
      const lines = b.foldLines;
      rows.push(`<text class="setup-slot folded" x="${b.x + SETUP_PAD}" y="${y}">` +
        lines.map((t, i) =>
          `<tspan x="${b.x + SETUP_PAD}" y="${y + i * rowH}">${esc(t)}</tspan>`
        ).join("") + `</text>`);
      // The block's line is a control, so it owes the same pointer minimum
      // the rows do: the text band is 17 units a line and the floor is more
      // than that on a narrow card, so the rect grows symmetrically about it.
      const foldBase = rowH * lines.length - 2;
      const foldH = unitsPerPx > 0
        ? Math.max(foldBase, _targetMinPx() * unitsPerPx)
        : foldBase;
      rows.push(`<rect class="setup-hit setup-fold-hit"
        data-fold="${esc(b.unsetRows.map((r) => r.slot.key).join(","))}"
        data-place="${esc(b.place || "")}"
        aria-expanded="${b.foldOpen ? "true" : "false"}"
        tabindex="${ctx.picking ? "-1" : "0"}" role="button"
        aria-label="${esc(L(
          b.foldOpen ? "setup.fold_hide" : "setup.fold_show",
          { n: b.unsetRows.length }
        ))}" x="${b.x + 4}" y="${r2(y - rowH + 5 - (foldH - foldBase) / 2)}"
        width="${colW - 8}" height="${r2(foldH)}" rx="3"></rect>`);
      y += rowH * lines.length;
    }
    for (const row of b.foldOpen ? b.unsetRows : []) {
      rows.push(rowHtml(row, "setup-slot empty"));
    }
    for (const ex of b.extra) {
      rows.push(`<text class="setup-slot extra" x="${b.x + SETUP_PAD}"
        y="${y}">${esc(ex)}</text>`);
      y += rowH;
    }
    // The card's foot: its Configure button, half a pad above the bottom
    // edge, naming the page the measuring pass resolved.
    rows.push(chip(b.x + SETUP_PAD, b.y + b.h - SETUP_PAD / 2 - b.cfgH, b.cfgH,
      b.cfgLines, `data-configure="${esc(b.place || "")}"`,
      L("setup.configure_page", { page: b.cfgPage })));
    // One port per edge midpoint, drawn only while editing: they are drag
    // handles for connections, and a diagram nobody is editing should not
    // sprout handles that do nothing.
    // Each port is two circles: the visible 5-unit dot, and a much larger
    // invisible twin that actually takes the pointer. Measured in a real
    // browser, the dot alone renders around two CSS pixels — a drag aimed
    // at its exact center landed on the box instead, and no fingertip
    // would ever fare better. The twin is painted after the dot so hit
    // testing prefers it, and carries the same data attributes so the
    // handler cannot tell them apart.
    const ports = editing
      ? [
          [b.x + colW / 2, b.y, "top"],
          [b.x + colW / 2, b.y + b.h, "bottom"],
          [b.x, b.y + b.h / 2, "left"],
          [b.x + colW, b.y + b.h / 2, "right"],
        ]
        .map(([px, py, side]) =>
          `<circle class="layout-port" data-place="${esc(b.place || "")}"
            data-port="${side}" cx="${px}" cy="${py}" r="5" />
          <circle class="layout-port-hit" data-place="${esc(b.place || "")}"
            data-port="${side}" cx="${px}" cy="${py}" r="16" />`)
        .join("")
      : "";
    // The place id rides on the box only while editing: outside the editor
    // nothing reads it, and a drawing that is byte-identical to the one
    // before this feature is the cheapest possible proof it changed nothing.
    // D4-s1-04: the box is also the pointer drag's keyboard twin here --
    // focusable, with an aria-label that names the two things a keydown on
    // it can do (LayoutEditor.onKeyDown moves it or starts/finishes a
    // connection), and a second label while this box is the pending end of
    // a keyboard-drawn connection so a screen-reader user is told, not left
    // to infer it from silence.
    const at = editing
      ? ` data-place="${esc(b.place || "")}" tabindex="0" role="button"` +
        ` aria-label="${esc(
          ctx.edit && ctx.edit.kbConnectFrom === b.place
            ? L("setup.box_connect_from_aria", { label: b.title })
            : L("setup.box_move_aria", { label: b.title })
        )}"`
      : "";
    // The card IS the carrier rect: one outline per box, in the product's
    // own surface, border and radius (`.setup-box` in the stylesheet). The
    // header rule under a title and the type disc on its corner are the
    // only decoration on it.
    const divider = shapeDivider(b.x, b.y, colW);
    // The type disc straddles the card's outer top corner, where no pipe
    // lands (pipes meet a card at its edge midpoints) and no text runs. It is
    // a picture of what the title already says, so it is hidden from the
    // accessibility tree. The wood tank's is the coil's spring while a coil
    // is configured in it, dimmed while that coil is not modelled.
    const type = b.place === "wood_tank" && coilState !== "none"
      ? "coil"
      : SETUP_EMITTER_TYPE[(topo.zone_emitters || {})[b.place]] ||
        SETUP_PLACE_TYPE[b.place];
    const badge = type
      ? `<g class="type-badge${type === "coil" && coilState === "off" ? " off" : ""}" data-type="${type}" aria-hidden="true"><circle class="badge-disc" cx="${b.x + colW - 2}" cy="${b.y + 2}" r="${SETUP_BADGE_R}" /><g transform="translate(${b.x + colW - 2} ${b.y + 2}) scale(0.92)">${SETUP_BADGE_GLYPH[type]}</g></g>`
      : "";
    // The box's accessible name carries what the disc draws -- its type,
    // and on the wood tank the coil's state -- so the disc can stay hidden
    // (H2). A <title> names the <g> (SVG-AAM) and is the disc's hover
    // explanation too.
    const typeKey = type === "coil" && coilState === "off" ? "coil_off" : type;
    const name = typeKey ? `${b.title}, ${L(`setup.type_${typeKey}`)}` : b.title;
    parts.push(`
      <g><title>${esc(name)}</title>
        <rect class="setup-box"${at} x="${b.x}" y="${b.y}" width="${colW}"
          height="${b.h}" rx="${SETUP_CARD_R}" />
        <path class="${divider.cls}" d="${divider.d}" />
        ${badge}
        <text class="setup-title" x="${b.x + SETUP_PAD}"
          y="${b.y + 17}">${esc(b.title)}</text>
        ${rows.join("")}${ports}
      </g>`);
  }

  // role="group", not "img": the assignment hit targets inside are
  // focusable buttons, and "img" would flatten them out of the
  // accessibility tree.
  const out = `<svg class="setup-svg${editing ? " editing" : ""}" viewBox="0 0 ${W} ${H}"
    xmlns="http://www.w3.org/2000/svg" role="group"
    aria-label="${esc(L("setup.svg_aria"))}">${parts.join("")}</svg>`;
  return { html: out, boxes: boxesOut };
}


// ---- The token layer (R9-UI-3, #1791) -------------------------------------
// The card's colours, spacing, radii and type scale as custom properties with
// an `--hpo-` prefix, declared on :host by `cardStyleBlock(darkMode)` and read
// everywhere else in the stylesheet as `var(--hpo-x, <literal>)`: ONE var()
// level deep, with this theme's own literal as the fallback, which is the
// depth tests/card.mjs resolves. The tokens that stand for a Home Assistant
// theme variable are declared as that variable with the same literal, so a
// theme still wins and an unthemed card falls back to one value per role
// instead of the three dividers and two greys the literals had drifted to.
// Light and dark are chosen in JS from `hass.themes.darkMode` for the reason
// the D4-s1-01 colours below are (a profile switch, not the OS scheme).
// Values are the design of record's (DESIGN.md section 3, archived on the
// round-9 alt tag, the status pairs from ux/DESIGN-UX.md); tests/card.mjs measures
// the text, pill and tile pairs on these literals, and tests/card_browser.mjs's
// P9 grid what Chromium paints. Each entry holds its light and dark literal,
// plus the Home Assistant variable it stands for where there is one. The stylesheet is written with the LIGHT literal as
// every fallback, so the source reads as plain CSS; `themeFallbacks` swaps
// each `var(--hpo-x, <light>)` for the dark literal when the card is dark.
const CARD_TOKENS = {
  "--hpo-primary": { ha: "--primary-color", light: "#03a9f4", dark: "#03a9f4" },
  "--hpo-on-primary": { ha: "--text-primary-color", light: "#ffffff", dark: "#ffffff" },
  "--hpo-text": { ha: "--primary-text-color", light: "#212121", dark: "#e1e1e1" },
  "--hpo-text-2": { ha: "--secondary-text-color", light: "#727272", dark: "#9b9b9b" },
  "--hpo-surface": { ha: "--card-background-color", light: "#ffffff", dark: "#1c1c1c" },
  "--hpo-divider": { ha: "--divider-color", light: "#e0e0e0", dark: "#3a3a3a" },
  "--hpo-surface-2": { light: "#f7f9fb", dark: "#242a30" },
  // The text that sits ON --hpo-surface-2. The surface is a literal picked
  // by hass.themes.darkMode, and Home Assistant reports darkMode false for
  // any theme without a dark mode, community dark themes included; text
  // taken from that theme's --primary-text-color would then be light on
  // the light surface (1.24:1, R9-UI-3 review). So the tiles, the headline
  // stats and the idle pill take their text from the same literal source
  // as their surface: one pair, one switch.
  "--hpo-ink": { light: "#212121", dark: "#e1e1e1" },
  "--hpo-ink-2": { light: "#727272", dark: "#9b9b9b" },
  "--hpo-accent": { light: "#026aa8", dark: "#4fb3f0" },
  "--hpo-heat": { light: "#d2601f", dark: "#d2601f" },
  "--hpo-ok": { light: "#1c7350", dark: "#1fad6b" },
  "--hpo-ok-bg": { light: "#e8f1ed", dark: "#1c3027" },
  "--hpo-warn": { light: "#8a5a00", dark: "#e3b25a" },
  "--hpo-warn-bg": { light: "#fbf1de", dark: "#352c1a" },
  "--hpo-crit": { light: "#b3261e", dark: "#f28b82" },
  "--hpo-crit-bg": { light: "#fbe9e7", dark: "#3b2322" },
  // A filled error control under white text (an armed Clear or Save): the
  // fill is the surface, so one literal serves both themes, 6.54:1 for
  // white; --hpo-crit's dark literal is a text colour, 2.39:1 under white.
  "--hpo-crit-fill": { light: "#b3261e", dark: "#b3261e" },
};
// The chart (R9-UI-4): each panel's surface, from the same darkMode switch
// as the series colours drawn on it, and one token per series from
// SERIES_DEFS' light and dark colours.
CARD_TOKENS["--hpo-plot"] = { light: "#ffffff", dark: "#1c1c1c" };
for (const d of SERIES_DEFS) {
  CARD_TOKENS[`--hpo-series-${d.key}`] = { light: d.color, dark: d.colorDark || d.color };
}

/** What a series is painted with: its token, falling back to the light colour. */
function seriesPaint(def) {
  return `var(--hpo-series-${def.key}, ${def.color})`;
}
// The scale tokens, the same in both themes. `--hpo-text-base` is the body
// size the dialog's own floor fixes (DIALOG_FONT_PX_MIN, R10-CARD-VOICE H1).
const CARD_SCALE_TOKENS = {
  "--hpo-space-1": "4px", "--hpo-space-2": "8px", "--hpo-space-3": "12px",
  "--hpo-space-4": "16px", "--hpo-space-5": "24px",
  "--hpo-radius-s": "6px", "--hpo-radius-m": "12px", "--hpo-radius-pill": "999px",
  "--hpo-text-xs": "12px", "--hpo-text-sm": "13px", "--hpo-text-base": "14px",
  "--hpo-text-md": "15px", "--hpo-text-lg": "18px",
  "--hpo-type-scale": "1",
};
// The type and spacing steps the expanded dialog redefines on itself: each
// step times `--hpo-type-scale`, which `ExpandedDialog.scaleFont` writes as
// the dialog's font size over DIALOG_FONT_PX_MIN. At that floor -- every
// dialog up to about 1333 px wide -- the steps are the scale's own; wider,
// the dialog's chrome grows with its chart as the em sizing it replaced did.
const DIALOG_SCALED_TOKENS = ["--hpo-space-1", "--hpo-space-2", "--hpo-space-3",
  "--hpo-space-4", "--hpo-space-5", "--hpo-text-xs", "--hpo-text-sm",
  "--hpo-text-base", "--hpo-text-md", "--hpo-text-lg"];

/** The :host block declaring every token for one theme. */
function tokenDeclarations(darkMode) {
  const lines = Object.entries(CARD_TOKENS).map(([name, t]) => {
    const lit = darkMode ? t.dark : t.light;
    return `        ${name}: ${t.ha ? `var(${t.ha}, ${lit})` : lit};`;
  });
  for (const [name, v] of Object.entries(CARD_SCALE_TOKENS)) {
    lines.push(`        ${name}: ${v};`);
  }
  return `\n      :host {\n${lines.join("\n")}\n      }`;
}

/** `css` with every colour token's fallback set to `darkMode`'s literal. */
function themeFallbacks(css, darkMode) {
  if (!darkMode) return css;
  return css.replace(/var\((--hpo-[\w-]+), ([^)]+)\)/g, (m, name) =>
    CARD_TOKENS[name] ? `var(${name}, ${CARD_TOKENS[name].dark})` : m);
}

// The card's whole stylesheet, as one top-level function (#95): a
// self-contained string with no instance state, moved out of the class
// so the largest pure member of a 7,900-line god class is a visible
// seam instead of one method among one hundred and eighty.
function cardStyleBlock(darkMode) {
  /* #936 (D4-03): SC 2.5.8's 24 px target minimum is owed to every pointer,
     not only to touch -- under a mouse this floor used to be emitted solely
     inside @media (pointer: coarse), so the zoom pair laid out at 20.22 px
     with 22.22 px between centres, undersized and unrescued by the spacing
     exception. Emitted once, unconditionally: this floor is the
     every-pointer minimum. R5-D4-03 (#1320): the card's 44 px touch EXTRA
     (what _targetMinPx() gives SVG-drawn targets) reached only the
     SVG-drawn geometry, so the HTML surface kept the 24 px minimum under
     every pointer and 728 of the finding's coarse-arm targets sat under the
     44 px a finger wants. The floor below is now keyed on the SAME
     predicate _targetMinPx() is -- _coarsePointer() -- rather than on a CSS
     @media (pointer: coarse): the card already has one notion of "coarse",
     and a second one (the media query) can disagree with it, which is
     exactly the divergence the finding measured (under the harness's coarse
     emulation the JS predicate reads true while the media query does not
     match at all). The every-pointer 24 px minimum is untouched, and the
     mouse arm's geometry does not move: only the coarse arm's pixel value
     changes, so the emitted stylesheet is byte-for-byte the same text under
     a mouse as it was before this finding.
     D4-02 (#262) still applies beneath it: legend chips in dialog.expanded
     beat this block's .chip padding via (0,2,0) specificity; at the
     dialog's 12 px font floor 0.32em vertical padding + normal line-height
     lands at 23 px while min-height never engages on inline-flex buttons
     without an explicit line-height. */
  // The HTML target surface's selector list, and the rule set it floors,
  // as ONE template: the floor is parameterised by pixel value so the HTML
  // surface and the SVG-drawn geometry cannot drift apart. 24 px is the
  // every-pointer minimum (WCAG 2.2 SC 2.5.8); 44 px is the coarse-pointer
  // touch EXTRA (SC 2.5.5 AAA / platform HIG) that _targetMinPx() already
  // gives the drawn lane and slot rects. R5-D4-03 (#1320): the HTML floor
  // now picks between them with the SAME predicate _targetMinPx() uses --
  // _coarsePointer() -- re-read on every render, so a pointer change lands
  // with the next hass update the way the drawn geometry's own floor does.
  // A control added to this surface joins the selector list below; the
  // comments on the last two groups say why each joined (#1269 the advisor
  // rows, round-5 D4-02 #1220 the picker's own field and list).
  const targetFloorPx = _coarsePointer() ? TARGET_MIN_PX_COARSE : TARGET_MIN_PX;
  const htmlTargetFloor = `
        .expand, .close, .viewctl button, .chip, .dlg-tab,
        .layout-bar button, .whatif button, .whatif input[type="time"],
        .whatif .wi-win-days, .whatif .wi-viewreset, .sp-actions button,
        /* The advisor page's ranked rows (#1269), the same HTML-button
           surface as the picker's controls: the same floor. */
        .fact-row, .fact-act,
        .hl-stat.hl-score,
        /* The headline score pill (#1388, R6-D4-01) joins the floor: it is a
           control -- role="button", tabindex="0" and a click handler open the
           score breakdown -- but the R5-D4-02 padding rule alone reaches 25 px
           under a fine pointer and never the 44 px coarse floor, so under
           touch it was the one control on the surface below the floor. */
        /* The picker's own field and list, the same surface as the
           .sp-actions buttons they sit above: without this the text field
           laid out 23.19 px tall on a 375-768 px card, 0.81 px under the
           floor (round-5 D4-02, #1220). */
        .sp-filter, .sp-select,
        .slot-menu button,
        .away-strip label, .away-strip input[type="checkbox"],
        .away-strip input[type="datetime-local"] {
          min-height: ${targetFloorPx}px;
          min-width: ${targetFloorPx}px;
          box-sizing: border-box;
        }
        .whatif input[type="range"] {
          min-height: ${targetFloorPx}px;
        }
        .chip, dialog.expanded .chip {
          padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px);
          line-height: 1.25;
        }
        /* R9-UI-3: the card's own chips are compact pills -- 28 px drawn,
           the floor above still the hit target -- in the token type scale. */
        ha-card .chip {
          padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); min-height: ${Math.max(28, targetFloorPx)}px;
          border-radius: var(--hpo-radius-pill, 999px);
          font-size: var(--hpo-text-sm, 13px); white-space: nowrap; flex: 0 0 auto;
        }
        ha-card .chip .dot { width: 8px; height: 8px; }
        .dlg-tab { padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); }
        .whatif button { padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px); }
        .whatif .wi-remove {
          min-width: ${targetFloorPx}px;
          padding: 0 var(--hpo-space-2, 8px);
        }
        .viewctl button {
          width: auto; height: auto;
          min-width: ${targetFloorPx}px; min-height: ${targetFloorPx}px;
        }`;
  return themeFallbacks(`
    <style>${tokenDeclarations(darkMode)}
      ha-card { padding: var(--hpo-space-3, 12px) var(--hpo-space-3, 12px) var(--hpo-space-2, 8px) var(--hpo-space-3, 12px); }
      ha-card.clickable { cursor: pointer; }
      .header {
        font-size: var(--hpo-text-lg, 18px); font-weight: 500; padding: var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px);
        color: var(--hpo-text, #212121);
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);
      }
      /* R9-UI-3: the mark, the title and the status pill share one wrapping
         line that takes the free width, so the expand button keeps the
         right edge whether or not a pill is drawn, and on a phone a long
         title pushes the pill under itself rather than off the card. */
      .header .head-main {
        flex: 1 1 auto; min-width: 0; display: flex; flex-wrap: wrap;
        align-items: center; gap: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px);
      }
      .header .title {
        min-width: 0; font-size: var(--hpo-text-lg, 18px); font-weight: 600;
      }
      .hpo-mark { width: 28px; height: 28px; flex: 0 0 auto; display: block; }
      .hpo-mark .mark-pool { fill: var(--hpo-heat, #d2601f); }
      .hpo-mark .mark-line {
        fill: none; stroke: var(--hpo-accent, #026aa8); stroke-width: 3.6;
        stroke-linecap: round; stroke-linejoin: round;
      }
      /* The status pill: always a word as well as a colour, each pair one of
         the design of record's measured status pairs. */
      .status-pill {
        display: inline-flex; align-items: center; gap: var(--hpo-space-1, 4px); flex: 0 0 auto;
        font-size: var(--hpo-text-xs, 12px); font-weight: 500; line-height: 1.4;
        padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); border-radius: var(--hpo-radius-pill, 999px);
        white-space: nowrap;
      }
      .status-pill::before {
        content: ""; width: 7px; height: 7px; border-radius: 50%;
        background: currentColor; flex: 0 0 auto;
      }
      .status-pill.tone-ok {
        color: var(--hpo-ok, #1c7350); background: var(--hpo-ok-bg, #e8f1ed);
      }
      .status-pill.tone-idle {
        color: var(--hpo-ink-2, #727272);
        background: var(--hpo-surface-2, #f7f9fb);
      }
      .status-pill.tone-warn {
        color: var(--hpo-warn, #8a5a00); background: var(--hpo-warn-bg, #fbf1de);
      }
      .status-pill.tone-crit {
        color: var(--hpo-crit, #b3261e); background: var(--hpo-crit-bg, #fbe9e7);
      }
      .status-pill.tone-accent {
        color: var(--hpo-accent, #026aa8);
        background: var(--hpo-surface-2, #f7f9fb);
      }
      /* The four figure tiles (D2b): one style for all of them, two across
         at every width, as the mockup draws them. Four across was keyed to
         the viewport, so a narrow dashboard column on a wide window broke
         a price unit mid-word. A value wraps only between words, and a word
         wider than its tile still breaks rather than clips: a tile is never
         a scroll container. */
      .tiles {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: var(--hpo-space-2, 8px); padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px);
      }
      /* A surface-2 block re-points the text tokens at the ink literals, so
         every descendant that reads --hpo-text or --hpo-text-2 is paired
         with the surface it sits on, whatever the HA theme's own text. The
         one rule that puts a text block on --hpo-surface-2: a block given
         the surface anywhere else drew the theme's text on it, which is how
         the Health and Advisor rows read 1.24:1 under a dark theme HA
         reports as darkMode false (906fee95e, R10-HOTFIX-CARD-HEALTH-TEXT). */
      .tile, .hl-stat, .hl-narrative, .health-row, .fact-inbox-row {
        --hpo-text: var(--hpo-ink, #212121);
        --hpo-text-2: var(--hpo-ink-2, #727272);
        color: var(--hpo-text, #212121);
        background: var(--hpo-surface-2, #f7f9fb);
      }
      .tile, .hl-stat, .hl-narrative {
        border-radius: var(--hpo-radius-m, 12px);
        padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px); min-width: 0;
      }
      /* D4-s3-02: a cell's label, value and caveat sit on the row tracks
         of the grid it is in, so the values of one row share a line however
         differently their labels wrap. */
      .tile, .hl-stat {
        display: grid; grid-template-rows: subgrid; row-gap: 0;
        align-content: start;
      }
      .tile { grid-row: span 2; }
      .hl-stat { grid-row: span 3; }
      .tile-k {
        display: block; font-size: var(--hpo-text-xs, 12px);
        color: var(--hpo-text-2, #727272);
      }
      .tile-v {
        display: block; margin-top: var(--hpo-space-1, 4px); font-size: var(--hpo-text-lg, 18px);
        font-weight: 600; font-variant-numeric: tabular-nums;
        color: var(--hpo-text, #212121); overflow-wrap: break-word;
      }
      .tile.accent .tile-v .tile-n { color: var(--hpo-accent, #026aa8); }
      .tile-u {
        margin-left: var(--hpo-space-1, 4px); font-size: var(--hpo-text-xs, 12px); font-weight: 500;
        color: var(--hpo-text-2, #727272);
      }
      .expand, .close {
        flex: 0 0 auto; display: inline-flex; align-items: center;
        justify-content: center; background: transparent; border: none;
        padding: var(--hpo-space-1, 4px); margin: calc(-1 * var(--hpo-space-1, 4px)); border-radius: 50%; cursor: pointer;
        color: var(--hpo-text-2, #727272); font: inherit;
      }
      .expand:hover, .close:hover { color: var(--hpo-text, #212121); }
      .expand:focus-visible, .close:focus-visible,
      .chip:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4); outline-offset: 2px;
      }
      /* The SVG's keyboard-reachable parts: slot targets and lanes. The
         ring is drawn on the slot-hit rect, the one that actually takes
         focus, so it shows the target's real extent, not the ink's
         (D4-02). */
      .slot-hit:focus-visible, .lane:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4); outline-offset: 1px;
      }
      /* The setup rows ring themselves with their own stroke rather than
         an outline. An outline on an SVG rect is painted around the
         element's box in the viewport, where the row's neighbours and the
         diagram's edges cut it: the reporter saw a ring with only its top
         and left sides left. A stroke is part of the drawing, so all four
         sides are visible, and the rect is inset far enough to keep them
         so: it starts 4 units inside the box, which is 2 clear of the
         contour at x+2, and is 2 units shorter than the 17-unit row
         pitch, which leaves 1 unit of air above and below. At
         stroke-width 2, centred on the path, the ring needs exactly 1 of
         those units on each side and touches nothing.
         It is a :focus-visible rule, not :focus, so a mouse click leaves
         no ring behind while a keyboard user keeps one. */
      .setup-hit:focus-visible {
        outline: none;
        fill: var(--hpo-primary, #03a9f4); fill-opacity: 0.12;
        stroke: var(--hpo-primary, #03a9f4); stroke-width: 2;
      }
      .headline {
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px);
        padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px);
      }
      /* The savings and score stay (CLAUDE.md: never delete working
         functionality merely to fit), drawn in the tile style above. */
      .hl-stats {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: var(--hpo-space-2, 8px);
      }
      .hl-label {
        display: block; font-size: var(--hpo-text-xs, 12px);
        color: var(--hpo-text-2, #727272);
      }
      .hl-value {
        display: block; margin-top: var(--hpo-space-1, 4px); font-size: var(--hpo-text-md, 15px);
        font-weight: 600; font-variant-numeric: tabular-nums;
        color: var(--hpo-text, #212121); overflow-wrap: break-word;
      }
      /* D4-06: the always-visible form of the baseline qualifier that used
         to live only in the hover title. Kept small and muted so it reads
         as a footnote, not a second value competing with the number. */
      .hl-caveat {
        display: block; font-size: var(--hpo-text-sm, 13px); font-weight: 400;
        color: var(--hpo-text-2, #727272);
      }
      /* R9-UX-8: the narrative is one surface-2 panel of rows (label left,
         kWh over cost right), not italic prose. Columns auto-fit, never more
         than two: one on a phone, two once the card is about 720 px wide.
         A media query would read the viewport, not the card's own column
         on a desktop dashboard. */
      .hl-narrative {
        list-style: none; margin: var(--hpo-space-1, 4px) 0 0; font-size: var(--hpo-text-sm, 13px);
        display: grid; gap: var(--hpo-space-2, 8px) var(--hpo-space-5, 24px);
        grid-template-columns: repeat(auto-fit,
          minmax(max(min(100%, 348px), calc(50% - 13px)), 1fr));
      }
      /* R10-CARD-COLLAPSE: a fold is a full-width header button (title
         left, its one-line summary right) over a body drawn only
         while open. Transparent on the card's own surface, so it reads as a
         row of the headline, not a second tile. */
      .hl-fold { display: flex; flex-direction: column; min-width: 0; }
      /* A rule under the last fold closes the headline off from the chart. */
      .hl-fold:last-child { border-bottom: 1px solid var(--hpo-divider, #e0e0e0); }
      .hl-fold-head {
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);
        width: 100%; min-height: ${Math.max(32, targetFloorPx)}px; margin: 0;
        box-sizing: border-box;
        padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
        background: none; border: 0; border-top: 1px solid var(--hpo-divider, #e0e0e0);
        color: var(--hpo-text, #212121); font: inherit;
        font-size: var(--hpo-text-sm, 13px); text-align: left; cursor: pointer;
      }
      .hl-fold-head:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4); outline-offset: -2px;
        border-radius: 4px;
      }
      .hl-fold-chev {
        flex: none; width: 6px; height: 6px; margin: 0 var(--hpo-space-1, 4px);
        border-right: 2px solid var(--hpo-text-2, #727272);
        border-bottom: 2px solid var(--hpo-text-2, #727272);
        transform: rotate(-45deg); transition: transform 0.15s;
      }
      .hl-fold.unfolded .hl-fold-chev { transform: rotate(45deg); }
      .hl-fold-title { flex: none; font-weight: 600; }
      /* Wraps rather than ellipsises: a clipped summary would hide the very
         line the folded section is reduced to (the P9 grid's clip rule). */
      .hl-fold-sum {
        flex: 1; min-width: 0; text-align: right; overflow-wrap: anywhere;
        color: var(--hpo-text-2, #727272); font-variant-numeric: tabular-nums;
      }
      .nl {
        display: grid; grid-template-columns: minmax(0, 1fr) auto;
        column-gap: var(--hpo-space-3, 12px); align-items: baseline;
        line-height: 1.35; overflow-wrap: anywhere;
      }
      .nl-status { color: var(--hpo-text-2, #727272); }
      /* nowrap is what keeps "1.22 SEK" whole: only the label wraps. */
      .nl-num {
        display: flex; flex-direction: column; align-items: flex-end;
        white-space: nowrap; font-variant-numeric: tabular-nums;
      }
      .nl-kwh { font-weight: 600; }
      .nl-cost, .nl-status .nl-kwh {
        font-size: var(--hpo-text-xs, 12px); font-weight: 400;
        color: var(--hpo-text-2, #727272);
      }
      /* R5-D4-02 (#1319): the score is a control (role="button" and tabindex
         arrive after render) and must clear the 24 px target floor. It used
         to grow an invisible hit box with padding and an equal negative
         margin; as a tile (R9-UI-3) its own padding is the target, and
         htmlTargetFloor's 44 px coarse minimum still applies on top. */
      .hl-stat.hl-score { cursor: pointer; }
      /* Click-opened score breakdown (#2): one row per sub-score. */
      .score-breakdown {
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px);
        padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); margin-top: var(--hpo-space-1, 4px);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 6px;
      }
      .sb-row { display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px); }
      .sb-head {
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px); font-size: var(--hpo-text-sm, 13px);
      }
      .sb-name { font-weight: 600; color: var(--hpo-text, #212121); }
      .sb-bar {
        flex: 1; height: 4px; border-radius: 2px;
        background: var(--hpo-divider, #e0e0e0);
        overflow: hidden; display: inline-block;
      }
      .sb-fill {
        display: block; height: 100%;
        background: var(--hpo-primary, #03a9f4);
      }
      .sb-val { font-weight: 600; color: var(--hpo-text, #212121); }
      .sb-na {
        font-weight: 400; color: var(--hpo-text-2, #727272);
        font-style: italic;
      }
      .sb-text { font-size: var(--hpo-text-xs, 12px); color: var(--hpo-text-2, #727272); }
      .legend {
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px); padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px);
      }
      .legend-chips { display: flex; flex-wrap: wrap; gap: var(--hpo-space-1, 4px); }
      /* One rule, two surfaces: the legend's own chips and the layout bar's
         buttons are the same control, so the bar cannot drift into an
         unstyled set of boxes beside them (R10-UX-SETUP). */
      .chip, .layout-bar button {
        display: inline-flex; align-items: center; gap: var(--hpo-space-1, 4px);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 14px; padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); cursor: pointer;
        font-size: var(--hpo-text-sm, 13px); user-select: none; background: transparent;
        color: var(--hpo-text, #212121); font-family: inherit;
      }
      .chip .dot {
        width: 10px; height: 10px; border-radius: 50%;
        display: inline-block; flex: 0 0 auto;
      }
      .chip.off {
        color: var(--hpo-text, #212121);
        background: var(--hpo-surface, #ffffff);
        text-decoration: line-through;
      }
      /* #822: this chip used to be cursor: not-allowed; opacity: 0.3, which
         was wrong twice. The opacity put the label at 1.90:1 in the light
         theme and 2.36:1 in dark, against a 4.5:1 floor -- the same defect
         #261 fixed on .chip.off, and fixed there by expressing the state
         with a colour and a line rather than with opacity. And the cursor
         claimed the chip was inert while a click on it toggles
         this.hidden[key] and persists, exactly like every other chip: all
         seven chips are the card's only tab stops.
         So the state is carried by the DOT, which is a graphic and answers to
         WCAG 1.4.11's 3:1, and by italics -- never by fading the text. */
      .chip.nodata {
        font-style: italic;
        border-style: dashed;
      }
      .chip.nodata .dot { opacity: 0.35; }
      /* The sentence a chip's title attribute used to be the only home for,
         set as a footnote under the chips (R9-UI-3) with a dashed swatch,
         since what it explains is a dashed line. Secondary text now that
         the token layer gives it a 4.5:1 literal fallback in both themes:
         the #888 the card used to fall back to measured 3.54:1 on white. */
      .legend-note {
        margin: 0 var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
        font-size: var(--hpo-text-xs, 12px); line-height: 1.35;
        color: var(--hpo-text-2, #727272);
      }
      .legend-note::before {
        content: ""; display: inline-block; width: 18px; margin-right: var(--hpo-space-1, 4px);
        vertical-align: middle; border-top: 1.5px dashed currentColor;
      }
      .chartwrap { position: relative; width: 100%; }
      /* Overlaid on the chart so the row costs no layout height -- the
         expanded dialog's height budget is already the tight one. Kept out of
         the top-right corner, which the solar axis uses. */
      .viewctl {
        position: absolute; top: 4px; left: 50%; transform: translateX(-50%);
        display: flex; gap: var(--hpo-space-1, 4px); z-index: 4;
        opacity: 0;${
          /* The fade is the card's only animation, and it is decorative:
             reduced-motion users get an instant show/hide instead. Checked
             here because the style block is rebuilt per render, with the
             media query below as the live fallback between renders. */
          _reducedMotion() ? "" : " transition: opacity 120ms ease-in-out;"
        }
      }
      @media (prefers-reduced-motion: reduce) {
        .viewctl { transition: none; }
      }
      .chartwrap:hover .viewctl,
      .viewctl:focus-within { opacity: 1; }
      /* No hover on touch, so the controls have to be permanently visible
         there: they are the only way to zoom without a trackpad. */
      @media (hover: none) {
        .viewctl { opacity: 1; }
      }
      .viewctl button {
        width: 1.7em; height: 1.7em; padding: 0; line-height: 1;
        font: inherit; font-size: var(--hpo-text-sm, 13px); cursor: pointer;
        border: 1px solid var(--hpo-divider, #e0e0e0); border-radius: 0.35em;
        background: var(--hpo-surface, #ffffff);
        color: var(--hpo-text, #212121);
      }
      .viewctl button:disabled { opacity: 0.4; cursor: default; }
      .chartwrap.pannable svg { cursor: grab; }
      svg { width: 100%; height: auto; display: block; }
      /* Only the chart claims raw touch input — a horizontal drag on it is
         a pan, not a scroll. Claiming it on every svg also swallowed touch
         on the setup diagram, where nothing consumes the gesture outside
         the editor: on a phone the diagram fills the dialog, so a finger
         landing on it could not scroll the page at all, which read as a
         setup page that cannot be seen (#40 feedback, item 1). The editor
         re-claims the diagram while a drag must move a box, below. */
      .chartwrap svg { touch-action: none; }
      .empty {
        padding: var(--hpo-space-5, 24px) var(--hpo-space-3, 12px); text-align: center;
        color: var(--hpo-text-2, #727272); line-height: 1.5em;
        /* D4-04 (#259): the diagnostic names entity ids, and a 45-character
           monospace id is wider than a phone tile. Without this it painted
           up to 47 px outside the card box and gave the document 40 px of
           horizontal scroll -- in the no-plan state, the one the dashboard
           card picker previews to someone who has configured nothing yet.
           "anywhere", not "break-word": only anywhere also shrinks the
           min-content width, which is what the h-scroll came from. */
        overflow-wrap: anywhere;
      }
      .empty code { color: var(--hpo-text, #212121); }
      .tooltip {
        position: absolute; pointer-events: none; z-index: 5;
        background: var(--hpo-surface, #ffffff);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 6px; padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); font-size: var(--hpo-text-xs, 12px);
        color: var(--hpo-text, #212121);
        box-shadow: 0 2px 6px rgba(0,0,0,0.2); white-space: nowrap;
      }
      /* The value rows keep the tooltip's nowrap: "House temperature:
         22 °C" broken across two lines is worse than a wider box, and these
         rows are short by construction.

         The prose blocks below must NOT. tt-shared carried a
         max-width of 180px that could never do anything, because it
         inherited white-space: nowrap from .tooltip and never overrode
         it: a ~110-character sentence rendered as one unbroken ~500 px line
         inside a box told to be 180 px wide, and spilled out of it and over
         whatever sat beside the chart. tt-reason is prose too and had no
         width bound at all. Both now wrap, and both carry a width. */
      .tooltip .tt-row { display: flex; align-items: center; gap: var(--hpo-space-1, 4px); }
      .tooltip .tt-time { font-weight: 600; margin-bottom: var(--hpo-space-1, 4px); }
      .tooltip .tt-shared {
        margin-top: var(--hpo-space-1, 4px);
        font-size: var(--hpo-text-xs, 12px);
        font-style: italic;
        color: var(--hpo-text-2, #727272);
        white-space: normal;
        /* At the 12 px floor (D4-s3-03) the shared-step sentence took a
           fourth line at 220 px in Swedish; 260 px is the tt-why bound. */
        max-width: 260px;
      }
      .tooltip .tt-reason {
        margin-top: var(--hpo-space-1, 4px); padding-top: var(--hpo-space-1, 4px); font-style: italic;
        border-top: 1px solid var(--hpo-divider, #e0e0e0);
        color: var(--hpo-text-2, #727272);
        white-space: normal;
        max-width: 220px;
      }
      /* R9-UX-1: why an idle step is idle. Prose, so it wraps like
         tt-reason. It comes last in the box, and on a chart too short for
         all of it fitWhy drops its last lines rather than letting the box
         run out of the chart or clipping text. */
      .tooltip .tt-why {
        margin-top: var(--hpo-space-1, 4px); padding-top: var(--hpo-space-1, 4px);
        border-top: 1px solid var(--hpo-divider, #e0e0e0);
        color: var(--hpo-text-2, #727272);
        white-space: normal;
        max-width: 260px;
      }
      .tooltip .tt-why .why-head { color: var(--hpo-text, #212121); }
      .tooltip .tt-why ul { margin: var(--hpo-space-1, 4px) 0; padding-left: var(--hpo-space-4, 16px); }
      .tooltip .dot {
        width: 8px; height: 8px; border-radius: 50%; display: inline-block;
      }

      /* Expanded view.

         The width used to be min(96vw, calc((100vh - 168px) * RATIO)), where
         168px was a hardcoded guess at how tall the chrome around the chart
         would be. That guess was made when the dialog was a header, a legend
         and a chart; it never grew with the override banner, the delta row,
         the third button, the status line or the Temperatures section. Once
         the real chrome passed the budget the content ran past the dialog's
         painted background instead of being contained -- 449px past it at
         1400x700, measured.

         Worse than a stale number, it was a feedback loop: a shorter viewport
         made the dialog *wider*, and _scaleDialogFont derives the font every
         piece of chrome is sized from off the measured width, so the chrome
         grew in the same direction as the overflow.

         So the height budget is gone. The dialog is a flex column bounded by
         the viewport; the header and legend keep their natural height and
         everything below them scrolls. The width is still tied to viewport
         height, but only to keep the chart a sensible size -- nothing depends
         on guessing the chrome, and being wrong now costs a scrollbar rather
         than spilled content.

         The chart keeps its exact aspect ratio deliberately. It is drawn with
         preserveAspectRatio="none", so constraining its height instead would
         stretch every axis label horizontally. */
      dialog.expanded {
${DIALOG_SCALED_TOKENS.map((name) =>
    `        ${name}: calc(${CARD_SCALE_TOKENS[name]} * var(--hpo-type-scale, 1));`).join("\n")}
        box-sizing: border-box;
        width: min(96vw, calc(78vh * ${VIEW_RATIO}), 1700px);
        max-width: 96vw;
        /* vh is the *large* viewport: on a phone it includes the strip behind
           a retracted URL bar, so a dialog sized in vh can sit partly under
           browser chrome. dvh tracks what is actually visible. The vh line is
           the fallback for engines without dvh, and is no worse than the
           unbounded height this replaced. */
        max-height: 92vh;
        max-height: 92dvh;
        display: flex;
        flex-direction: column;
        border: none; border-radius: 12px; padding: var(--hpo-space-4, 16px);
        background: var(--hpo-surface, #ffffff);
        color: var(--hpo-text, #212121);
        box-shadow: 0 8px 32px rgba(0,0,0,0.35);
        overflow: hidden;
      }
      .dlg-body {
        flex: 1 1 auto;
        min-height: 0;
        overflow-y: auto;
        /* R7-D4-01 (#1454): a width:100% table whose min-content width
           exceeds this box overflows it, and hidden put that overflow
           outside every gesture -- the savings table's right-aligned percent
           column was the instance, painted where no scroll could reach it.
           auto reaches it instead, and costs nothing at a width where
           nothing overflows. */
        overflow-x: auto;
        /* Room for the scrollbar so it never lands on top of the chart. */
        scrollbar-gutter: stable;
      }
      dialog.expanded::backdrop {
        background: rgba(0, 0, 0, 0.55);
      }
      .dlg-head {
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);
        font-size: var(--hpo-text-lg, 18px); font-weight: 500; padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px);
      }
      .dlg-head .title { flex: 1 1 auto; min-width: 0; }
      dialog.expanded .dlg-head,
      dialog.expanded .legend { flex: 0 0 auto; }
      .chartwrap.big { aspect-ratio: ${VIEW_W} / ${VIEW_H}; }
      .chartwrap.big svg { height: 100%; }

      /* The legend, header and what-if panel are plain HTML, so unlike the
         chart they do not scale with the dialog: left alone they stay at card
         size no matter how large the dialog gets, which is what made them
         look cramped beside a chart three times their size.

         Everything below is therefore in em, and _scaleDialogFont sets the
         one font size they all derive from once the dialog has been laid
         out. Container query units would express this in CSS alone, but
         container-type: inline-size also applies inline-axis containment,
         and a dialog sized by its contents then has nothing to size from. */
      dialog.expanded .legend {
        font-size: var(--hpo-text-base, 14px); gap: var(--hpo-space-2, 8px); padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-3, 12px) var(--hpo-space-1, 4px);
      }
      dialog.expanded .dlg-head {
        font-size: var(--hpo-text-lg, 18px); padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-2, 8px) var(--hpo-space-1, 4px); gap: var(--hpo-space-2, 8px);
      }
      dialog.expanded .chip {
        font-size: var(--hpo-text-base, 14px); padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); border-radius: 1.3em;
        gap: var(--hpo-space-2, 8px); border-width: 1.5px;
      }
      /* The shared rule names the layout bar's buttons beside the chip, so
         the dialog raises them with it (R10-CARD-VOICE, H2): left at the
         shared 0.82 em they rendered 9.8 px beside a 12 px chip. */
      dialog.expanded .layout-bar button { font-size: var(--hpo-text-base, 14px); border-radius: 1.3em; }
      dialog.expanded .chip .dot { width: 0.72em; height: 0.72em; }
      dialog.expanded .tooltip {
        font-size: var(--hpo-text-sm, 13px); padding: var(--hpo-space-2, 8px) var(--hpo-space-2, 8px); border-radius: 0.4em;
      }
      dialog.expanded .tooltip .dot { width: 0.6em; height: 0.6em; }
      dialog.expanded .whatif { font-size: var(--hpo-text-base, 14px); }
      dialog.expanded .close svg { width: 1.4em; height: 1.4em; }

      /* Dialog page tabs and the setup page (item 33) */
      /* R7-D4-02 (#1455): flex: 0 0 auto cannot shrink below its content,
         and dialog.expanded hides the spill rather than showing it -- the
         longer Swedish tab label was cut off at phone width. Shrinkable and
         wrappable, the row is never wider than the dialog it sits in. */
      .dlg-tabs { display: flex; gap: var(--hpo-space-1, 4px); flex: 0 1 auto; flex-wrap: wrap; min-width: 0; }
      .dlg-tab {
        border: 1px solid var(--hpo-divider, #e0e0e0);
        background: transparent; color: var(--hpo-text-2, #727272);
        border-radius: 1em; padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); cursor: pointer;
        font: inherit; font-size: var(--hpo-text-md, 15px);
      }
      .dlg-tab.active {
        color: var(--hpo-text, #212121);
        border-color: var(--hpo-primary, #03a9f4);
      }
      .dlg-tab:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4);
        outline-offset: 2px;
      }
      .setup-page { padding: var(--hpo-space-2, 8px) var(--hpo-space-1, 4px); }
      .setup-svg { width: 100%; height: auto; display: block; }
      /* The card (R10-UX-SETUP): the same surface, border and radius a
         tile wears, painted on the rect that is also the geometry carrier
         the tests and the drag editor read. ONE outline per box -- the
         hand-drawn silhouettes it replaced drew a second one over this
         rect's edge, which is the "wobbly double border" the owner's
         screenshot names -- and opaque, so a pipe routed behind a card is
         covered by it instead of crossing the text inside it. */
      /* Everything inside a card takes its ink from the SAME darkMode switch
         as the card's own surface: one pair, one switch, which is the rule
         the tiles follow. A card that took its text from the theme's
         variables would paint the theme's dark secondary grey on its own
         light literal whenever Home Assistant reports darkMode false for a
         theme that is dark -- measured at 2.63:1 on the HA dark arm before
         this rule existed (R10-UX-SETUP). */
      .setup-svg > g {
        --hpo-text: var(--hpo-ink, #212121);
        --hpo-text-2: var(--hpo-ink-2, #727272);
      }
      .setup-box {
        fill: var(--hpo-surface-2, #f7f9fb);
        stroke: var(--hpo-divider, #e0e0e0); stroke-width: 1;
      }
      /* The rule under a card's title, in the card's own border colour: it
         divides the header band from the rows, it is not a second outline. */
      .setup-accent {
        fill: none; stroke: var(--hpo-divider, #e0e0e0);
        stroke-width: 1; pointer-events: none;
      }
      .setup-pipe-dot {
        fill: var(--hpo-surface, #ffffff);
        stroke: var(--hpo-text-2, #727272);
        stroke-width: 1.5; opacity: 0.8; pointer-events: none;
      }
      .setup-flow {
        fill: none; stroke: var(--hpo-text-2, #727272);
        stroke-width: 1.5; opacity: 0.55; pointer-events: none;
      }
      .setup-pipe {
        fill: none; stroke: var(--hpo-text-2, #727272);
        stroke-width: 1.5; opacity: 0.55;
      }
      /* The coil's pipe is the one pipe that is not heating water
         (R10-CARD-VOICE): the accent, and dashed in the muted ink while the
         coil is configured but not modelled. */
      .setup-pipe.coil-pipe {
        stroke: var(--hpo-accent, #026aa8); stroke-width: 1.8; opacity: 0.85;
      }
      .setup-pipe.coil-pipe.off {
        stroke: var(--hpo-text-2, #727272); stroke-dasharray: 3 3; opacity: 0.5;
      }
      /* The type disc on a card's corner: the page's own surface and border,
         the glyph in the accent the coil's pipe wears. */
      .badge-disc {
        fill: var(--hpo-surface, #ffffff);
        stroke: var(--hpo-divider, #e0e0e0); stroke-width: 1;
      }
      .type-badge path, .type-badge rect, .type-badge circle:not(.badge-disc),
      .type-badge ellipse {
        fill: none; stroke: var(--hpo-accent, #026aa8); stroke-width: 1.5;
        stroke-linecap: round; stroke-linejoin: round;
      }
      .type-badge { pointer-events: none; }
      .type-badge.off { opacity: 0.45; }
      .type-badge.off .badge-disc { stroke-dasharray: 2 2; }
      .setup-title {
        font-size: 13px; font-weight: 600;
        fill: var(--hpo-text, #212121);
      }
      .setup-slot {
        font-size: 12px; fill: var(--hpo-text, #212121);
        font-variant-numeric: tabular-nums;
      }
      /* An unset input, drawn only when its box's folded block is open: the
         secondary text colour, never the weight of a reading. It used to be
         set in the same colour AND bold value as a live row, which is what
         crowded the readings out of the diagram (R10-UX-SETUP). */
      .setup-slot.empty { fill: var(--hpo-text-2, #727272); }
      .setup-slot.empty .setup-value { font-weight: 400; }
      /* The folded block's own line: the count, in the same muted voice as
         the rows it stands for. */
      .setup-slot.folded { fill: var(--hpo-text-2, #727272); }
      .setup-slot.extra { fill: var(--hpo-text-2, #727272); }
      /* The hot water box's coil wording, on the drawing's 11-unit tier. */
      .setup-slot.lead { font-size: 11px; }
      .setup-value { font-weight: 600; }
      /* The Configure control: the chip's border colour, on the drawing's
         11-unit tier. A drawn label scales with the drawing, so it does not
         render at a legend chip's size (C2). */
      .setup-chip {
        fill: transparent;
        stroke: var(--hpo-divider, #e0e0e0); stroke-width: 1;
        pointer-events: none;
      }
      /* The twin under the pill is what takes the pointer, so it carries the
         cursor and the hover state lights the pill it sits behind. */
      .setup-chip-hit { fill: transparent; cursor: pointer; }
      .setup-chip-hit:hover + .setup-chip {
        stroke: var(--hpo-primary, #03a9f4);
        fill: var(--hpo-primary, #03a9f4); fill-opacity: 0.08;
      }
      .setup-chip-label {
        font-size: 11px; font-weight: 600; fill: var(--hpo-accent, #026aa8);
        pointer-events: none;
      }
      /* The options page the button means, under its verb. */
      .setup-chip-page {
        font-size: 11px; fill: var(--hpo-text-2, #727272);
        pointer-events: none;
      }
      /* Where the page each button names is, said once above the drawing. */
      .setup-dest {
        color: var(--hpo-text-2, #727272);
        font-size: var(--hpo-text-xs, 12px); margin: 0 var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px); max-width: 70ch;
      }
      .setup-hint {
        color: var(--hpo-text-2, #727272);
        font-size: var(--hpo-text-xs, 12px); padding: var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
      }
      .setup-result {
        color: var(--hpo-text-2, #727272);
        font-size: var(--hpo-text-xs, 12px); padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
      }
      .setup-hit { fill: transparent; cursor: pointer; }
      /* fill-opacity, not opacity: element opacity would fade the focus
         ring stroked on this same rect down to 12% as soon as the pointer
         crossed a keyboard-focused row -- and :hover and :focus-visible
         have equal specificity, so the later rule would win. Tinting only
         the fill leaves the ring alone. */
      .setup-hit:hover {
        fill: var(--hpo-primary, #03a9f4); fill-opacity: 0.12;
      }
      /* The folded block's own target says so differently: it is a
         disclosure, not a slot, and a wash the width of the row would read
         as the same control the chip beside it is. It carries no wash at
         all. Declared after .setup-hit:hover, which has the same
         specificity. */
      .setup-fold-hit:hover {
        fill: transparent; fill-opacity: 0;
      }

      /* The layout editor (v3.16.0, issue #40) */
      .layout-bar {
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);
        flex-wrap: wrap; padding: 0 var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
      }
      .layout-bar button:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4);
        outline-offset: 2px;
      }
      /* A pressed toggle says so in the ink and not only in the border: a
         1 px border moving is a state a reader can miss at a glance. The
         accent ink is a darkMode literal, so it is drawn on the surface from
         the same switch: on the theme's card surface it read 2.95:1 under a
         dark theme HA reports as darkMode false, and 2.32:1 in the mirror
         (R10-HOTFIX-CARD-HEALTH-TEXT). */
      .layout-edit-toggle.on {
        border-color: var(--hpo-primary, #03a9f4);
        color: var(--hpo-accent, #026aa8);
        background: var(--hpo-surface-2, #f7f9fb);
      }
      .layout-bar button[disabled] { opacity: 0.45; cursor: default; }
      .layout-verdict {
        flex: 1 1 100%; font-size: var(--hpo-text-xs, 12px);
        color: var(--hpo-text-2, #727272);
      }
      .layout-verdict.match { color: var(--hpo-text, #212121); }
      /* Editing widens the pipes: a 1.5-unit stroke is a hopeless click
         target, and clicking a pipe is how one is removed. */
      .setup-svg.editing .setup-pipe { stroke-width: 3.5; cursor: pointer; }
      /* With stroke: none an unfilled rect catches no pointer, so the
         move cursor needs pointer-events back on the surface; hit rects
         painted later still win over their own rows, and drags themselves
         are geometric via _layoutBoxAt either way. */
      .setup-svg.editing .setup-box { cursor: move; pointer-events: all; }
      /* Ornament off while editing: pipes widen into click targets and
         ports appear, and dots or chevrons under the pointer would only
         lie about what is clickable. */
      .setup-svg.editing .setup-pipe-dot,
      .setup-svg.editing .setup-flow { display: none; }
      /* A drag on a touch screen must move the box, not scroll the page. */
      .setup-svg.editing { touch-action: none; }
      .setup-pipe.layout-match {
        stroke: var(--hpo-primary, #03a9f4); opacity: 0.9;
      }
      .setup-pipe.invalid {
        stroke: var(--hpo-crit, #b3261e); opacity: 0.95;
        stroke-dasharray: 6 4;
      }
      .layout-port {
        fill: var(--hpo-surface, #ffffff);
        stroke: var(--hpo-primary, #03a9f4); stroke-width: 1.5;
        cursor: crosshair;
      }
      .layout-port-hit {
        fill: #fff; fill-opacity: 0.001; stroke: none;
        cursor: crosshair;
      }
      .layout-pipe-hit {
        fill: none; stroke: #fff; stroke-opacity: 0.001;
        pointer-events: stroke; cursor: pointer;
      }
      .layout-ghost {
        fill: none; stroke: var(--hpo-primary, #03a9f4);
        stroke-width: 1.5; stroke-dasharray: 4 3;
      }
      .setup-page { position: relative; }
      .setup-picker {
        position: absolute; left: 50%; top: 1em;
        transform: translateX(-50%); z-index: 6;
        background: var(--hpo-surface, #ffffff);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 0.5em; padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px);
        box-shadow: 0 2px 12px rgba(0,0,0,0.25);
        min-width: 16em; max-width: 90%;
      }
      .sp-title { font-weight: 600; padding-bottom: var(--hpo-space-1, 4px); }
      /* The filter and the list it narrows are one control, so they are
         built out of one rule: an input that did not inherit the card's
         colours would be unreadable on a dark theme, which is the sort of
         thing that only shows up on somebody else's screen. */
      .sp-filter, .sp-select {
        width: 100%; font: inherit; padding: var(--hpo-space-1, 4px);
        color: var(--hpo-text, #212121);
        background: var(--hpo-surface, #ffffff);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 0.3em;
      }
      .sp-filter {
        box-sizing: border-box; margin-bottom: var(--hpo-space-1, 4px);
      }
      .sp-filter:focus-visible, .sp-select:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4);
        outline-offset: 1px;
      }
      .sp-actions {
        display: flex; gap: var(--hpo-space-1, 4px); padding-top: var(--hpo-space-2, 8px);
      }
      .sp-actions button {
        font: inherit; cursor: pointer; border-radius: 0.3em;
        border: 1px solid var(--hpo-divider, #e0e0e0);
        background: transparent; color: var(--hpo-text, #212121);
        padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px);
      }
      .sp-save { border-color: var(--hpo-primary, #03a9f4) !important; }
      /* An Assign that is armed to CLEAR the slot is not the same button
         any more, and it should not look like it. Same treatment as the
         what-if save's confirmation, which this flow is modelled on. */
      .sp-save.confirm {
        border-color: var(--hpo-crit-fill, #b3261e) !important;
        background: var(--hpo-crit-fill, #b3261e);
        color: var(--hpo-on-primary, #ffffff); font-weight: 600;
      }
      .sp-note {
        color: var(--hpo-text-2, #727272);
        font-size: var(--hpo-text-xs, 12px); padding-top: var(--hpo-space-1, 4px);
      }

      /* Editable slot lanes */
      .slot-hit { cursor: grab; }
      .slot.locked { cursor: not-allowed; }
      .slot-handle { cursor: ew-resize; }
      .lane { cursor: context-menu; }
      /* A drag that selects the chart's text instead of moving the slot is
         the single most common way this kind of editor feels broken. */
      .lanes { user-select: none; }
      .slot-menu {
        position: absolute; z-index: 5;
        background: var(--hpo-surface, #ffffff);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 0.4em; padding: var(--hpo-space-1, 4px);
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
        /* Its own width wherever it lands: shrink-to-fit would narrow it to
           the room left of its left edge, so the box openMenu measured and
           clamped wrapped to a taller one once placed near the right edge. */
        width: max-content; max-width: 100%; box-sizing: border-box;
      }
      .slot-menu button {
        display: block; width: 100%; text-align: left;
        font: inherit; border: none; background: none; cursor: pointer;
        padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); border-radius: 0.3em;
        color: var(--hpo-text, #212121);
      }
      .slot-menu button:hover {
        background: var(--secondary-background-color, #eee);
      }
      .whatif .wi-section + .wi-section {
        margin-top: var(--hpo-space-3, 12px); padding-top: var(--hpo-space-2, 8px);
        border-top: 1px solid var(--hpo-divider, #e0e0e0);
      }
      .whatif .wi-delta { align-items: baseline; gap: var(--hpo-space-2, 8px); }
      .whatif .delta {
        font-size: var(--hpo-text-lg, 18px); font-weight: 600;
        font-variant-numeric: tabular-nums;
      }
      .whatif .wi-pin {
        border-color: var(--hpo-primary, #03a9f4);
        color: var(--hpo-text, #212121);
      }
      .whatif .wi-pin-result { margin-top: var(--hpo-space-1, 4px); min-height: 1.2em; }

      /* Savings table. Its figures are compared DOWN a column, which is what
         decides the typography: proportional digits behind a left edge put
         the decimal point at a different character offset in every row, so
         the column cannot be read at all. Right-aligned on tabular figures,
         with the currency moved into the head -- twelve repetitions of it
         inside the cells were also what stopped the points lining up. */
      .savings-table {
        width: 100%; border-collapse: collapse;
        font-variant-numeric: tabular-nums;
      }
      .savings-table th, .savings-table td { padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); }
      .savings-table th { text-align: left; font-weight: 600; }
      .savings-table th.num, .savings-table td.num { text-align: right; }
      .savings-table td.num { position: relative; }
      .savings-table tr.estimated { font-style: italic; }
      .savings-est { font-weight: 400; opacity: 0.75; }
      /* The figure says how much; the bar says how much COMPARED WITH the
         other months, which is the question a savings table is read to
         answer and which a column of free-standing numbers cannot answer.
         Drawn in currentColor, so it is the cell's own text laid over the
         card at this opacity: perceptible in both stock themes, and light
         enough that the figure over it keeps its own contrast. Anchored
         right, where the numbers are, so the bars are comparable. A month
         that COST money is hatched rather than merely coloured, so the
         distinction survives monochrome and every form of colour blindness
         -- the same second channel the series palette uses. */
      .sv-mag {
        position: absolute; right: 0; top: 12%; bottom: 12%;
        background: currentColor; opacity: ${SV_MAG_ALPHA};
        border-radius: 2px; pointer-events: none;
      }
      .sv-mag.neg {
        background: repeating-linear-gradient(
          45deg, currentColor 0 2px, transparent 2px 4px);
      }
      .sv-val { position: relative; }

      /* The sensor advisor page (#1269): ranked rows, each one button so
         the whole row is the target, sized by the every-pointer floor
         above. The estimate badge rides the spread at reduced emphasis
         (it is the savings table's own treatment of the same idea), and
         an unpriced row's reason text is smaller rather than faded: it
         must stay readable as prose, not pass as a de-emphasised
         number. */
      .advisor-page .fact-head {
        display: flex; flex-wrap: wrap; gap: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px);
        align-items: baseline; justify-content: space-between;
        padding: var(--hpo-space-1, 4px) 0 var(--hpo-space-1, 4px) 0;
      }
      .fact-title { font-weight: 600; }
      .health-cols {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(16em, 1fr));
        gap: var(--hpo-space-1, 4px) var(--hpo-space-4, 16px); align-items: start;
      }
      /* 600, the card's heading weight: the heading element otherwise
         takes the user agent's 700, the one bold heading in the card
         (H3b). */
      .health-h { margin: var(--hpo-space-3, 12px) 0 var(--hpo-space-1, 4px) 0; font-size: var(--hpo-text-base, 14px); font-weight: 600; }
      /* The row's surface and ink are the surface-2 pair (H3a), set by the
         surface-2 block rule beside .tile. */
      .health-row {
        display: flex; flex-wrap: wrap; gap: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); align-items: center;
        padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px); margin: var(--hpo-space-1, 4px) 0; border-radius: 12px;
      }
      .health-support { margin-top: var(--hpo-space-3, 12px); }
      /* "What the model has learned" (R9-UX-7): a tabular value and an
         evidence bar per learner, and the internal-gains strip in the
         accent colour. Both wrap under the text on a narrow card. */
      .model-value { font-weight: 600; font-variant-numeric: tabular-nums; }
      .model-bar {
        flex: 0 0 5em; height: 6px; border-radius: 3px;
        background: var(--hpo-divider, rgba(127, 127, 127, 0.3));
      }
      .model-bar > span {
        display: block; height: 100%; border-radius: 3px;
        background: var(--hpo-accent, #026aa8);
      }
      .gains-strip {
        flex: 0 1 16em; display: flex; align-items: flex-end; gap: var(--hpo-space-1, 4px); height: 2.6em;
      }
      .gains-bar {
        flex: 1 1 0; border-radius: 2px 2px 0 0;
        background: var(--hpo-accent, #026aa8);
      }
      .health-mark {
        flex: 0 0 auto; width: 1.4em; height: 1.4em; border-radius: 50%;
        border: 1.5px solid var(--hpo-divider, currentColor);
        display: inline-flex; align-items: center; justify-content: center;
        color: var(--hpo-ok, #1c7350); font-size: var(--hpo-text-xs, 12px);
      }
      .health-row[data-done="true"] .health-mark {
        background: var(--hpo-ok-bg, #e8f1ed); border-color: transparent;
      }
      /* The inbox rows (R9-UX-2): a surface-2 block (its surface and ink
         from the block rule beside .tile) with a title, a detail, a tabular
         value and at most one action, which wraps under the text on a
         narrow card. */
      .fact-inbox-row {
        display: flex; flex-wrap: wrap; gap: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px); align-items: center;
        padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px); margin: var(--hpo-space-1, 4px) 0; border-radius: 12px;
      }
      .fact-text { flex: 1 1 14em; min-width: 0; }
      .fact-text .fact-sub { display: block; font-size: var(--hpo-text-xs, 12px); opacity: 0.8; }
      .fact-act {
        font: inherit; cursor: pointer; padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px);
        color: inherit; background: none;
        border: 1px solid var(--hpo-divider, currentColor); border-radius: 6px;
      }
      .fact-act:focus-visible { outline: 2px solid var(--hpo-primary, #03a9f4); }
      .fact-basis { font-size: var(--hpo-text-xs, 12px); opacity: 0.75; }
      .fact-note { font-size: var(--hpo-text-xs, 12px); padding: 0 0 var(--hpo-space-2, 8px) 0; }
      .fact-row {
        display: flex; width: 100%; gap: var(--hpo-space-3, 12px);
        align-items: center; justify-content: space-between;
        padding: var(--hpo-space-2, 8px) var(--hpo-space-2, 8px); margin: var(--hpo-space-1, 4px) 0;
        font: inherit; text-align: left; color: inherit;
        background: none; border: 1px solid
        var(--hpo-divider, #e0e0e0);
        border-radius: 6px; cursor: pointer;
        font-variant-numeric: tabular-nums;
      }
      .fact-row:hover { background: var(--secondary-background-color, #f5f5f5); }
      .fact-row:focus-visible { outline: 2px solid var(--hpo-primary, #03a9f4); }
      .fact-label { flex: 1 1 auto; }
      .fact-value { flex: 0 0 auto; text-align: right; }
      .fact-est { font-weight: 400; opacity: 0.75; margin-left: var(--hpo-space-1, 4px); }
      .fact-unpriced-head {
        font-weight: 600; padding: var(--hpo-space-3, 12px) 0 var(--hpo-space-1, 4px) 0;
      }
      .fact-unpriced-head + .fact-row .fact-value,
      .fact-row.unpriced .fact-value {
        font-size: var(--hpo-text-xs, 12px); max-width: 60%;
      }

      /* What-if simulator */
      .whatif {
        padding: var(--hpo-space-3, 12px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px) var(--hpo-space-1, 4px); margin-top: var(--hpo-space-2, 8px);
        border-top: 1px solid var(--hpo-divider, #e0e0e0);
        font-size: var(--hpo-text-base, 14px); color: var(--hpo-text, #212121);
      }
      .whatif .wi-row {
        display: flex; flex-wrap: wrap; align-items: flex-start; gap: var(--hpo-space-4, 16px);
        margin-bottom: var(--hpo-space-2, 8px);
      }
      .whatif .wi-field {
        display: flex; align-items: center; gap: var(--hpo-space-2, 8px);
      }
      .whatif .wi-field > span { white-space: nowrap; }
      .whatif input[type="range"] { width: 10em; max-width: 100%; margin: 0; }
      .whatif input[type="time"] {
        font: inherit; padding: var(--hpo-space-1, 4px) var(--hpo-space-1, 4px); border-radius: 0.4em;
        border: 1px solid var(--hpo-divider, #e0e0e0);
        background: var(--hpo-surface, #ffffff);
        color: var(--hpo-text, #212121);
      }
      .whatif .wi-value {
        min-width: 3.5em; font-variant-numeric: tabular-nums;
        font-weight: 600;
      }
      .whatif .wi-group {
        flex: 1 1 16em; min-width: 14em;
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px);
      }
      .whatif .wi-group-title {
        font-weight: 600; font-size: var(--hpo-text-sm, 13px);
        color: var(--hpo-text-2, #727272);
        text-transform: uppercase; letter-spacing: 0.04em;
      }
      .whatif .wi-hint {
        font-size: var(--hpo-text-xs, 12px); color: var(--hpo-text-2, #727272);
        line-height: 1.35em;
      }
      .whatif .wi-viewlimit {
        font-size: var(--hpo-text-xs, 12px);
        color: var(--hpo-text-2, #727272);
        margin: var(--hpo-space-1, 4px) 0 var(--hpo-space-1, 4px);
      }
      .whatif .wi-viewreset {
        font-size: var(--hpo-text-xs, 12px);
        padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px);
        border: 1px solid var(--hpo-divider, #e0e0e0);
        border-radius: 10px;
        background: none;
        color: var(--hpo-text, #212121);
        cursor: pointer;
      }
      .lane-more { pointer-events: none; font-weight: 700; }
      /* A stored value the setpoint no longer allows. Warning rather than
         error: nothing is broken, but the number on screen is not the number
         that was saved, and that must not pass unremarked. */
      .whatif .wi-hint.wi-warn {
        color: var(--hpo-warn, #8a5a00);
      }
      .whatif .wi-windows {
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px);
      }
      .whatif .wi-window {
        display: flex; align-items: center; gap: var(--hpo-space-1, 4px); flex-wrap: wrap;
      }
      .whatif .wi-quiet {
        flex: 1 1 16em; min-width: 14em;
        display: flex; flex-direction: column; gap: var(--hpo-space-1, 4px);
      }
      .whatif .wi-quiet-window {
        display: flex; align-items: center; gap: var(--hpo-space-1, 4px); flex-wrap: wrap;
      }
      /* Colour from reached DHW rules (wi-win-days, wi-hint, .whatif button). */
      .whatif .wi-quiet-unenforced { font-size: var(--hpo-text-xs, 12px); }
      .whatif .wi-quiet-frac-note { font-size: var(--hpo-text-xs, 12px); }
      .whatif .wi-quiet-remove {
        border: none; padding: 0 var(--hpo-space-1, 4px); font-size: var(--hpo-text-md, 15px); line-height: 1;
      }
      .whatif .wi-add-quiet { align-self: flex-start; font-size: var(--hpo-text-sm, 13px); }
      .whatif .wi-win-days {
        font: inherit; font-size: var(--hpo-text-sm, 13px); max-width: 8.5em;
        border: 1px solid var(--hpo-divider, #e0e0e0); border-radius: 0.3em;
        background: transparent; color: var(--hpo-text, #212121);
        padding: var(--hpo-space-1, 4px) var(--hpo-space-1, 4px);
      }
      .whatif button {
        font: inherit; cursor: pointer; border-radius: 1.1em;
        border: 1px solid var(--hpo-divider, #e0e0e0);
        background: transparent; color: var(--hpo-text, #212121);
        padding: var(--hpo-space-1, 4px) var(--hpo-space-3, 12px);
      }
      .whatif button:hover { border-color: var(--hpo-primary, #03a9f4); }
      .whatif .wi-remove {
        border: none; padding: 0 var(--hpo-space-1, 4px); font-size: var(--hpo-text-md, 15px); line-height: 1;
        color: var(--hpo-text-2, #727272);
      }
      .whatif .wi-remove:hover { color: var(--hpo-crit, #b3261e); }
      .whatif .wi-add { align-self: flex-start; font-size: var(--hpo-text-sm, 13px); }
      .whatif .wi-apply {
        border-color: var(--hpo-primary, #03a9f4);
        color: var(--hpo-text, #212121);
        background: var(--hpo-surface, #ffffff);
        font-weight: 600;
      }
      .whatif .wi-save {
        border-color: ${ACCENT_READABLE};
        background: ${ACCENT_READABLE};
        color: var(--hpo-on-primary, #ffffff); font-weight: 600;
      }
      .whatif .wi-save.confirm {
        border-color: var(--hpo-crit-fill, #b3261e);
        background: var(--hpo-crit-fill, #b3261e);
      }
      .whatif .wi-save[disabled] { opacity: 0.6; cursor: default; }
      ${htmlTargetFloor}
      /* #823: .away-strip shipped with no rule matching it at all -- a 13px
         checkbox, a 14px label and a 0px gap, so the two labels rendered as
         "AwayReturn". Every other control block clears the card's own 24px
         target floor; this one was simply never added to that rule
         set (see htmlTargetFloor above). */
      .away-strip {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: var(--hpo-space-3, 12px);
      }
      .away-strip label {
        display: inline-flex;
        align-items: center;
        gap: var(--hpo-space-1, 4px);
      }
      .away-strip [data-away-status] {
        flex: 1 1 100%;
        color: var(--hpo-text-2, #727272);
      }
      .whatif .wi-result {
        flex: 1 1 100%; min-height: 1.4em; line-height: 1.5em;
        color: var(--hpo-text-2, #727272);
      }
      .whatif .wi-result .wi-detail {
        font-size: var(--hpo-text-xs, 12px); margin-top: var(--hpo-space-1, 4px);
      }
      .whatif .wi-result.cheaper, .whatif .cheaper {
        color: var(--hpo-ok, #1c7350);
      }
      .whatif .wi-result.dearer, .whatif .dearer {
        color: var(--hpo-crit, #b3261e);
      }
      /* The notices over the chart: a stripe for the role, the role's own
         surface, and the ink paired with that surface. */
      .wood-alert, .space-blocked-alert, .hist-note {
        margin: 0 0 var(--hpo-space-2, 8px);
        padding: var(--hpo-space-2, 8px) var(--hpo-space-3, 12px);
        font-size: var(--hpo-text-sm, 13px);
      }
      .wood-alert, .space-blocked-alert {
        border-left: 3px solid var(--hpo-warn, #8a5a00);
        background: var(--hpo-warn-bg, #fbf1de); color: var(--hpo-ink, #212121);
      }
      .hist-note {
        border-left: 3px solid var(--hpo-ink-2, #727272);
        background: var(--hpo-surface-2, #f7f9fb); color: var(--hpo-ink, #212121);
      }
      .savings-wood-note, .savings-floor-note {
        margin-top: var(--hpo-space-2, 8px); font-size: var(--hpo-text-sm, 13px);
        color: var(--hpo-text-2, #727272);
      }
      @media (max-width: 600px) {
        dialog.expanded { width: 96vw; padding: var(--hpo-space-3, 12px); }
        dialog.expanded .legend { font-size: var(--hpo-text-md, 15px); }
        /* The bar's buttons are the same touch row the legend's chips are,
           so they take the same phone size (H2: bar equals chip). */
        dialog.expanded .layout-bar button { font-size: var(--hpo-text-md, 15px); }
        /* The dialog's 0.92 em tooltip brought it up to the tile's size from
           the old 12 px floor; on the 14 px floor (H1) it outgrew the short
           phone-width chart it must stay inside (R9-UX-1). Here it keeps
           the tile's own size and padding. */
        dialog.expanded .tooltip { font-size: var(--hpo-text-xs, 12px); line-height: 1.1;
          padding: var(--hpo-space-1, 4px) var(--hpo-space-2, 8px); }
        dialog.expanded .tooltip .tt-shared { max-width: 300px; }
        /* Phone-width dialogs (#40 feedback, item 1): the header must be
           allowed to wrap, or the Plan/Setup tabs are pushed out of reach
           by the title; and the setup diagram scrolls sideways at a
           readable, tappable size instead of shrinking every slot row to
           fingernail height. */
        .dlg-head { flex-wrap: wrap; row-gap: var(--hpo-space-1, 4px); }
        .setup-canvas { overflow-x: auto; -webkit-overflow-scrolling: touch; }
        .setup-canvas svg { min-width: 560px; }
        /* The savings replay is a drawing with literal 11-12 unit labels
           and no axis floor, so a phone squeezed them to 6.2-6.8 px; it
           takes the setup map's treatment (R10-CARD-VOICE, H4). */
        .replay { overflow-x: auto; -webkit-overflow-scrolling: touch; }
        .replay > svg { min-width: 560px; }
        /* R9-UI-3: the card's chips one row that scrolls sideways instead
           of five wrapped rows. */
        .tile-v { font-size: var(--hpo-text-md, 15px); }
        ha-card .legend-chips { flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
      }
    </style>
  `, darkMode);
}

// ---- The series: pure functions of forecasts and a window -----------------
// What the chart, the legend and the tooltip draw, computed from the plan
// sensors' forecasts with no reference to the card: the host resolves the
// forecasts and the window, these turn them into series and answer questions
// about the traces. Same bodies as the methods they were (PR 1 of #136).

const parseStamp = (p) => {
  const t = Date.parse(p.t);
  return Number.isNaN(t) ? null : t;
};

/** The default plot window: [now, now + hours], or -- when nothing falls
 * inside it (purely historical or test data) -- the data's own extent, so
 * the card still shows something instead of an empty plot. `dataEnd` is the
 * last sample, which is what the zoom window clamps against. */
function defaultWindow(spFc, dhwFc, hours, now) {
  const parse = parseStamp;

  let windowStart = now;
  let windowEnd = now + hours * 3600 * 1000;

  // Determine whether any data actually falls inside [now, now+hours]. If not
  // (e.g. purely historical or test data), fall back to the full extent so the
  // card still shows something instead of an empty plot.
  const allTimes = [];
  for (const p of spFc) {
    const t = parse(p);
    if (t !== null) allTimes.push(t);
  }
  for (const p of dhwFc) {
    const t = parse(p);
    if (t !== null) allTimes.push(t);
  }
  // The step in progress stays on the chart: the window opens at the start
  // of the published step that contains now, since buildSeries drops every
  // point before the window's start (D12 pass-3 carry D4). A clock on a step
  // boundary opens at now, as before.
  for (const t of allTimes) {
    if (t < windowStart && now < t + PLAN_STEP_MS) windowStart = t;
  }
  const inWindow = allTimes.some((t) => t >= windowStart && t <= windowEnd);
  if (!inWindow && allTimes.length) {
    windowStart = Math.min(...allTimes);
    windowEnd = Math.min(
      Math.max(...allTimes),
      windowStart + hours * 3600 * 1000
    );
  }

  return {
    start: windowStart,
    end: windowEnd,
    dataEnd: allTimes.length ? Math.max(...allTimes) : windowEnd,
  };
}

/** Every series definition, cut to the window. `hidden` is the legend's
 * toggle state (a hidden series is still built, so its chip knows whether
 * there is data behind it); `zoomed` rides along for the view controls.
 * The actioned series carries no points: it is the mode band renderChart
 * draws from `actionRuns`, and the recorded power rides the slot series. */
function buildSeries({ spFc, dhwFc, solarFc, windowStart, windowEnd, hidden, zoomed }) {
  const parse = parseStamp;

  const pick = (sensor) =>
    sensor === "dhw"
      ? dhwFc
      : sensor === "solar"
      ? solarFc
      : sensor === "action"
      ? []
      : spFc;
  const either = (field) => {
    // prefer space forecast, fall back to dhw
    if (spFc.some((p) => p[field] !== undefined && p[field] !== null))
      return spFc;
    return dhwFc;
  };

  const series = [];
  for (const def of SERIES_DEFS) {
    const fc = def.sensor === "either" ? either(def.field) : pick(def.sensor);
    const lines = [];
    let primaryPts = null;
    const fields = [def.field].concat(def.extra || []);
    for (const field of fields) {
      // Every in-window sample, with a missing value kept as a HOLE
      // rather than dropped. v5.2.0: the hot-water band is null wherever
      // the accuracy record cannot answer, and a dropped null let the
      // curve bridge straight across the gap — drawing an envelope over
      // a stretch there is no evidence for. The room's zone traces were
      // only ever accidentally safe from this: they have no holes.
      //
      // A PARTIAL point -- one carrying `partial: true`, which only the
      // history merge produces -- does not speak for fields it lacks:
      // the measured indoor sample at 12:03 is not evidence that outdoor
      // was missing at 12:03, only that outdoor's own sensor had not
      // spoken yet. A field the point does carry as null is still a
      // hole, exactly as for the forecast.
      const raw = [];
      for (const p of fc) {
        const t = parse(p);
        if (t === null) continue;
        if (t < windowStart || t > windowEnd) continue;
        if (
          p.partial &&
          !Object.prototype.hasOwnProperty.call(p, field)
        ) {
          continue;
        }
        const v = p[field];
        const usable =
          v !== null && v !== undefined && !Number.isNaN(Number(v));
        raw.push({
          t,
          v: usable ? Number(v) : null,
          // Reason codes and price provenance ride along on the point so the
          // tooltip can explain a slot without a second lookup.
          reason: p.reason,
          priceKnown: p.price_known,
        });
      }
      raw.sort((a, b) => a.t - b.t);
      // The field's real samples, holes removed: what "is this trace a
      // copy of the primary?" has to be asked about, and what the primary
      // is remembered as. Asking it per segment would compare a fragment
      // against the whole and never match.
      const pts = raw.filter((q) => q.v !== null);
      if (!pts.length) continue;
      const primary = field === def.field;
      // A single-zone house still publishes `upper` and `lower`: the
      // one-zone dynamics set both to the room temperature step by step,
      // so the extras are exact copies of the primary. Drawing them put
      // two dashed lines under the solid one, and naming them would put
      // two more chips in the legend and two more rows in the tooltip for
      // a house that has one zone. Drop a duplicate rather than label it.
      //
      // v5.2.0: this catches a second case for free. A tank record that
      // has scored pairs but never been wrong answers sigma 0, so both
      // band edges land exactly on the curve; dropping them is right for
      // the same reason it is right for the zones, and it is the same
      // rule doing it.
      //
      // The comparison is at the EXTRA'S OWN timestamps, not over the
      // whole primary: the history merge prepends measured samples to the
      // primary alone, and list equality against the longer primary would
      // resurrect the single-zone copies exactly when the user pans back.
      // Without history the two read identically -- the plan publishes
      // every field at every step.
      if (!primary && primaryPts) {
        const byT = new Map(primaryPts.map((q) => [q.t, q.v]));
        if (samePoints(pts, pts.map((q) => ({ t: q.t, v: byT.get(q.t) })))) {
          continue;
        }
      }
      if (primary) primaryPts = pts;
      const labelKey = primary
        ? def.labelKey
        : (def.extraLabels || {})[field] || def.labelKey;
      // A hole BREAKS the trace into a new segment rather than being
      // skipped over. One field can therefore own several lines; every
      // consumer reaches them through `fieldPoints()`, and the per-field
      // identity (`field`, `primary`, `labelKey`) is carried on each.
      let seg = [];
      const flush = () => {
        if (seg.length) {
          lines.push({
            field,
            points: seg,
            primary,
            // Named per line, not per series: `lineLabel()` resolves the
            // dictionary key so the tooltip and the legend cannot disagree
            // about what a trace is called.
            labelKey,
          });
        }
        seg = [];
      };
      for (const q of raw) {
        if (q.v === null) flush();
        else seg.push(q);
      }
      flush();
    }
    // A band is a PAIR or it is nothing. Either edge can go missing on its
    // own -- one key absent from the payload, one published null all the
    // way across, or one edge dropped by the duplicate rule above -- and a
    // single dashed line hugging the curve is not half an envelope, it is
    // a different and wrong claim. Worse, the legend would still offer the
    // "expected error" chip while the tooltip, which rightly demands both
    // edges at the same step, reported nothing: three parts of the card
    // disagreeing about whether a band exists at all.
    if (def.band) {
      const edges = new Set(
        lines.filter((l) => !l.primary).map((l) => l.field)
      );
      if (!edges.has(def.band.lo) || !edges.has(def.band.hi)) {
        for (let i = lines.length - 1; i >= 0; i--) {
          if (
            lines[i].field === def.band.lo ||
            lines[i].field === def.band.hi
          ) {
            lines.splice(i, 1);
          }
        }
      }
    }
    series.push({
      ...def,
      color: seriesPaint(def),
      lines,
      hasData: lines.length > 0,
      visible: !hidden[def.key],
    });
  }

  return { series, windowStart, windowEnd, zoomed };
}

/** Every plotted point of one field, across the segments holes broke it
 * into. A field is one trace to every caller; that it may be drawn as
 * several paths is a rendering detail. */
function fieldPoints(s, field) {
  const out = [];
  for (const line of s.lines || []) {
    if (line.field === field) out.push(...line.points);
  }
  return out;
}

/** One representative line per NAMED non-primary trace, in draw order.
 *
 * Two collapses, both because a reader counts traces by name and not by
 * path. `lines` may hold several segments of one field, because a hole
 * breaks a field into several paths; and a band's two edges are one
 * envelope with one name.
 *
 * Every caller that names traces goes through here — this card's per-trace
 * legend chips, its tooltip, and equally a legend that draws ONE chip per
 * series and lists the rest in that chip's title. Iterating `lines`
 * directly instead would name a gapped zone three times and a band twice.
 */
function extraFields(s) {
  const band = s && s.band;
  const seen = new Set();
  const out = [];
  for (const line of (s && s.lines) || []) {
    if (line.primary) continue;
    const key =
      band && (line.field === band.lo || line.field === band.hi)
        // A Symbol, never a string: a de-duplication key that cannot
        // collide with a field name, whatever a later series calls its
        // fields.
        ? BAND_TRACE_KEY
        : line.field;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(line);
  }
  return out;
}

/** The sentence a trace needs on hover, or "" when its name is enough.
 *
 * Only the expected-error band has one: "Upper floor" explains itself, a
 * dashed pair hugging the tank curve does not. Keyed off the series
 * definition beside `lineLabel()`, so anywhere a trace can be named the
 * explanation can be asked for too.
 */
function lineNote(def, line) {
  const band = def && def.band;
  if (
    band &&
    band.noteKey &&
    line &&
    (line.field === band.lo || line.field === band.hi)
  ) {
    const key = def.dhwBandFloored
      ? "series.dhw_band_note_floored"
      : band.noteKey;
    return L(key);
  }
  return "";
}

/** The point of `field` nearest `t`, or null when the field has none. */
function nearestPoint(s, field, t) {
  let best = null;
  let bestDt = Infinity;
  for (const p of fieldPoints(s, field)) {
    const dt = Math.abs(p.t - t);
    if (dt < bestDt) {
      bestDt = dt;
      best = p;
    }
  }
  return best;
}

/** What one trace inside a series is called.
 *
 * A series can carry several lines — the house-temperature series draws the
 * whole-house room average solid and the two zones dashed — and every one of
 * them needs its own name. The lower zone gets a second name when nothing
 * measures it, so a modelled trace is never mistaken for a reading.
 */
function lineLabel(def, line, isLowerModelled) {
  if (!line || line.primary) return L(def.labelKey);
  if (line.field === "lower" && isLowerModelled()) {
    return L("series.lower_floor_modelled");
  }
  return L(line.labelKey || def.labelKey);
}

/** The one tooltip row for a series' expected-error band, if it has one
 * and both edges are present at the same step.
 *
 * Stated as a single ± figure because that is the one number the pair
 * carries. Half an envelope says nothing, and two halves taken from
 * different steps say something untrue, so both must come from the same
 * step or there is no row at all.
 */
function bandRow(s, t, unit) {
  if (!s.band) return [];
  // Anchor to the tank sample the tooltip is reading. A probe overlay
  // omits extras at that t; snapping the dashes to the next step would
  // put a forecast envelope on a measurement.
  const mid = nearestPoint(s, s.field, t);
  if (!mid) return [];
  const lo = nearestPoint(s, s.band.lo, mid.t);
  const hi = nearestPoint(s, s.band.hi, mid.t);
  if (!lo || !hi || lo.t !== mid.t || hi.t !== mid.t) return [];
  return [
    {
      color: s.color,
      label: L(s.band.labelKey),
      value: (hi.v - lo.v) / 2,
      prefix: "\u00b1",
      dashed: true,
      unit,
      t: hi.t,
      field: s.band.hi,
    },
  ];
}

// ---- PlanSource -----------------------------------------------------------
// What the card knows about the plan sensors: which entities they are, what
// they publish, and the memos that make asking cheap. Reads `host.hass` and
// `host.config` and nothing else on the host; owns no DOM and renders
// nothing. The first collaborator out of the god class (PR 1 of #136).
class PlanSource {
  constructor(host) {
    this.host = host;
    // Entity discovery: the sensor found for each plan kind, kept while it
    // still exists (`resolveEntity`).
    this.resolvedCache = null;
    // Headline sensors: id per suffix, and the `sensor.` count a miss was
    // recorded at, so a late-arriving backend is still found without
    // rescanning every state batch (`statEntity`, `sensorCount`).
    this.statCache = null;
    this.statMissAt = null;
    this.sensorCountFor = null;
    this.sensorCountN = 0;
  }

  get hass() {
    return this.host.hass;
  }

  get config() {
    return this.host.config;
  }

  awaySignature() {
    return [
      ["switch.heat_pump_optimizer_away", "switch.", "_away"],
      ["datetime.heat_pump_optimizer_away_return", "datetime.", "_away_return"],
      ["binary_sensor.heat_pump_optimizer_away_mode", "binary_sensor.", "_away_mode"],
    ]
      .map(([pinned, prefix, suffix]) => {
        const id = this._findPinnedEntity(pinned, prefix, suffix);
        const st = id && this.hass && this.hass.states[id];
        return st ? `${id}:${st.state}:${st.last_updated || ""}` : `${id || "-"}:-`;
      })
      .join(",");
  }

  _findPinnedEntity(pinnedId, domainPrefix, uniqueSuffix) {
    const states = (this.hass && this.hass.states) || {};
    if (states[pinnedId]) return pinnedId;
    for (const [id, st] of Object.entries(states)) {
      if (!id.startsWith(domainPrefix)) continue;
      const uid = String((st && st.attributes && st.attributes.unique_id) || "");
      if (uid.endsWith(uniqueSuffix)) return id;
    }
    return null;
  }

  awayStripHtml() {
    const page = this.host.dialog.activePage();
    if (!this.host.dialog.expanded || page !== "plan") {
      return "";
    }
    const swId = this._findPinnedEntity(
      "switch.heat_pump_optimizer_away", "switch.", "_away"
    );
    if (!swId) return "";
    const entityOn = String(this.hass.states[swId].state) === "on";
    if (this.host._awayOptimisticActive === entityOn) {
      this.host._awayOptimisticActive = undefined;
    }
    const swOn =
      this.host._awayOptimisticActive === undefined
        ? entityOn
        : this.host._awayOptimisticActive;
    const dtId = this._findPinnedEntity(
      "datetime.heat_pump_optimizer_away_return", "datetime.", "_away_return"
    );
    const binId = this._findPinnedEntity(
      "binary_sensor.heat_pump_optimizer_away_mode", "binary_sensor.", "_away_mode"
    );
    const resolved = binId && String(this.hass.states[binId].state) === "on";
    let html = `<div class="away-strip"><label><input type="checkbox" data-away-toggle${
      swOn ? " checked" : ""
    }> ${esc(L("away.toggle"))}</label>`;
    if (swOn) {
      const raw = dtId ? this.hass.states[dtId].state : "";
      const iso = raw && raw !== "unknown" && raw !== "unavailable" ? raw : "";
      html += `<label>${esc(L("away.return"))} <input type="datetime-local" data-away-return value="${esc(
        iso.replace("Z", "").slice(0, 16)
      )}"></label>`;
    }
    if (resolved && !swOn) {
      html += `<div data-away-status>${esc(L("away.status_presence"))}</div>`;
    }
    return `${html}</div>`;
  }

  bindAwayStrip(root) {
    const hass = this.hass;
    const call =
      hass && typeof hass.callService === "function"
        ? hass.callService.bind(hass)
        : null;
    const toggle =
      root.querySelector("[data-away-toggle]") ||
      root.querySelector(".away-strip input[type=\"checkbox\"]");
    if (toggle) {
      toggle.addEventListener("click", (ev) => ev.stopPropagation());
      toggle.addEventListener("change", (ev) => {
        ev.stopPropagation();
        this.host._awayOptimisticActive = !!toggle.checked;
        if (call) {
          call("heatpump_optimizer", "set_away", {
            active: !!toggle.checked,
          });
        }
        this.host.renderForced();
      });
    }
    const ret =
      root.querySelector("[data-away-return]") ||
      root.querySelector(".away-strip input[type=\"datetime-local\"]");
    if (ret) {
      ret.addEventListener("click", (ev) => ev.stopPropagation());
      ret.addEventListener("change", (ev) => {
        ev.stopPropagation();
        if (call) {
          call("heatpump_optimizer", "set_away", {
            return_time: ret.value || "",
          });
        }
      });
    }
  }

  // Resolve which entity to read for a plan kind ("space" | "dhw").
  //
  // Entity ids are not a stable contract: they are derived from the device
  // name and the user can rename them. So the configured id wins if it exists,
  // otherwise fall back to discovering the sensor that advertises the matching
  // `plan_kind` attribute, and finally to a naming-convention match for
  // integration versions predating that attribute.
  resolveEntity(kind) {
    const cfg = this.config;
    const configured =
      kind === "space"
        ? cfg.space_entity
        : kind === "dhw"
        ? cfg.dhw_entity
        : cfg.solar_entity;
    if (!this.hass || !this.hass.states) return configured;
    const states = this.hass.states;
    if (states[configured]) return configured;

    if (!this.resolvedCache) this.resolvedCache = {};
    const cached = this.resolvedCache[kind];
    if (cached && states[cached]) return cached;

    const suffixes =
      kind === "space" || kind === "dhw"
        ? PLAN_ID_SUFFIXES[kind]
        : ["solar_irradiance"];
    let byMarker = null;
    let bySuffix = null;
    for (const id of Object.keys(states).sort()) {
      if (!id.startsWith("sensor.")) continue;
      const attrs = states[id].attributes || {};
      if (attrs.plan_kind === kind) {
        byMarker = id;
        break;
      }
      if (bySuffix === null && suffixes.some((s) => id.endsWith(s))) {
        bySuffix = id;
      }
    }
    const found = byMarker || bySuffix;
    if (found) {
      this.resolvedCache[kind] = found;
      return found;
    }
    return configured;
  }

  stateOf(entityId) {
    if (!this.hass || !this.hass.states) return undefined;
    return this.hass.states[entityId];
  }

  forecast(entityId) {
    const st = this.stateOf(entityId);
    if (!st || st.state === "unavailable" || st.state === "unknown") return null;
    const attrs = st.attributes || {};
    let fc = attrs.forecast;
    if (typeof fc === "string") {
      try {
        fc = JSON.parse(fc);
      } catch (e) {
        return null;
      }
    }
    if (!Array.isArray(fc)) return null;
    return fc;
  }

  /** A channel's forecast, or [] -- the same reading `forecast` gives
   * (#139): an unavailable or unknown sensor has no forecast, whatever its
   * attribute still holds, and a forecast published as a JSON string is a
   * forecast. The lanes, the edit bounds, the cost delta and the apply
   * payload used to read the attribute raw, so a sensor that had gone
   * unavailable was "no plan" to the chart and "a plan" to the editor. */
  forecastOf(channel) {
    return this.forecast(this.resolveEntity(channel)) || [];
  }

  attr(name, fallback) {
    const st = this.stateOf(this.resolveEntity("space"));
    const raw = ((st && st.attributes) || {})[name];
    // `Number(null)` is 0, and 0 is finite -- so without this guard an
    // attribute the coordinator published as None would read as a real
    // measurement of zero rather than "not known", silently producing a 0 °C
    // comfort target or a hot water ceiling of nothing.
    if (raw === null || raw === undefined || raw === "") return fallback;
    const value = Number(raw);
    return Number.isFinite(value) ? value : fallback;
  }

  /** A plan-sensor attribute as-is, for the ones that are not numbers. */
  attrRaw(name, fallback) {
    const st = this.stateOf(this.resolveEntity("space"));
    const raw = ((st && st.attributes) || {})[name];
    return raw === null || raw === undefined ? fallback : raw;
  }

  woodFuel() {
    const raw = this.attrRaw("wood_fuel", null);
    return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
  }

  showWoodLane() {
    const f = this.woodFuel();
    if (!f) return false;
    if (f.show_whatif) return true;
    return Array.isArray(f.slots) && f.slots.length > 0;
  }

  woodAlertHtml() {
    const f = this.woodFuel();
    if (!f || !f.cheaper) return "";
    // Styled by `.wood-alert` in cardStyleBlock: the warning role's stripe
    // over its own surface, with the ink paired to that surface (R5-D4-01,
    // #1318: text left to the ambient page colour read 1.21:1).
    return `<div class="wood-alert" role="status">${esc(
      L("wood.alert")
    )}</div>`;
  }

  /** The manual override the integration is currently honouring, if any.
   *
   * Published by both plan sensors, so either will do; the space sensor is the
   * one the rest of the card already resolves.
   */
  manualOverride() {
    for (const which of ["space", "dhw"]) {
      const st = this.stateOf(this.resolveEntity(which));
      const info = ((st && st.attributes) || {}).manual_override;
      if (info && info.active) return info;
    }
    return null;
  }

  /** The currency a money figure is in: the card's one resolver (#1657).
   *
   * Nothing in this card converts, so what denominates the numbers leads:
   * `own`, a figure's own declared unit, then the currency the integration
   * publishes on the plan sensors (the price feed's). A card-config
   * `currency:` and Home Assistant's own only fill in where the integration
   * publishes none; a config value that led relabelled un-converted prices.
   */
  currency(own) {
    const hass = this.hass || {};
    return (
      own ||
      this.attrRaw("currency", null) ||
      this.config.currency ||
      (hass.config && hass.config.currency) ||
      "SEK"
    );
  }

  /** "SEK/kWh", "EUR/kWh", ... from the resolved currency. */
  priceUnit() {
    return `${this.currency()}/kWh`;
  }

  /** The unit a series renders with. Only the price unit is dynamic: its
   * currency comes from the config, the plan sensor or Home Assistant. */
  seriesUnit(def) {
    if (def.unitKey) return `${this.currency()}${L(def.unitKey)}`;
    return def.axis === "price" ? this.priceUnit() : def.unit;
  }

  /** True when the lower zone has no thermometer of its own.
   *
   * Read from the published `setup_topology` slots rather than guessed: the
   * integration already says there which sensor slots are filled, so the
   * chart's label and the setup page cannot disagree. Unknown topology
   * claims nothing — a missing attribute is not evidence of a missing
   * sensor.
   */
  lowerFloorModelled() {
    const topo = this.attrRaw("setup_topology", null);
    const slots = topo && Array.isArray(topo.slots) ? topo.slots : null;
    if (!slots) return false;
    const slot = slots.find(
      (x) => x && x.key === "lower_floor_temp_entity"
    );
    return !!slot && !slot.entity;
  }

  /** True when the published topology says the install has no hot water.
   *
   * `setup_topology.dhw` is the backend's `dhw_enabled`. Unpublished topology
   * claims nothing, so the hot-water controls stay as they were
   * (R11-D12-apply-schedule-dhw).
   */
  hotWaterAbsent() {
    const topo = this.attrRaw("setup_topology", null);
    return !!topo && topo.dhw === false;
  }

  /** Timestamp from which the plan's prices are the learned prior, or null. */
  estimatedPricesFrom() {
    const spFc = this.forecast(this.resolveEntity("space")) || [];
    const dhwFc = this.forecast(this.resolveEntity("dhw")) || [];
    const fc = spFc.length ? spFc : dhwFc;
    for (const p of fc) {
      if (p.price_known === false) {
        const t = Date.parse(p.t);
        return Number.isNaN(t) ? null : t;
      }
    }
    return null;
  }

  /** The empty state the card and the dialog's Plan page both show while
   * there is no plan to draw: the one line, then `diagnose` for each plan
   * kind. One owner, because the two call sites used to spell the same three
   * lines twice (ARCH2-s5 C4). */
  noPlanHtml() {
    return `<div class="empty">${L("errors.no_plan_data")}<br>
      ${this.diagnose("space")}<br>
      ${this.diagnose("dhw")}</div>`;
  }

  // Explain precisely why a plan is missing. "Waiting for an entity" is not
  // actionable when the real problem is that the entity is named something
  // else, so distinguish not-found from present-but-empty.
  diagnose(kind) {
    const id = this.resolveEntity(kind);
    const label = L(kind === "space" ? "errors.diag_space" : "errors.diag_dhw");
    const st = this.stateOf(id);
    if (!st) {
      return L("errors.diag_not_found", { label, id: esc(id), kind });
    }
    if (st.state === "unavailable" || st.state === "unknown") {
      return L("errors.diag_unavailable", {
        label,
        id: esc(id),
        state: esc(st.state),
      });
    }
    const fc = this.forecast(id);
    if (!fc) {
      return L("errors.diag_no_forecast", { label, id: esc(id) });
    }
    if (!fc.length) {
      return L("errors.diag_empty_forecast", { label, id: esc(id) });
    }
    return L("errors.diag_out_of_window", {
      label,
      id: esc(id),
      n: fc.length,
    });
  }

  /** The state object of a headline sensor, found by id suffix and cached.
   *
   * The savings/score/narrative sensors publish no `plan_kind`-style marker,
   * so the suffix — which has_entity_name keeps stable under any device
   * name — is the discovery contract.
   *
   * They also share a device with the plan sensors, which means they share
   * an entity-id prefix. Deriving the stat id from the RESOLVED plan sensor
   * (config first, then plan_kind discovery — `resolveEntity()` already owns
   * that) is both cheap and scoped to this card's config entry; a global
   * scan could bind the headline to another entry's — or a foreign
   * integration's — sensors. The scan survives only as a fallback for
   * hand-renamed stat entities, never for a DERIVE_ONLY_SUFFIXES one, and
   * its result is cached even when it is a miss: the negative cache is
   * keyed to the number of `sensor.` ids, so a late-arriving backend is
   * still found without rescanning every state batch.
   */
  statEntity(suffix) {
    const states = this.hass && this.hass.states;
    if (!states) return null;
    if (!this.statCache) this.statCache = {};
    if (!this.statMissAt) this.statMissAt = {};
    const cached = this.statCache[suffix];
    if (cached && states[cached]) return states[cached];

    // #1227 renamed four of these ids for new installs; an existing install
    // keeps its pre-#1227 registry id. Try the current suffix, then the
    // legacy one, on the derivation path and in the scan alike.
    const candidates = [suffix];
    if (LEGACY_STAT_SUFFIXES[suffix]) {
      candidates.push(LEGACY_STAT_SUFFIXES[suffix]);
    }

    for (const cand of candidates) {
      for (const kind of ["space", "dhw"]) {
        const planId = this.resolveEntity(kind);
        if (!planId || !states[planId]) continue;
        for (const planSuffix of PLAN_ID_DERIVE[kind]) {
          if (!planId.endsWith(planSuffix)) continue;
          const candidate = planId.slice(0, -planSuffix.length) + cand;
          if (states[candidate]) {
            this.statCache[suffix] = candidate;
            delete this.statMissAt[suffix];
            return states[candidate];
          }
        }
      }
    }

    if (DERIVE_ONLY_SUFFIXES.has(suffix)) return null;
    const count = this.sensorCount(states);
    if (this.statMissAt[suffix] === count) return null;
    // Sorted iteration makes a tie deterministic, the same choice
    // `resolveEntity()` makes.
    for (const cand of candidates) {
      for (const id of Object.keys(states).sort()) {
        if (!id.startsWith("sensor.") || !id.endsWith(cand)) continue;
        this.statCache[suffix] = id;
        delete this.statMissAt[suffix];
        return states[id];
      }
    }
    this.statMissAt[suffix] = count;
    return null;
  }

  /** How many `sensor.` entity ids this state batch holds.
   *
   * Memoized per batch object — hass replaces `states` wholesale on every
   * update, so object identity is the batch's identity. This is what the
   * negative cache above is keyed to.
   */
  sensorCount(states) {
    if (this.sensorCountFor !== states) {
      let n = 0;
      for (const id of Object.keys(states)) {
        if (id.startsWith("sensor.")) n++;
      }
      this.sensorCountFor = states;
      this.sensorCountN = n;
    }
    return this.sensorCountN;
  }

  /** A headline sensor's state as a finite number, or null. */
  statNumber(suffix) {
    const st = this.statEntity(suffix);
    if (!st || st.state === "unavailable" || st.state === "unknown") {
      return null;
    }
    const v = Number(st.state);
    return Number.isFinite(v) ? v : null;
  }
}

// ---- HistorySource ----------------------------------------------------------
// The recorded past behind the plan chart (the owner's pan-back request).
// The plan sensors deliberately keep their forecasts out of the recorder, so
// there is no history of what the plan used to SAY -- but the actuals the
// plan was made against are ordinary recorded sensors, and Home Assistant's
// history API serves them. This collaborator owns that read: which entities
// carry the actuals, the lazy 12 h fetch windows the pan enters, the
// forecast-shaped overlays the chart's own series machinery then draws, and
// the degradation when the recorder answers nothing.
//
// The past is drawn to look like the plan (tvofi, 2026-09-26): every
// recorded field is put on the plan's own step grid, so it takes the same
// series, style and scale as the forecast beside it. A recorded state holds
// until the next one -- the recorder writes only on CHANGE -- so a stable
// stretch is a held value, not a gap; a power step is the time-weighted mean
// of what was recorded across it, the energy a plan bar means; and a step is
// a hole only when its sensor was unavailable for the whole of it.
//
// Uses `host.plan` (entity resolution), `host.hass` (callApi) and the host
// contract `renderForced()`. The VIEW is not consulted: the host hands
// `leftBound()` to `view.apply` and calls `ensure()` with the window it got
// back, which keeps the pan machinery in one place.
class HistorySource {
  constructor(host) {
    this.host = host;
    // Epoch-aligned 12 h chunk index -> "loading" | "loaded". A chunk is
    // fetched at most once per session; "loading" is what dedups the render
    // storm a mid-drag pan would otherwise cause.
    this.chunks = new Map();
    // Every chunk that has ever landed: the grid is drawn over these only,
    // and a live-edge refetch in flight does not blank the one it replaces.
    this.covered = new Set();
    // Set when a fetched window came back with no states for ANY entity, or
    // the API refused: there is no recorded past to show, and no point
    // asking again. The view's left bound returns to the live edge, which
    // is the snap-back.
    this.unavailable = false;
    // Fetches in flight, for the loading note.
    this.loading = 0;
    // Bumped by `disconnect`; a fetch that lands after it belongs to a
    // card that is gone and must not render.
    this.generation = 0;
    // The recorded samples per plan field (HISTORY_FIELDS), time-sorted
    // {t, v}, v null where the sensor was unavailable. Bumping `version`
    // invalidates the memoized grid.
    this.log = {};
    this.version = 0;
    this.memo = null;
    // The actioned record, STATE-first (the owner's correction on #1286):
    // one log entry per recorded row of heat_pump_action, mode from the
    // state and power_kw from the attributes when that attribute exists
    // at all. The mode band and the tooltip key on this; the past slot
    // bars (the power fields, `absorb`) are what installs without the
    // power attribute must be able to live without.
    this.actionLog = [];
    // The live edge the newest chunk was fetched through, so a
    // long-lived dashboard can notice the seam going stale.
    this.fetchedThrough = null;
    this.askedThrough = 0;
    this.seen = new Set();
    this.loadedAny = false;
  }

  /** hass.callApi when the host has one, else null. */
  api() {
    const hass = this.host.hass;
    return hass && typeof hass.callApi === "function" ? hass.callApi : null;
  }

  /** The leftmost instant the view may be panned to, or null to keep the
   * default (forward-only) floor. Optimistic by design: the bound extends
   * as soon as a callApi exists, the chunks fetch when the pan actually
   * enters them, and an empty recorder snaps the bound back to now. */
  leftBound() {
    if (!this.api() || this.unavailable) return null;
    return Date.now() - HISTORY_SPAN_MS;
  }

  /** The optimizer's own actual-carrying sensors, resolved the way the
   * headline stats are: derive from the RESOLVED plan sensor's prefix
   * (has_entity_name keeps `_plan_space_heating` / `_plan_dhw_heating` stable
   * under any device name, with the pre-#1333 suffixes as the legacy
   * fallback), then fall back to a sorted scan for hand-renamed entities. The
   * solar entity is the one the plan source already resolves -- config,
   * plan_kind marker, then suffix. Each suffix is tried in its current form
   * and then its pre-#1227 one (LEGACY_STAT_SUFFIXES): the price sensor's
   * rename reached new installs only, so an older install's price was never
   * asked for and the past had no price at all. */
  entityIds() {
    const plan = this.host.plan;
    const states = (this.host.hass && this.host.hass.states) || {};
    const ids = { solar: plan.resolveEntity("solar") || null };
    // The suffix scan is the risky path: it will happily name a FOREIGN
    // sensor that merely shares a suffix -- someone else's boiler helper,
    // a hand-rolled template -- and the card would then draw another
    // integration's history as this pump's own record. So a scan hit must
    // also look like OUR sensor in the live state's own shape (the
    // device_class / options / unit sensor.py publishes); the prefix
    // derivation needs no such check, because it is keyed on OUR resolved
    // plan sensor and renames travel with the device. The two optional
    // probes have no shape a foreign thermometer lacks, so they are never
    // scanned for.
    const temp = (a) => !!a && a.device_class === "temperature";
    const shapes = {
      _indoor_temperature_optimizer: temp,
      _outdoor_temperature_optimizer: temp,
      _cost_current_electricity_price: (a) =>
        !!a && typeof a.unit_of_measurement === "string" &&
        a.unit_of_measurement.endsWith("/kWh"),
      _heat_pump_action: (a) =>
        !!a && Array.isArray(a.options) && a.options.includes("pre_heat"),
    };
    const derive = (suffix) => {
      const forms = [suffix].concat(LEGACY_STAT_SUFFIXES[suffix] || []);
      for (const form of forms) {
        for (const kind of ["space", "dhw"]) {
          const planId = plan.resolveEntity(kind);
          if (!planId) continue;
          for (const planSuffix of PLAN_ID_DERIVE[kind]) {
            if (!planId.endsWith(planSuffix)) continue;
            const candidate = planId.slice(0, -planSuffix.length) + form;
            if (states[candidate]) return candidate;
          }
        }
      }
      if (!shapes[suffix]) return null;
      for (const form of forms) {
        for (const id of Object.keys(states).sort()) {
          if (!id.startsWith("sensor.") || !id.endsWith(form)) continue;
          if (shapes[suffix](((states[id] || {}).attributes) || {})) return id;
        }
      }
      return null;
    };
    ids.indoor = derive("_indoor_temperature_optimizer");
    ids.outdoor = derive("_outdoor_temperature_optimizer");
    ids.price = derive("_cost_current_electricity_price");
    ids.action = derive("_heat_pump_action");
    ids.tank = derive("_dhw_temperature");
    ids.lower = derive("_lower_floor_temperature");
    return ids;
  }

  /** Fetch every unfetched chunk overlapping [viewStart, liveEdge), capped
   * at the 48 h span. Called from `_buildSeries`, so a pan that enters new
   * territory fetches it on the render the pan itself caused. */
  ensure(viewStart, liveEdge) {
    if (!this.api() || this.unavailable) return;
    if (!(viewStart < liveEdge)) return;
    this.prune(liveEdge);
    // The live edge moves, and the chunk that contains it was fetched
    // THROUGH the live edge of that moment. A card left open on a wall
    // dashboard would otherwise hold the last recorded value across a seam
    // that widens until the next chunk, so once that chunk is a plan step
    // behind the clock it is fetched again (the sample dedup makes the
    // refetch additive, never duplicating).
    // Keyed on the edge the live chunk was ASKED through, not on what has
    // landed: an older chunk landing first must not read as a stale one.
    if (this.askedThrough && liveEdge - this.askedThrough >= PLAN_STEP_MS) {
      const stale = Math.floor((this.askedThrough - 1) / HISTORY_CHUNK_MS);
      if (this.chunks.get(stale) === "loaded") this.chunks.delete(stale);
    }
    const lo = Math.max(viewStart, liveEdge - HISTORY_SPAN_MS);
    const first = Math.floor(lo / HISTORY_CHUNK_MS);
    const last = Math.floor((liveEdge - 1) / HISTORY_CHUNK_MS);
    for (let chunk = first; chunk <= last; chunk++) {
      if (this.chunks.has(chunk)) continue;
      this.chunks.set(chunk, "loading");
      if (chunk === last) this.askedThrough = liveEdge;
      this.fetchChunk(chunk, liveEdge);
    }
  }

  /** Drop what the pan can no longer reach (D9-s2-01). `ensure` never asks
   * for a chunk wholly older than `now - HISTORY_SPAN_MS`, so a card left
   * open on a wall dashboard would otherwise keep every chunk, row and
   * dedup key it ever fetched. Each series keeps its last row before the
   * cut: a recorded state holds until the next one, so that row is the
   * value (or the mode, `actionRuns`) still in force at the window's left
   * edge. */
  prune(now) {
    const cut = Math.floor((now - HISTORY_SPAN_MS) / HISTORY_CHUNK_MS);
    for (const chunk of [...this.chunks.keys()]) {
      if (chunk < cut) this.chunks.delete(chunk);
    }
    for (const chunk of [...this.covered]) {
      if (chunk < cut) this.covered.delete(chunk);
    }
    const cutMs = cut * HISTORY_CHUNK_MS;
    // `rows` is time-sorted; the kept slice starts at the last row before
    // the cut, or at 0 when no row is older than it.
    const keep = (rows) => {
      let at = 0;
      while (at + 1 < rows.length && rows[at + 1].t < cutMs) at += 1;
      return rows[at] && rows[at].t < cutMs ? rows.slice(at) : rows;
    };
    let dropped = false;
    for (const field of Object.keys(this.log)) {
      const kept = keep(this.log[field]);
      if (kept.length !== this.log[field].length) dropped = true;
      this.log[field] = kept;
    }
    this.actionLog.sort((a, b) => a.t - b.t);
    const actions = keep(this.actionLog);
    if (actions.length !== this.actionLog.length) dropped = true;
    this.actionLog = actions;
    if (!dropped) return;
    this.seen = new Set();
    for (const [field, rows] of Object.entries(this.log)) {
      for (const row of rows) this.seen.add(`${field}:${row.t}`);
    }
    for (const row of this.actionLog) this.seen.add(`mode:${row.t}`);
    this.version += 1;
  }

  async fetchChunk(chunk, liveEdge) {
    const gen = this.generation;
    const callApi = this.api();
    const start = Math.max(chunk * HISTORY_CHUNK_MS, liveEdge - HISTORY_SPAN_MS);
    const end = Math.min((chunk + 1) * HISTORY_CHUNK_MS, liveEdge);
    this.loading += 1;
    const finish = () => {
      this.loading -= 1;
      if (gen !== this.generation) return;
      // A forced render, not a plain one: the fetched samples are new data
      // the render signature does not know about.
      this.host.renderForced();
    };
    try {
      const ids = this.entityIds();
      const per = { action: [] };
      const numeric = ["indoor", "outdoor", "price", "solar", "tank", "lower"]
        .filter((key) => !!ids[key]);
      for (const key of numeric) per[key] = [];
      if (numeric.length) {
        // States, not statistics: the plan chart plots point series, and a
        // mean/min/max bucket is a different claim. The numeric entities
        // need nothing but state and timestamp, so the call is lean --
        // `minimal_response&no_attributes` drops the attributes the
        // recorder writes on every state.
        const res = await callApi(
          "GET",
          historyPath(start, end, numeric.map((key) => ids[key]), true)
        );
        // Keyed by entity_id, never by position: HA drops an entity with
        // no rows in the window from the list, so the i-th list is the
        // i-th entity only while every entity recorded something (bug 7:
        // the indoor trace drew the outdoor sensor). The first row of each
        // list carries its entity_id even under minimal_response.
        const byId = new Map(
          (res || []).map((rows) => [((rows || [])[0] || {}).entity_id, rows])
        );
        for (const key of numeric) per[key] = byId.get(ids[key]) || [];
      }
      if (ids.action) {
        // The action entity is the exception: its power lives in an
        // ATTRIBUTE (power_kw), so this one call carries attributes and is
        // kept apart from the lean numeric call rather than fattening it.
        // historyPath opts it out of HA's significant_changes_only default,
        // under which a row whose mode did not change -- power_kw moving
        // alone -- is never served and the drawn power froze at the last
        // mode change (bug 7).
        const res = await callApi(
          "GET",
          historyPath(start, end, [ids.action], false)
        );
        per.action = (res && res[0]) || [];
      }
      const any = Object.values(per).some((rows) => rows.length);
      if (!any) {
        // Nothing recorded for any entity in the window: the recorder is
        // off, the entities are excluded, or the past was purged. One
        // answer, not one per chunk.
        this.unavailable = true;
        this.chunks.clear();
        finish();
        return;
      }
      this.absorb(per);
      this.chunks.set(chunk, "loaded");
      this.covered.add(chunk);
      this.loadedAny = true;
      this.fetchedThrough = Math.max(this.fetchedThrough || 0, end);
    } catch (e) {
      this.unavailable = true;
      this.chunks.clear();
    }
    finish();
  }

  /** Log HA history rows per plan field (HISTORY_FIELDS). Each entity
   * samples at its own timestamps and is held only against itself -- a
   * temperature is never held forward to the next sample of a DIFFERENT
   * sensor. An unavailable/unknown state is logged as a hole (null), never
   * dropped and never read as zero -- the v5.2.0 rule. */
  absorb(per) {
    const num = (v) => {
      if (v === null || v === undefined || v === "") return null;
      const n = Number(v);
      return Number.isFinite(n) ? n : null;
    };
    const missing = (row) =>
      row.state === "unavailable" || row.state === "unknown";
    const add = (field, rows, valueOf) => {
      const log = this.log[field] || (this.log[field] = []);
      for (const row of rows || []) {
        const t = Date.parse(row.last_updated || row.last_changed);
        if (Number.isNaN(t)) continue;
        const key = `${field}:${t}`;
        if (this.seen.has(key)) continue;
        this.seen.add(key);
        log.push({ t, v: missing(row) ? null : valueOf(row) });
      }
      log.sort((a, b) => a.t - b.t);
    };
    for (const [field, , source] of HISTORY_FIELDS) {
      if (source) add(field, per[source], (r) => num(r.state));
    }
    // The recorded past's slot bars, split the way the plan's are (bug 7):
    // hot_water is the tank's run, every other heating mode the house's,
    // each at the row's power_kw; a mode that is not heating draws zero on
    // both. power_kw is the whole commanded draw, so a step that ran both
    // circuits under a space mode lands on the space series entire. A row
    // without the attribute draws nothing -- an install that records no
    // power has no height to show, and a zero there would be invented --
    // while an unavailable row is still the hole that ends a bar.
    const powered = (per.action || []).filter(
      (r) => missing(r) || (r.attributes || {}).power_kw !== undefined
    );
    const kwIf = (r, on) => (on ? num(r.attributes.power_kw) : 0);
    add("space_power", powered, (r) =>
      kwIf(r, ACTION_HEATING_MODES.has(r.state) && r.state !== "hot_water"));
    add("dhw_power", powered, (r) => kwIf(r, r.state === "hot_water"));
    // STATE-first: the mode log is the actioned record proper, and it does
    // not care whether the power attribute exists. The recorder writes one
    // row per state OR attribute change, so the same mode arrives many
    // times while only power_kw moves -- every row is logged, and
    // `actionRuns` is where the repetition collapses.
    for (const row of per.action || []) {
      const t = Date.parse(row.last_updated || row.last_changed);
      if (Number.isNaN(t)) continue;
      const key = `mode:${t}`;
      if (this.seen.has(key)) continue;
      this.seen.add(key);
      this.actionLog.push({
        t,
        mode: missing(row) ? null : row.state,
        power: num((row.attributes || {}).power_kw),
      });
    }
    this.version += 1;
  }

  /** The actioned runs: the pump's mode, forward-filled between state
   * changes (a mode holds until the next recorded change -- that IS the
   * recorder's semantics) and joined across chunk boundaries, where the
   * same unchanged mode arrives once per chunk. The last run extends to
   * the live edge the newest chunk was fetched through. */
  actionRuns() {
    if (!this.actionLog.length) return [];
    const log = [...this.actionLog].sort((a, b) => a.t - b.t);
    const through = Math.max(
      this.fetchedThrough || 0,
      log[log.length - 1].t
    );
    const runs = [];
    for (let i = 0; i < log.length; i++) {
      const row = log[i];
      if (row.mode === null) continue;
      const stop = i + 1 < log.length ? log[i + 1].t : Math.max(through, row.t);
      const last = runs[runs.length - 1];
      if (last && last.mode === row.mode && row.t - last.end <= 1) {
        last.end = stop;
      } else {
        runs.push({ start: row.t, end: stop, mode: row.mode });
      }
    }
    return runs;
  }

  /** The mode the pump was in at `t`, or null -- the tooltip's
   * state-first reading of the actioned record. */
  modeAt(t) {
    for (const run of this.actionRuns()) {
      if (t >= run.start && t < run.end) return run.mode;
    }
    return null;
  }

  /** The overlays `_buildSeries` merges into its inputs, or null while no
   * chunk has landed: one forecast-shaped point per plan step of every
   * covered chunk, up to the live edge fetched through, carrying the fields
   * whose sensors speak for that step (`partial`: a field the point lacks
   * is not evidence of a hole, see buildSeries). Memoized per absorb. */
  overlays() {
    if (!this.loadedAny) return null;
    const key = `${this.version}:${this.fetchedThrough}`;
    if (this.memo && this.memo.key === key) return this.memo.value;
    const out = { space: [], dhw: [], solar: [] };
    for (const chunk of [...this.covered].sort((a, b) => a - b)) {
      const stop = Math.min((chunk + 1) * HISTORY_CHUNK_MS, this.fetchedThrough);
      for (let t = chunk * HISTORY_CHUNK_MS; t < stop; t += PLAN_STEP_MS) {
        const at = { space: {}, dhw: {}, solar: {} };
        for (const [field, array, , mean] of HISTORY_FIELDS) {
          const v = stepValue(this.log[field] || [], t,
            Math.min(t + PLAN_STEP_MS, stop), mean);
          if (v !== undefined) at[array][field] = v;
        }
        for (const array of Object.keys(out)) {
          if (!Object.keys(at[array]).length) continue;
          out[array].push({ t: isoOf(t), partial: true, price_known: true, ...at[array] });
        }
      }
    }
    this.memo = { key, value: out };
    return out;
  }

  /** The status line over the chart: unavailable, or loading (styled by
   * `.hist-note` in cardStyleBlock). */
  noteHtml() {
    if (this.unavailable) {
      return `<div class="hist-note" role="status">${esc(
        L("plan.history_unavailable")
      )}</div>`;
    }
    if (this.loading > 0) {
      return `<div class="hist-note" role="status">${esc(
        L("plan.history_loading")
      )}</div>`;
    }
    return "";
  }

  /** A disconnect invalidates every fetch in flight: the card is gone, and
   * a late answer would render into a detached shadow root. */
  disconnect() {
    this.generation += 1;
    this.loading = 0;
  }
}

// The plan fields the recorded past fills: [field, overlay array, the
// entityIds() key whose state it is, whether a step MEANS it]. `upper` is the
// indoor thermometer itself (UpperFloorTempSensor), so its past is the room's.
// The power fields have no source here: `absorb` derives them from the action
// rows. Power and irradiance are means over the step, as the plan's are -- a
// seconds-long 25 kW row is a sliver of a step's energy, not a bar, and a
// restart's momentary 0 W/m² is not the step's sunshine.
const HISTORY_FIELDS = [
  ["room", "space", "indoor", false],
  ["upper", "space", "indoor", false],
  ["lower", "space", "lower", false],
  ["outdoor", "space", "outdoor", false],
  ["price", "space", "price", false],
  ["space_power", "space", null, true],
  ["dhw_temp", "dhw", "tank", false],
  ["dhw_power", "dhw", null, true],
  ["ghi", "solar", "solar", true],
];

/** The recorded past a plan's series may carry: each overlay point cut to
 * the HISTORY_FIELDS the install's own published plan carries a value for.
 * A sensor the plan does not model is
 * not drawn as a channel the live chart never has (D12 pass 3, P3-G4). Two
 * such: the action rows' power_kw where no DHW plan is published, and a
 * lower-floor probe beside a single-zone plan. */
function pastOfPlan(past, planFc) {
  const fields = HISTORY_FIELDS.map(([field]) => field).filter((field) =>
    planFc.some((p) => p[field] != null));
  return past.map((p) => {
    const q = { t: p.t, partial: p.partial, price_known: p.price_known };
    for (const field of fields) if (field in p) q[field] = p[field];
    return q;
  });
}

/** One plan step [t, end) of a time-sorted {t, v} log. `undefined` when no
 * sample speaks for the step (before the sensor's first row); null -- a
 * hole -- when every sample that does was unavailable; otherwise, with
 * `mean`, the time-weighted mean over the step's known stretch, and
 * without it the value held at the step's middle (a price that steps a
 * minute after the hour is that hour's price), or the first known one
 * inside the step when the middle was a hole. */
function stepValue(log, t, end, mean) {
  const heldAt = (x) => {
    let lo = 0;
    let hi = log.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (log[mid].t <= x) lo = mid + 1;
      else hi = mid;
    }
    return lo - 1;
  };
  let k = Math.max(0, heldAt(t));
  if (k >= log.length || log[k].t >= end) return undefined;
  if (!mean) {
    const m = heldAt((t + end) / 2);
    if (m >= 0 && log[m].v !== null) return log[m].v;
  }
  let first = null;
  let area = 0;
  let span = 0;
  for (; k < log.length && log[k].t < end; k++) {
    const v = log[k].v;
    if (v === null) continue;
    if (first === null) first = v;
    if (!mean) break;
    const a = Math.max(log[k].t, t);
    const b = k + 1 < log.length ? Math.min(log[k + 1].t, end) : end;
    area += v * (b - a);
    span += b - a;
  }
  if (first === null) return null;
  return mean && span > 0 ? area / span : first;
}

/** The ISO string the history API's path and end_time want. */
function isoOf(ms) {
  return new Date(ms).toISOString();
}

/** One history/period query. `lean` adds minimal_response&no_attributes,
 * which is right for every entity whose value is the state and wrong for
 * the action entity, whose power is an attribute -- and whose attribute
 * updates HA's significant_changes_only default would drop, so the
 * attribute-carrying query opts out of it. */
function historyPath(startMs, endMs, ids, lean) {
  const q = [
    `filter_entity_id=${ids.join(",")}`,
    `end_time=${encodeURIComponent(isoOf(endMs))}`,
  ];
  if (lean) q.push("minimal_response", "no_attributes");
  else q.push("significant_changes_only=0");
  return `history/period/${encodeURIComponent(isoOf(startMs))}?${q.join("&")}`;
}

// ---- Chart geometry: screen <-> chart ---------------------------------------
// The chart is drawn in a fixed viewBox and stretched to fit, so screen pixels
// and viewBox units are not interchangeable; these relate the two, and find
// the chart copies inside a root. Pure functions of their arguments.

/** Turn a screen x into a time on the chart's axis.
 *
 * The chart is drawn in a fixed viewBox and stretched to fit, so screen
 * pixels and viewBox units are not interchangeable; the measured width is
 * the only thing that relates them.
 */
function timeAtClientX(svg, clientX, geom) {
  if (!geom || !svg) return null;
  const rect = svg.getBoundingClientRect ? svg.getBoundingClientRect() : null;
  if (!rect || !rect.width) return null;
  const vx = ((clientX - rect.left) / rect.width) * VIEW_W;
  return geom.windowStart + ((vx - geom.plotL) / geom.plotW) *
    (geom.windowEnd - geom.windowStart);
}

/** The chart wrapper owning an element, so each copy finds its own parts. */
function wrapOf(el, root) {
  let node = el;
  while (node && node !== root) {
    if (node.classList && node.classList.contains("chartwrap")) return node;
    node = node.parentNode;
  }
  return null;
}

/** The chart svgs, and only those.
 *
 * The expand button carries an inline `<svg>` icon and sits above the chart
 * in the markup, so `querySelector("svg")` returns an 18px icon rather than
 * the plot. Every chart is wrapped in a `.chartwrap`; the icon is not.
 */
/** The width a chart copy of `host` is actually DRAWN at, in px, or 0 before
 * layout. `expanded` picks the dialog's copy over the tile's.
 *
 * D4-01 (#256) floors the rendered font against this. The floor used to
 * divide by the HOST's rect, which is 26 px wider than the svg inside it
 * (`ha-card`'s border and padding), so it landed at 7.42 px on a phone tile
 * and never at 8. The chart's own box is measured instead: the copy still in
 * the DOM from the previous render, whose CSS box is the one the fresh markup
 * lands in.
 *
 * Before there is any chart -- the very first paint, which in Lovelace's
 * mount order happens before the card is even placed -- the host rect less
 * `ha-card`'s chrome is the best estimate available. `_refitCharts` then
 * corrects it against the real thing, so the constant is a starting guess and
 * never the answer.
 */
function chartWidthPx(host, expanded) {
  const svgs = host && host.shadowRoot ? chartSvgs(host.shadowRoot) : [];
  const svg = svgs[expanded ? 1 : 0];
  if (svg && typeof svg.getBoundingClientRect === "function") {
    const r = svg.getBoundingClientRect();
    if (r && r.width) return r.width;
  }
  if (expanded || !host || !host.getBoundingClientRect) return 0;
  const rect = host.getBoundingClientRect();
  const hostW = rect && rect.width ? rect.width : 0;
  return hostW > CARD_CHROME_PX ? hostW - CARD_CHROME_PX : 0;
}

/** The width the setup diagram is drawn at, in CSS px (D4-01).
 *
 * The row-target floor converts CSS px to viewBox units through the same
 * scale `SetupPage.point` hit-tests with (`SETUP_W / width`), so it measures
 * the same box that method does: the `.setup-svg` still in the DOM from the
 * previous render, whose CSS box is the one the fresh markup lands in.
 * Zero when there is none -- the first paint happens before the diagram is
 * in the document, and `_refitCharts` re-renders it once the browser has a
 * width (the chart's #256 contract).
 */
function setupWidthPx(host) {
  const root = host && host.shadowRoot;
  const svg = root && root.querySelector(".setup-svg");
  if (svg && typeof svg.getBoundingClientRect === "function") {
    const r = svg.getBoundingClientRect();
    if (r && r.width) return r.width;
  }
  return 0;
}

/** The lane geometry of the chart copy `svg` is, for a pointer event on
 * it: a drag on the inline chart must hit-test against the inline chart's
 * margins, not the dialog's (#138). */
function geomOfChart(host, svg) {
  return host.geomAt(chartSvgs(host.shadowRoot).indexOf(svg));
}

function chartSvgs(scope) {
  if (!scope) return [];
  return [...scope.querySelectorAll(".chartwrap svg")];
}

// ---- ViewWindow -----------------------------------------------------------
// The pan/zoom window over the plan (item 23): the user's range, the limits
// the plan allows, the wheel and drag gestures, the zoom buttons, and the
// once-per-frame redraw they share. `range` is null until the user touches a
// control, so an untouched card renders exactly as it did before this
// existed. Uses `host.geomAt()` (the chart geometry, for hit-testing),
// `host.render()` and `host.suppressNextClick()`. The second collaborator
// out of the god class (PR 2 of #136).
class ViewWindow {
  constructor(host) {
    this.host = host;
    // The user's window, {start, span}; `null` means "the default window".
    this.range = null;
    // What the last `apply` recorded: floor, defaultEnd, rightBound,
    // minSpan, maxSpan. Null until the first build.
    this.limits = null;
    // The animation frame a redraw is waiting on (`renderView`).
    this.pendingFrame = 0;
    // The pan gesture in progress, with the window listeners it parked.
    this.panGesture = null;
    // How to cancel the pending frame, whichever timer it is on.
    this.cancelFrame = null;
    this.onWheel = this.onWheel.bind(this);
    this.onPanDown = this.onPanDown.bind(this);
  }

  /** Whether the user has zoomed or panned away from the default window. */
  get zoomed() {
    return this.range !== null;
  }

  /** Move the window to `start` without redrawing, keeping its span: the
   * slot editor's edge auto-pan renders on its own schedule (a full render
   * every tick, mid-gesture) rather than through `renderView`'s frame. */
  setStart(start) {
    const cur = this.current();
    this.range = { start, span: cur.span };
  }

  /** The pan/zoom view dies with the dialog session it belonged to. It used
   * to persist for the lifetime of the card element -- on a wall-mounted
   * dashboard, indefinitely -- so one accidental trackpad pinch or
   * two-finger swipe over the chart quietly capped slot editing at the
   * narrowed window's edge for days, while re-anchoring itself to "now" so
   * it never scrolled out of relevance. A dismissed dialog is a finished
   * session; the next open shows the whole plan. */
  onDialogClosed() {
    this.range = null;
  }

  /** Narrow the default window to the panned/zoomed view, and record its limits.
   *
   * Called on every build so the limits track incoming data: the plan's extent
   * moves forward as new forecasts arrive, and a view clamped against the
   * extent of ten minutes ago would slowly drift out of range.
   *
   * `historyLeft`, when HistorySource offers one, extends the floor the view
   * may be panned LEFT to -- the recorded past, up to 48 h. It is the same
   * optimistic bound the source hands out on every build, so it retracts the
   * moment the recorder answers nothing and the next build's clamp snaps the
   * window back to the live edge.
   *
   * Returns the default window untouched while `range` is null, so a card
   * nobody has interacted with renders exactly as it did before this existed.
   */
  apply(defaultStart, defaultEnd, dataEnd, historyLeft) {
    const defaultSpan = Math.max(defaultEnd - defaultStart, 1);
    // Zooming out stops at the plan, not at the configured plot width:
    // `cfg.hours` goes up to a week, while the optimizer's horizon defaults to
    // 24 h, and the difference is empty chart.
    const maxSpan = Math.max(
      Math.min(defaultSpan, Math.max(dataEnd - defaultStart, VIEW_MIN_SPAN_MS)),
      VIEW_MIN_SPAN_MS
    );
    const minSpan = Math.min(VIEW_MIN_SPAN_MS, maxSpan);
    // The right edge the window may not pass: the plan's end, and never beyond
    // the configured plot width.
    const rightBound = Math.max(
      Math.min(dataEnd, defaultEnd),
      defaultStart + minSpan
    );
    // The left edge, which the recorded past may extend but nothing else
    // may: `floor` stays the DEFAULT start (now), because `current()` reads
    // it as the untouched window's start -- a floor lowered here would move
    // the default view itself. `min` keeps a stale bound from the other
    // direction (a clock tick between the two measurements).
    const leftBound =
      historyLeft === undefined || historyLeft === null
        ? defaultStart
        : Math.min(defaultStart, historyLeft);
    // `defaultEnd` is kept as well as `rightBound`: the two differ whenever the
    // configured plot window is wider than the plan, and a zoom that mistook
    // the plan's extent for what is currently on screen would compute its
    // anchor against a window the user is not looking at.
    this.limits = {
      floor: defaultStart,
      defaultEnd,
      rightBound,
      leftBound,
      minSpan,
      maxSpan,
    };

    if (!this.range) return { start: defaultStart, end: defaultEnd };

    const span = clampNum(this.range.span, minSpan, maxSpan);
    const maxStart = Math.max(defaultStart, rightBound - span);
    const start = clampNum(this.range.start, leftBound, maxStart);
    this.range = { start, span };
    return { start, end: start + span };
  }

  /** Whether panning and zooming can do anything at all.
   *
   * With a plan no longer than the minimum span there is nothing to pan across
   * and nothing to zoom out to, and controls that cannot move are worse than
   * no controls -- unless the recorded past extends the pannable range, which
   * it does only while a history source offers a bound.
   */
  adjustable() {
    const lim = this.limits;
    return (
      !!lim &&
      (lim.rightBound - lim.floor > lim.minSpan * 1.05 ||
        lim.leftBound < lim.floor)
    );
  }

  /** The span currently on screen, view or default. */
  span() {
    if (this.range) return this.range.span;
    const lim = this.limits;
    return lim ? lim.defaultEnd - lim.floor : 1;
  }

  /** The window currently on screen, as the zoom and pan maths sees it. */
  current() {
    const lim = this.limits;
    if (this.range) return this.range;
    return { start: lim.floor, span: lim.defaultEnd - lim.floor };
  }

  /** Zoom by `factor`, holding the time under `anchorT` still.
   *
   * Anchoring matters: zooming around the window centre walks whatever the user
   * is pointing at off the screen, which makes repeated zooming feel like it is
   * fighting back.
   */
  zoom(factor, anchorT) {
    const lim = this.limits;
    if (!lim) return;
    const current = this.current();
    const span = clampNum(current.span * factor, lim.minSpan, lim.maxSpan);
    const anchor =
      anchorT === undefined || anchorT === null
        ? current.start + current.span / 2
        : clampNum(anchorT, current.start, current.start + current.span);
    // Keep the anchor at the same fraction across the window.
    const frac = (anchor - current.start) / (current.span || 1);
    this.range = { start: anchor - frac * span, span };
    this.renderView();
  }

  /** Slide the window by `deltaMs`, without changing its span. */
  panBy(deltaMs) {
    const lim = this.limits;
    if (!lim) return;
    const current = this.current();
    this.range = { start: current.start + deltaMs, span: current.span };
    this.renderView();
  }

  reset() {
    if (!this.range) return;
    this.range = null;
    this.renderView();
  }

  /** Redraw after a view change, at most once per frame.
   *
   * A view change moves every series, not just the lanes, so unlike a slot drag
   * there is nothing narrower to refresh. `_render` replaces the shadow root,
   * which is why the pan gesture listens on the window rather than on the svg:
   * the element under the pointer is gone by the next event.
   */
  renderView() {
    if (this.pendingFrame) return;
    const run = () => {
      this.pendingFrame = 0;
      // Deliberately not clearing `_sig`: it is what stops the next data
      // refresh from throwing away an in-progress slot edit, and a view change
      // is not a reason to discard the draft the user is arranging.
      this.host.render();
    };
    if (typeof requestAnimationFrame === "function") {
      this.pendingFrame = requestAnimationFrame(run);
      this.cancelFrame = () => {
        if (typeof cancelAnimationFrame === "function") {
          cancelAnimationFrame(this.pendingFrame);
        }
      };
    } else {
      this.pendingFrame = setTimeout(run, 16);
      this.cancelFrame = () => clearTimeout(this.pendingFrame);
    }
  }

  /** Nothing of this window may outlive the card (#137): a pan gesture in
   * flight parked its move/up handlers on `window`, and a redraw waiting on
   * a frame would render into a detached shadow root. */
  disconnect() {
    if (this.panGesture) this.panGesture.up();
    if (this.pendingFrame && this.cancelFrame) this.cancelFrame();
    this.pendingFrame = 0;
    this.cancelFrame = null;
  }

  /** Wheel over the chart: pinch to zoom, two fingers sideways to pan.
   *
   * A plain vertical wheel is deliberately left alone. The card sits in a
   * dashboard the user scrolls, and a chart that swallowed the scroll wheel
   * would trap the page the moment the pointer crossed it. Trackpad pinch
   * arrives as a wheel with `ctrlKey` set, which is the gesture people already
   * expect to zoom.
   */
  onWheel(ev) {
    if (!this.adjustable()) return;
    const zooming = ev.ctrlKey || ev.metaKey;
    const sideways = Math.abs(ev.deltaX) > Math.abs(ev.deltaY);
    const panning = !zooming && (ev.shiftKey || sideways);
    if (!zooming && !panning) return;
    if (ev.preventDefault) ev.preventDefault();
    stop(ev);

    if (zooming) {
      const at = timeAtClientX(ev.currentTarget, ev.clientX, geomOfChart(this.host, ev.currentTarget));
      this.zoom(ev.deltaY > 0 ? VIEW_ZOOM_STEP : 1 / VIEW_ZOOM_STEP, at);
      return;
    }
    const span = this.span();
    const delta = sideways ? ev.deltaX : ev.deltaY;
    this.panBy((delta / 600) * span);
  }

  /** Drag the chart background sideways to pan.
   *
   * Only the background: a pointerdown that landed on a lane belongs to the
   * slot editor, and stealing it would make slots undraggable. The move and up
   * handlers go on `window` rather than the svg because panning re-renders,
   * which replaces the element the gesture started on -- listeners bound to it
   * would stop firing halfway through the drag.
   */
  onPanDown(ev) {
    if (!this.adjustable()) return;
    if (((ev.target || {}).dataset || {}).channel) return;
    const svg = ev.currentTarget;
    const rect = svg && svg.getBoundingClientRect ? svg.getBoundingClientRect() : null;
    if (!rect || !rect.width) return;
    // The lane geometry only exists while the lanes do (what_if enabled).
    // Without it, fall back to the nominal plot width rather than the whole
    // viewBox, or a drag would track noticeably slower than the pointer.
    const geom = geomOfChart(this.host, svg);
    const plotW = geom
      ? geom.plotW
      : VIEW_W - MARGIN.left - MARGIN.right;
    const pxPerViewUnit = rect.width / VIEW_W;
    const plotPx = plotW * pxPerViewUnit;
    if (!plotPx) return;

    // Without this the drag selects the axis labels and, on some browsers,
    // starts a native image drag of the svg.
    if (ev.preventDefault) ev.preventDefault();
    const pan = {
      last: ev.clientX,
      perPx: this.span() / plotPx,
      moved: false,
      move: null,
      up: null,
    };
    pan.move = (moveEv) => {
      const dx = moveEv.clientX - pan.last;
      if (!dx) return;
      pan.last = moveEv.clientX;
      // A drag only counts as a pan once it has actually moved, so a plain
      // click on the chart still opens the expanded view.
      pan.moved = true;
      // Drag left to move forward in time: the content follows the pointer.
      this.panBy(-dx * pan.perPx);
    };
    pan.up = () => {
      if (pan.moved) this.host.suppressNextClick();
      this.panGesture = null;
      if (typeof window === "undefined") return;
      window.removeEventListener("pointermove", pan.move);
      window.removeEventListener("pointerup", pan.up);
      window.removeEventListener("pointercancel", pan.up);
    };
    this.panGesture = pan;
    if (typeof window !== "undefined") {
      window.addEventListener("pointermove", pan.move);
      window.addEventListener("pointerup", pan.up);
      window.addEventListener("pointercancel", pan.up);
    }
  }

  /** Zoom and reset buttons: the keyboard- and touch-reachable path.
   *
   * Wheel and drag cover a trackpad, but neither is available to someone on a
   * phone or tabbing through the card, and a zoom that only exists as a gesture
   * is a zoom half the users never find.
   */
  controlsHtml() {
    if (!this.adjustable()) return "";
    const zoomed = this.range !== null;
    return `
      <div class="viewctl">
        <button type="button" class="vc-out" title="${esc(L("plan.zoom_out"))}"
          aria-label="${esc(L("plan.zoom_out"))}">&minus;</button>
        <button type="button" class="vc-in" title="${esc(L("plan.zoom_in"))}"
          aria-label="${esc(L("plan.zoom_in"))}">+</button>
        <button type="button" class="vc-reset" title="${esc(
          L("plan.show_whole_plan")
        )}"
          aria-label="${esc(L("plan.show_whole_plan"))}"${zoomed ? "" : " disabled"}>&#8634;</button>
      </div>`;
  }

  attach(root) {
    chartSvgs(root).forEach((svg) => {
      svg.addEventListener("wheel", this.onWheel, { passive: false });
      svg.addEventListener("pointerdown", this.onPanDown);
    });
    const wire = (sel, fn) =>
      root.querySelectorAll(sel).forEach((el) =>
        el.addEventListener("click", (ev) => {
          stop(ev);
          fn();
        })
      );
    wire(".vc-in", () => this.zoom(1 / VIEW_ZOOM_STEP, null));
    wire(".vc-out", () => this.zoom(VIEW_ZOOM_STEP, null));
    wire(".vc-reset", () => this.reset());
  }
}

// ---- The chart: pure functions from a frame to SVG ------------------------
// `renderChart(frame, opts)` draws one copy of the plan chart -- the axes,
// the series paths, the now marker, the estimated-price shading, the
// shared-step bands and, when editing, the lanes -- and returns the markup
// with the geometry the hover (`plot`) and the lane editor (`geom`) hit-test
// against. It reads nothing but its arguments: `opts` carries what the host
// resolves (`expanded`, `measuredWidth` as a thunk, `priceUnit`,
// `estimatedFrom`, `editing`, `title`, `now`), the `overlay(geom)` callback
// that draws the lanes, and `nextPatternId()`, which hands out the
// document-unique ids the shared-band pattern needs. The same bodies as the
// methods they were (PR 3 of #136); the host publishes `plot` and `geom` in
// the order it always did.

/** The panels this frame draws, top to bottom, with their vertical extents.
 *
 * A panel with no visible series gives its height to the others; with
 * nothing visible at all the three frames stay, empty, so the chart keeps
 * its shape. `strip` is the gap above every panel but the first, where the
 * next panel's unit is written.
 */
function chartPanels(axes, top, bottom, strip) {
  let shown = CHART_PANELS.filter((p) => p.axes.some((n) => axes[n]));
  if (!shown.length) shown = CHART_PANELS;
  const total = shown.reduce((n, p) => n + p.share, 0);
  const room = bottom - top - strip * (shown.length - 1);
  const out = [];
  let y = top;
  for (const p of shown) {
    const h = (room * p.share) / total;
    out.push({ key: p.key, axes: p.axes, top: y, bottom: y + h });
    y += h + strip;
  }
  return out;
}

function renderChart(frame, opts) {
  const { windowStart, windowEnd, series } = frame;
  const {
    expanded, measuredWidth, priceUnit, estimatedFrom, editing, title, now,
    overlay, nextPatternId, laneCount, overlayLabels, spaceBlocked, nowTemp,
  } = opts;
  const visible = series.filter((s) => s.visible && s.hasData);
  // D4-01: BOTH charts floor their rendered font (see chartFontUnits), each
  // against the width IT is drawn at -- the dialog is not a wide chart on a
  // phone. The margins then scale with any boost beyond what the authored
  // layout already accommodates, so axis labels keep their relative space
  // instead of colliding.
  const drawnWidth = measuredWidth();
  const font = chartFontUnits(drawnWidth, expanded ? FONT_EXPANDED : FONT_BASE);
  const marginScale = Math.max(1, font / FONT_EXPANDED);
  // R4-D4-01 (#935): the lane labels' own floor pass. At 0.8 of the axis
  // font they rode that floor down to 6.4 px on a phone -- unreadable, on
  // the strip that both names the lanes and carries the drag targets. The
  // same `chartFontUnits` with the 0.8 em base floors them at the same
  // MIN_AXIS_FONT_PX rendered and leaves the authored ratio alone on wide
  // charts. The lane band scales with `marginScale`, which scales with the
  // axis font, so a label floored up to the axis font still fits the band.
  const laneLabelFont = chartFontUnits(
    drawnWidth,
    (expanded ? FONT_EXPANDED : FONT_BASE) * LANE_LABEL_EM
  );

  // Axis domains from visible series grouped by axis -- and, while the view
  // is panned into the recorded past, from the live window's plan too
  // (`frame.scaleWith`), so the past is read on the plan's own scales.
  const groups = { temp: [], power: [], price: [], solar: [] };
  const scaled = (frame.scaleWith || []).filter((s) => s.visible && s.hasData);
  for (const s of visible.concat(scaled)) {
    for (const line of s.lines) {
      for (const p of line.points) groups[s.axis].push(p.v);
    }
  }
  const axisRange = (vals, forceZero, minSpan = 0) => {
    if (!vals.length) return null;
    let lo = Math.min(...vals);
    let hi = Math.max(...vals);
    if (forceZero) lo = Math.min(0, lo);
    // A minimum span, centred on the data: a fitted axis spreads a 0.1 K
    // recorder flicker over the whole plot height (bug 7).
    const pad = Math.max(0, minSpan - (hi - lo)) / 2;
    return niceAxis(lo - pad, hi + pad, 6);
  };
  const axes = {
    temp: axisRange(groups.temp, false, TEMP_AXIS_MIN_SPAN),
    power: axisRange(groups.power, true),
    price: axisRange(groups.price, true),
    solar: axisRange(groups.solar, true),
  };

  // The compact chart's boosted font (D4-01) widens these with it; the
  // authored values below are already laid out for FONT_EXPANDED, so the
  // scale only engages past that.
  const plotL = MARGIN.left * marginScale;
  const plotR = VIEW_W - MARGIN.right * marginScale;
  // Each panel's unit sits in a strip above its frame. Once D4-01 floors the
  // font, MARGIN.top * marginScale alone leaves that strip too short and the
  // uy clamp pushes units onto the top tick (#258). The 1.45 floor clears
  // the measured glyph ascent.
  const strip = Math.max(MARGIN.top * marginScale, font * 1.45);
  const plotT = strip;
  const plotB = VIEW_H - MARGIN.bottom * marginScale;
  const plotW = plotR - plotL;
  const plotH = plotB - plotT;

  // Editable slot lanes, drawn by the caller's overlay into the geometry a
  // pointer event needs to turn a screen coordinate back into a time. The
  // lane metrics travel with the geometry (D4-01): a boosted compact font
  // scales the lanes with it, and hit-testing must use the same numbers the
  // drawing used.
  //
  // D4-02 (#257): only the EXPANDED chart's lanes are operable. On the
  // compact tile they are a picture of the schedule -- a tap there opens the
  // dialog, which is where the editing happens -- so the tile keeps drawing
  // them at the size the layout gives them, and the dialog sizes them in
  // real pixels instead. Where that strip would eat the plot (a phone, where
  // 24 px is a third of the whole chart) it moves BELOW the axis into
  // viewBox height added for it, so the chart keeps its shape and the room
  // is found rather than taken -- on a phone the dialog spends about 200 px
  // of an 812 px screen, so there is room to find.
  //
  // R9-UI-4: otherwise the strip sits UNDER the bottom panel, above the time
  // axis, and the panels share what is left -- the lanes no longer draw over
  // the temperatures.
  let geom = null;
  let viewH = VIEW_H;
  let panelsBottom = plotB;
  if (editing) {
    const lanes = Math.max(1, (laneCount && laneCount()) || 1);
    const laneGap = LANE_GAP * marginScale;
    const laneInset = LANE_BOTTOM_INSET * marginScale;
    let laneH = LANE_H * marginScale;
    if (expanded) {
      // Pixels to viewBox units through the scale the chart is drawn at.
      // preserveAspectRatio is "none", but both wrappers keep the viewBox
      // ratio (`.chartwrap` from the intrinsic size, `.chartwrap.big` from
      // the aspect-ratio it is given below), so one scale serves both axes.
      const unitsPerPx = drawnWidth > 0 ? VIEW_W / drawnWidth : 0;
      if (unitsPerPx > 0) laneH = Math.max(laneH, _targetMinPx() * unitsPerPx);
    }
    const laneStrip = lanes * (laneH + laneGap);
    // A strip the chart can spare stays above the axis; it is only the
    // narrow hosts, where 24 px is a third of the whole plot, that get their
    // own band below the axis -- added height rather than height taken from
    // the chart. A third is the line: past it the bars stop being readable,
    // which is the failure the lane floor must not trade itself for.
    let laneTop = plotB - laneInset - laneStrip;
    if (laneStrip > (plotB - plotT) / 3) {
      laneTop = VIEW_H + laneInset;
      viewH = laneTop + laneStrip;
    } else {
      panelsBottom = laneTop - laneInset;
    }
    geom = {
      windowStart, windowEnd, plotL, plotW, plotR, plotB, font,
      laneH, laneGap, laneInset, laneTop, viewH,
      // The lane labels' own floored font (R4-D4-01, #935): recorded with
      // the rest so a drag redraw rebuilds the strip at the size the chart
      // drew it, not at a ratio recomputed from stale locals.
      laneLabelFont,
      // The compact tile's lanes are presentational; the dialog's are the
      // editor. `laneGroupInner` reads this to decide what carries a
      // tabindex and a hit target, and what is just ink.
      interactive: !!expanded,
      // The pixel floor a slot's hit target has to clear, in viewBox units.
      minTargetX:
        expanded && drawnWidth > 0 ? _targetMinPx() * (VIEW_W / drawnWidth) : 0,
    };
  }
  const panels = chartPanels(axes, plotT, panelsBottom, strip);
  const panelOf = (axisName) => panels.find((p) => p.axes.includes(axisName)) || null;

  const xSpan = windowEnd - windowStart || 1;
  const scaleX = (t) => plotL + ((t - windowStart) / xSpan) * plotW;
  const scaleY = (v, axisName) => {
    const a = axes[axisName];
    const p = panelOf(axisName);
    if (!a || !p) return plotB;
    const span = a.max - a.min || 1;
    const h = (p.bottom - p.top) * (axisName === "solar" ? SOLAR_PANEL_SHARE : 1);
    return p.bottom - ((v - a.min) / span) * h;
  };
  // The bottom edge a series' areas and bars stand on: its own panel's.
  const baseOf = (axisName) => {
    const p = panelOf(axisName);
    return p ? p.bottom : plotB;
  };

  // The geometry the hover hit-tests against. plotT and plotB span all three
  // panels, so the crosshair and the hover band cross every one of them.
  const plot = {
    windowStart,
    windowEnd,
    scaleX,
    scaleY,
    axes,
    panels,
    plotL,
    plotR,
    plotT,
    plotB,
  };

  const parts = [];

  // One frame per panel, filled with the card's own surface for this theme
  // (`--hpo-plot`): the series colours are picked by the same
  // hass.themes.darkMode switch, so a theme that reports darkMode false with
  // a dark card (Home Assistant does, for any theme without modes.dark)
  // still draws every series on the surface it was measured against.
  for (const p of panels) {
    parts.push(
      `<rect class="panel" data-panel="${p.key}" x="${plotL}" y="${p.top}" width="${plotW}" height="${
        p.bottom - p.top
      }" fill="var(--hpo-plot, #ffffff)" stroke="var(--divider-color,#e0e0e0)" stroke-width="1"/>`
    );
  }

  // The grid, both ways, before anything it sits behind.
  //
  // Verticals at the LABELLED hours only, one per panel; how often that is
  // comes from the space available, so a wider chart or a shorter horizon
  // labels more.
  parts.push(
    timeAxis(
      scaleX, plotT, plotB, windowStart, windowEnd, font, plotL, plotR,
      panels.map((p) => [p.top, p.bottom])
    )
  );
  // Horizontals from each panel's own axis. Solar is a relative curve with
  // no labelled scale, so it rules no lines of its own.
  for (const p of panels) {
    const gridAxis = p.axes.find((n) => n !== "solar" && axes[n]);
    if (gridAxis) parts.push(valueGrid(axes[gridAxis], plotL, plotR, scaleY, gridAxis));
  }

  // Value axes, one per panel on the left, each with its unit in the strip
  // above its frame. The price unit carries the resolved currency.
  const UNITS = { temp: "\u00b0C", power: "kW", price: priceUnit };
  for (const p of panels) {
    const name = p.axes.find((n) => n !== "solar" && axes[n]);
    if (!name) continue;
    parts.push(
      valueAxis(
        axes[name], plotL, p.top, p.bottom, p.bottom - p.top, "left", 0,
        scaleY, name, UNITS[name], font, "start"
      )
    );
  }

  // Now marker.
  //
  // Drawn in the theme's own text colour, not an accent (#558 C1). HA's
  // `--primary-color` is #03a9f4, which is 2.63:1 on a white card -- under
  // WCAG 1.4.11's 3:1 for a graphical object, on the chart's single most
  // important reference. ACCENT_READABLE is the card's answer for accent
  // TEXT on a light card and is the wrong answer here: it is #026aa8, which
  // measures 2.946:1 against a #1c1c1c one, so swapping the marker to it
  // would have traded a light-theme failure for a dark-theme one. No fixed
  // colour can clear 4.5:1 against both #ffffff and #1c1c1c -- the two
  // constraints have no overlap -- so the label needs a theme token rather
  // than a constant, and `--primary-text-color` is the token Home Assistant
  // guarantees reads on the card in every theme (16.10:1 light, 13.03:1
  // dark). The dash is what keeps it reading as chrome rather than data,
  // and neutral also stops it colliding with the blue `space_slots` series.
  // D4-s1-05 / P9-rca3: these top-strip annotations (the "now" label, the
  // measured-now reading, and the estimated-prices label below) used to
  // share one baseline, `plotT + font`. Both x's are data-derived (the
  // "now" line's x is wherever "now" falls in the window; the estimated
  // region's x is wherever published prices run out), so no fixed offset
  // keeps them apart -- the default live view opens its window AT "now",
  // putting the "now" label directly over the measured reading anchored at
  // the plot's own left edge, and the RCA grid found the "now"/estimated
  // pair sharing ink at a second, independent x. Given each other one row,
  // rather than one shared row, no pair can collide regardless of x.
  const labelRow = font + 4;
  const top = panels[0].top;
  if (now >= windowStart && now <= windowEnd) {
    const nx = scaleX(now);
    parts.push(
      `<line class="now" x1="${nx}" y1="${plotT}" x2="${nx}" y2="${plotB}" stroke="var(--primary-text-color,#212121)" stroke-width="1.5" stroke-dasharray="4 3"/>`
    );
    parts.push(
      `<text class="now-label" x="${nx + 3}" y="${top + labelRow}" font-size="${font}" fill="var(--hpo-ink, #212121)">${esc(
          L("plan.now")
        )}</text>`
    );
  }

  // Measured now value (#1495): the plan's predicted trace is held at the
  // mold floor, so a DHW-only install sees ~18 °C while the room free-cools
  // to 16-17 °C. A corner reading of the measured indoor temperature makes
  // that gap visible without a second series. Drawn only while a temperature
  // series is on, and only from a live reading (`_chartBlock` passes null
  // for an unknown/unavailable sensor).
  // R9-UI-4: in the temperature panel's own first row, beside the curves it
  // reads against.
  if (finiteNum(nowTemp) && axes.temp) {
    parts.push(
      `<text class="now-temp" x="${plotL + 6}" y="${panelOf("temp").top + labelRow}" font-size="${font}" fill="var(--hpo-ink, #212121)">${esc(
        L("plan.now_temp", { temp: nowTemp.toFixed(1) })
      )}</text>`
    );
  }

  // Shade the stretch of the horizon whose prices are the learned diurnal
  // prior rather than published market data. A plan that looks identical
  // whether or not it rests on real prices cannot be audited.
  if (estimatedFrom !== null && estimatedFrom < windowEnd) {
    const ex = Math.max(plotL, scaleX(Math.max(estimatedFrom, windowStart)));
    // R9-UI-4: wash and edge in every panel, so the gaps between them stay
    // the card's own background.
    for (const p of panels) {
    // The wash was fill-opacity 0.07, which composites to 1.089:1 on a light
    // card (#558 C1) -- the region that says "these prices are guesses" was
    // not visible. 0.16 is where it stops disappearing without burying the
    // series drawn over it; a tint heavy enough to reach 1.4.11's 3:1 on its
    // own would do exactly that, which is why the THRESHOLD is carried by
    // the edge below instead. Boundary, wash and label together, rather than
    // one of them straining.
    parts.push(
      `<rect class="estimated" pointer-events="none" x="${ex}" y="${p.top}" width="${Math.max(
          0,
          plotR - ex
        )}" height="${p.bottom - p.top}" fill="var(--secondary-text-color,#888)" fill-opacity="0.16"/>`
    );
    // Where the published prices stop. This is the part a reader has to be
    // able to SEE -- full-strength `--secondary-text-color` is 4.81:1 light
    // and 6.13:1 dark -- so it, not the wash, is the graphical object that
    // answers 1.4.11. Solid, because the "now" marker three lines above is
    // the chart's other full-height vertical and is dashed; two dashed
    // verticals would read as the same kind of thing. Suppressed when the
    // estimated stretch starts at or before the window, where the plot
    // frame already draws that edge and this would double it.
    if (ex > plotL) {
      parts.push(
        `<line class="estimated-edge" pointer-events="none" x1="${ex}" y1="${p.top}" x2="${ex}" y2="${p.bottom}" stroke="var(--secondary-text-color,#888)" stroke-width="1"/>`
      );
    }
    }
    // D4-03: this used to sit at `plotB - 5`, directly on top of the
    // lane-row labels drawn near the bottom of the plot (`laneGroupInner()`),
    // garbling both. Anchored just under the top margin instead, on its own
    // row (P9-rca3): the claim that it "lives at a different x .. whenever
    // both happen to be visible together" was false -- the RCA grid found
    // it sharing ink with the "now" label at a second x, both anchored to
    // the same row. `--secondary-text-color`'s literal FALLBACK (#888) also
    // measured 3.94:1 (P9-rca2), under the 4.5:1 this text needs; the "now"
    // label's own token, `--primary-text-color`, is what HA guarantees reads
    // on the card in every theme (16.10:1 light, 13.03:1 dark -- see the
    // "now" marker's own note above), so this label uses it too.
    parts.push(
      `<text class="estimated-label" x="${ex + 4}" y="${top + labelRow * 2}" font-size="${font}" fill="var(--hpo-ink, #212121)">${esc(
          L("plan.estimated_prices")
        )}</text>`
    );
  }

  // The actioned band: the pump's own mode over the recorded past, drawn
  // as a strip along the plot base for the modes that are the pump
  // executing heating. STATE-first (the owner's correction on #1286):
  // every install records the mode, because the state IS the commanded
  // action; only some record power, so the power bars above this band are
  // an overlay the band never depends on. Categorical by design -- the
  // strip carries WHEN, never a magnitude, so an install without a power
  // attribute is shown exactly what happened rather than nothing.
  if (opts.actionRuns) {
    const act = series.find((s) => s.key === "actioned");
    if (act && act.visible) {
      const bandH = 8 * marginScale;
      for (const run of opts.actionRuns()) {
        if (!ACTION_HEATING_MODES.has(run.mode)) continue;
        const bx1 = Math.max(plotL, scaleX(Math.max(run.start, windowStart)));
        const bx2 = Math.min(plotR, scaleX(Math.min(run.end, windowEnd)));
        if (bx2 <= bx1) continue;
        const base = baseOf("power");
        // The stroke is the perceptibility carrier (#558 C1's pattern for
        // the estimated-price region): a wash alone composites far below
        // 1.4.11's 3:1, but a full-strength edge delimits it, and the wash
        // only has to be seen.
        parts.push(
          `<rect class="actioned-band" pointer-events="none" x="${bx1.toFixed(2)}" y="${(
            base - bandH
          ).toFixed(2)}" width="${(bx2 - bx1).toFixed(2)}" height="${bandH.toFixed(2)}" fill="${
            act.color
          }" fill-opacity="0.3" stroke="${act.color}" stroke-width="1"/>`
        );
      }
    }
  }

  // R9-SW-3: silent and off steps as a band along the top of the power
  // panel, from the plan's resolved actions, sharing the chart's x-scale.
  if (opts.quietRuns) {
    const powerP = panelOf("power");
    if (powerP) {
      const bandH = 8 * marginScale;
      for (const run of opts.quietRuns()) {
        const key = run.action === "off" ? "quiet_off" : "quiet_silent";
        const q = series.find((s) => s.key === key);
        if (!q || !q.visible) continue;
        const bx1 = Math.max(plotL, scaleX(Math.max(run.start, windowStart)));
        const bx2 = Math.min(plotR, scaleX(Math.min(run.end, windowEnd)));
        if (bx2 <= bx1) continue;
        const dash = q.dash
          ? ` stroke-dasharray="${q.dash}"`
          : "";
        parts.push(
          `<rect class="quiet-band" data-action="${run.action}" pointer-events="none" x="${bx1.toFixed(
            2
          )}" y="${powerP.top.toFixed(2)}" width="${(bx2 - bx1).toFixed(
            2
          )}" height="${bandH.toFixed(2)}" fill="${q.color}" fill-opacity="0.3" stroke="${
            q.color
          }" stroke-width="1"${dash}/>`
        );
      }
    }
  }

  // The lanes, into the geometry measured above.
  if (geom) {
    parts.push(`<g class="lanes">${overlay(geom)}</g>`);
  }

  // Where BOTH circuits are planned in the same quarter hour the pump is
  // time-sharing the step — hot water first, then heating. That is a
  // deliberate relaxation (space + hot water ≤ nameplate per step), not
  // double-booking, and two full-height bars with nothing said implied
  // the impossible. Drawn under the bars so the bars stay readable.
  const power = panelOf("power");
  if (power) {
    parts.push(
      sharedSpanBands(visible, scaleX, power.top, power.bottom, plotL, plotR, nextPatternId)
    );
  }

  // Series paths (filled/area series first, lines on top)
  const order = ["stepArea", "stepBars", "smooth"];
  for (const st of order) {
    for (const s of visible) {
      if (s.style !== st) continue;
      const path = seriesPath(s, scaleX, scaleY, baseOf(s.axis));
      // #1495: with space heating blocked the house/upper/lower traces are a
      // promise the pump is not executing, so they are de-emphasized rather
      // than charted as a forecast. The group opacity covers the primary room
      // trace and its upper/lower extras in one stroke.
      parts.push(
        spaceBlocked && s.key === "house_temp"
          ? `<g opacity="${SPACE_BLOCKED_OPACITY}">${path}</g>`
          : path
      );
    }
  }

  // The lane labels go on AFTER the series (R4-D4-01, #935): the lanes'
  // own group is painted before them, so a label drawn there sat under
  // whatever bar the plot drew through the strip and took its contrast
  // from the bar, not from anything of the card's. The labels' plates are
  // opaque, so only this layer above the series can guarantee what is
  // behind the glyphs. The schedule ink and the hit targets stay in the
  // lanes' group, where they have always been.
  if (editing && overlayLabels && geom) {
    parts.push(`<g class="lane-labels">${overlayLabels(geom)}</g>`);
  }

  // Crosshair placeholder (updated on hover)
  parts.push(
    `<line class="crosshair" pointer-events="none" x1="0" y1="${plotT}" x2="0" y2="${plotB}" stroke="var(--secondary-text-color,#888)" stroke-width="1" visibility="hidden"/>`
  );

  // role="img" flattens every descendant for assistive tech, which is
  // right for a pure picture but wrong the moment the lanes put focusable
  // slots inside it — those need "group" so they stay in the tree. The
  // editable chart also takes tabindex="-1": it is the last-resort home
  // for restored focus (`restoreFocus()`), and an svg without a
  // tabindex refuses programmatic focus.
  const svg = `<svg viewBox="0 0 ${VIEW_W} ${Number(viewH.toFixed(2))}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" role="${
      editing ? "group" : "img"
    }"${editing ? ' tabindex="-1"' : ""} aria-label="${esc(
      title
    )}">${parts.join("")}</svg>`;
  return { svg, plot, geom, viewH };
}

/** Hourly gridlines, labelled as often as the width actually allows.
 *
 * Label density cannot be a fixed choice. The horizon is configurable, the
 * chart is drawn in a fixed coordinate system, and the labels are formatted
 * for the user's locale, so their width is not known in advance either --
 * "13:00" is five characters but "12:00 AM" is eight. Build the labels
 * first, measure the widest, and only then decide how many to show.
 */
function timeAxis(scaleX, plotT, plotB, windowStart, windowEnd, font, plotL, plotR, bands) {
  const size = font || FONT_BASE;
  const hour = 3600 * 1000;

  const first = new Date(windowStart);
  first.setMinutes(0, 0, 0);
  if (first.getTime() < windowStart) first.setHours(first.getHours() + 1);

  const ticks = [];
  for (let t = first.getTime(); t <= windowEnd; t += hour) {
    const d = new Date(t);
    ticks.push({
      t,
      x: scaleX(t),
      hours: d.getHours(),
      label: d.toLocaleTimeString(ACTIVE_LANG, {
        hour: "2-digit",
        minute: "2-digit",
      }),
    });
  }
  if (!ticks.length) return "";

  // Widest rendered label, plus a gap, in viewBox units. The chart uses the
  // default sans-serif face, whose characters average a little over half an
  // em at these sizes.
  const labelWidth = ticks.reduce((n, tick) => Math.max(n, textWidth(tick.label, size)), 0) + size * 0.6;
  const unitsPerHour = Math.abs(scaleX(windowStart + hour) - scaleX(windowStart));
  const needed = unitsPerHour > 0 ? Math.ceil(labelWidth / unitsPerHour) : 3;
  // Intervals that divide the day, so labels land on the same clock times
  // each day rather than drifting across midnight.
  const every =
    TIME_LABEL_STEPS.find((step) => step >= Math.max(1, needed)) ||
    TIME_LABEL_STEPS[TIME_LABEL_STEPS.length - 1];

  // Half the gap `labelWidth` reserves between two centred labels. A label
  // closer than this to its neighbour is refused; the halving is there so an
  // interval that divides exactly cannot be refused for a rounding error.
  const minLabelGap = (size * 0.6) / 2;
  // Beside a CLAMPED label the bar is half the gap the centred labels
  // actually get at this step (R10-CARD-COLLAPSE polish): the clamp spends up
  // to half a label of that gap, and a neighbour kept at the bare minimum read
  // as one run ("06:00 AM08:00 AM") beside the even pitch of the rest.
  const pitchGap = every * unitsPerHour - (labelWidth - size * 0.6);
  const clampedGap = Math.max(minLabelGap, pitchGap / 2);

  const out = [];
  const labels = [];
  for (const tick of ticks) {
    const labelled = tick.hours % every === 0;
    // Only the labelled hours get a rule (#558 C1). The unlabelled ones were
    // drawn at stroke-width 0.5 and opacity 0.35 over `--divider-color`,
    // which composites to 1.097:1 on a light card: two dozen rules a reader
    // cannot see, at the cost of every one of them. A rule nobody can
    // resolve and that names no time is not a faint gridline, it is ink.
    //
    // `--divider-color` cannot carry a gridline at all: it is rgba(0,0,0,.12)
    // in HA's light theme, so even at FULL strength it reaches only 1.315:1.
    // The token had to change, not just the opacity.
    if (labelled) {
      // One rule per panel (`bands`, R9-UI-4), so none runs through the
      // unit strip between two panels.
      for (const [y1, y2] of bands || [[plotT, plotB]]) {
        out.push(
          `<line class="grid grid-v" x1="${tick.x}" y1="${y1}" x2="${tick.x}" y2="${y2}" stroke="var(--secondary-text-color,#888)" stroke-width="1" opacity="${GRID_OPACITY}"/>`
        );
      }
      // Kept inside the plot's own span. Centred on its tick, the first
      // label runs left under the value axis and the last runs off the
      // chart -- which the boosted compact font (D4-01) makes far more
      // likely, because the label grows while the tick does not move.
      const half = textWidth(tick.label, size) / 2;
      let anchor = "middle";
      let lx = tick.x;
      if (plotL !== undefined && tick.x - half < plotL) {
        anchor = "start";
        lx = plotL;
      } else if (plotR !== undefined && tick.x + half > plotR) {
        anchor = "end";
        lx = plotR;
      }
      const left = anchor === "start" ? lx : anchor === "end" ? lx - 2 * half : lx - half;
      labels.push({
        text: tick.label, anchor, lx, left, right: left + 2 * half,
        clamped: anchor !== "middle",
      });
    }
  }

  // `every` reserves a gap between labels that are CENTRED on their ticks.
  // Clamping breaks that promise: it moves a label toward its neighbour by up
  // to half the label's width and spends the gap. So the clamped label -- the
  // one carrying the window boundary, and the reason the clamp exists -- is
  // drawn where the clamp put it, and any label it now runs into is dropped.
  // The dropped label's gridline stays, so the tick is still marked.
  //
  // Letting the label overhang the plot instead is not available at either
  // end: the bottom value-axis tick label sits directly left of `plotL` at
  // very nearly this baseline, so an overhanging time label trades one
  // collision for another.
  const kept = [];
  for (const lab of labels) {
    let drop = false;
    while (kept.length && lab.left - kept[kept.length - 1].right <
      (lab.clamped || kept[kept.length - 1].clamped ? clampedGap : minLabelGap)) {
      if (!lab.clamped) {
        drop = true;
        break;
      }
      kept.pop();
    }
    if (!drop) kept.push(lab);
  }
  for (const lab of kept) {
    out.push(
      `<text x="${lab.lx}" y="${plotB + size + 4}" font-size="${size}" text-anchor="${lab.anchor}" fill="var(--secondary-text-color,#888)">${esc(
          lab.text
        )}</text>`
    );
  }
  return out.join("");
}

/** Horizontal gridlines at one value axis's ticks (#558 C1).
 *
 * What a reader actually does with a chart like this is compare two values,
 * and until now there was nothing to sight along: the grid was hourly
 * VERTICALS only, which answer "when" -- a question the time-axis labels
 * already answered -- and never "how much".
 *
 * One axis only. The chart carries up to four (temp, power, price, solar)
 * with unrelated domains, and a rule per tick per axis would be four
 * interleaved grids at unrelated heights: not a grid but a hatch. The caller
 * picks which, and the ticks are the same ones `valueAxis` labels, so every
 * rule has a number written against it.
 */
function valueGrid(axis, plotL, plotR, scaleY, axisName) {
  if (!axis) return "";
  const out = [];
  for (const tick of axis.ticks) {
    const y = scaleY(tick, axisName);
    out.push(
      `<line class="grid grid-h" x1="${plotL}" y1="${y}" x2="${plotR}" y2="${y}" stroke="var(--secondary-text-color,#888)" stroke-width="1" opacity="${GRID_OPACITY}"/>`
    );
  }
  return out.join("");
}

// The vertical room a value label's digits need, in em: the chart's sans
// face sets digits about 0.72 em tall, so 0.8 em clears them by a hair
// and keeps every label that never touched its neighbour (`valueAxis`).
const VALUE_LABEL_CLEAR_EM = 0.8;

function valueAxis(
  axis, xBase, plotT, plotB, plotH, side, inset, scaleY, axisName, unit,
  font, titleAnchor
) {
  const size = font || FONT_BASE;
  const out = [];
  const x = side === "left" ? xBase - inset : xBase + inset;
  const anchor = side === "left" ? "end" : "start";
  const tx = side === "left" ? x - 5 : x + 5;
  // Labelled as often as the panel's height allows, like `timeAxis`: a
  // label whose digits would reach the last one drawn is dropped and its
  // tick mark kept. The tick count is fixed before the panels are sized, so
  // a short panel -- one squeezed by the wood lane at 375 px -- would
  // otherwise stack its labels into one another (#2841).
  let lastLabelY = null;
  for (const tick of axis.ticks) {
    const y = scaleY(tick, axisName);
    if (lastLabelY === null || Math.abs(y - lastLabelY) >= size * VALUE_LABEL_CLEAR_EM) {
      lastLabelY = y;
      out.push(
        `<text x="${tx}" y="${y + size / 3}" font-size="${size}" text-anchor="${anchor}" fill="var(--secondary-text-color,#888)">${esc(
            fmtTick(tick)
          )}</text>`
      );
    }
    const t1 = side === "left" ? x - 3 : x + 3;
    out.push(
      `<line x1="${x}" y1="${y}" x2="${t1}" y2="${y}" stroke="var(--secondary-text-color,#aaa)" stroke-width="0.75"/>`
    );
  }
  // The title sits on the strip above the plot frame, normally running away
  // from the chart like the tick labels do. When that would run it into the
  // next axis out, the caller flips it to the other side of its own axis
  // line, where the strip above the plot is empty. The gap scales with the
  // font (D4-01) so a boosted compact font does not sit on the frame.
  // Clamped to the svg's own top edge: the strip above the plot is where the
  // unit belongs, but at a boosted compact font (D4-01) -- and at the
  // dialog's 15 units, which already did this before the boost -- the
  // ascender ran off the top of the chart.
  //
  // P9-f61a (2026-09-26): a fix was tried here (clearing the topmost tick's
  // own measured position by a full line height) and reverted -- the
  // finder's own RCA grid (4f3b9d4f) shows this offset does not collide with
  // any tick at this merge base, and the tried fix instead clipped the title
  // off the top of the svg on 388 of the grid's cells. See F6.2's PR body
  // Forward-carry for the disposition.
  const uy = Math.max(size * 0.8, plotT - 5.2 * (size / FONT_BASE));
  const ta = titleAnchor || anchor;
  const ux = ta === "end" ? x - 5 : x + 5;
  out.push(
    `<text x="${ux}" y="${uy}" font-size="${size}" text-anchor="${ta}" fill="var(--secondary-text-color,#888)">${esc(
        unit
      )}</text>`
  );
  return out.join("");
}

// How heavily a band's envelope is filled. Bounded from both sides and both
// bounds are measured, by sweeping every opacity rather than by argument:
// too light and the fill stops clearing the 1.3:1 perceptibility floor this
// card applies to a graphic that is not required to read the chart, and the
// heavier it gets the more of the curve it is explaining it hides.
//
// A band is a tint of the very colour it surrounds, so leaving the curve at
// 3:1 against it pulls the other way. On #558's palette a white card had no
// opacity meeting both; on R9-UI-4's palette of record each theme has a
// window and this value sits inside both (tests/card.mjs sweeps them).
const BAND_FILL_OPACITY = 0.28;

/** The filled region between a band's two edges.
 *
 * Two dashed edges leave the reader to join them by eye, and a reader who
 * does not read them as a pair reads them as two more predicted temperatures
 * -- the misreading `band` exists in SERIES_DEFS to stop. Filling between
 * them says "one envelope" before anything is read.
 *
 * A run breaks wherever either edge has a hole, for the same reason the edges
 * themselves break: an envelope drawn across a gap claims evidence that is
 * not there. The break is decided on the union of both edges' sample times,
 * so a hole in either one ends the run.
 */
function bandEnvelope(s, scaleX, scaleY) {
  if (!s.band) return "";
  const lo = new Map(fieldPoints(s, s.band.lo).map((p) => [p.t, p.v]));
  const hi = new Map(fieldPoints(s, s.band.hi).map((p) => [p.t, p.v]));
  if (!lo.size || !hi.size) return "";
  const runs = [];
  let run = [];
  for (const t of [...new Set([...lo.keys(), ...hi.keys()])].sort((a, b) => a - b)) {
    if (lo.has(t) && hi.has(t)) run.push(t);
    else {
      if (run.length > 1) runs.push(run);
      run = [];
    }
  }
  if (run.length > 1) runs.push(run);

  const out = [];
  for (const times of runs) {
    const at = (m) => times.map((t) => ({ x: scaleX(t), y: scaleY(m.get(t), s.axis) }));
    // Smoothed with the same curve the edges are drawn with, so the fill ends
    // exactly under them rather than beside them.
    const back = smoothLine(at(hi).reverse()).replace(/^M/, "L");
    out.push(
      `<path class="series band" data-key="${s.key}" pointer-events="none" d="${
        smoothLine(at(lo))} ${back} Z" fill="${s.color}" fill-opacity="${BAND_FILL_OPACITY}" stroke="none"/>`
    );
  }
  return out.join("");
}

function seriesPath(s, scaleX, scaleY, plotB) {
  const out = [];
  // Under its own edges and under the tank curve, so neither is tinted by it.
  const envelope = bandEnvelope(s, scaleX, scaleY);
  if (envelope) out.push(envelope);
  for (const line of s.lines) {
    const pts = line.points.map((p) => ({
      x: scaleX(p.t),
      y: scaleY(p.v, s.axis),
    }));
    if (!pts.length) continue;

    // D4-02: a single-point line has no second vertex to draw a
    // line-to from, so `<path>` alone paints nothing (a bare "M x y", or
    // for the area styles a zero-area triangle collapsed onto one x) --
    // yet the series still counts as `hasData` and its legend chip still
    // shows fully active. A visible dot is the honest reading of "one
    // sample exists", and keeps the chip's claim true.
    if (pts.length === 1) {
      out.push(
        `<circle class="series" data-key="${s.key}" pointer-events="none" cx="${pts[0].x.toFixed(2)}" cy="${pts[0].y.toFixed(2)}" r="3" fill="${s.color}"/>`
      );
      continue;
    }

    if (s.style === "stepArea" || s.style === "stepBars") {
      const stepD = steppedLine(pts);
      const baseY = plotB;
      const areaD =
        stepD +
        ` L ${pts[pts.length - 1].x.toFixed(2)} ${baseY.toFixed(2)}` +
        ` L ${pts[0].x.toFixed(2)} ${baseY.toFixed(2)} Z`;
      const fillOpacity =
        s.style === "stepBars" ? 0.35 : s.areaOpacity !== undefined ? s.areaOpacity : 0.18;
      if (fillOpacity) out.push(
        `<path class="series" data-key="${s.key}" pointer-events="none" d="${areaD}" fill="${s.color}" fill-opacity="${fillOpacity}" stroke="none"/>`
      );
      // `dash` is the non-colour channel two same-style series need to be
      // told apart (#558 C1); it rides on the stroke only, so the filled
      // area underneath still reads as one continuous region.
      const seriesDash = s.dash ? ` stroke-dasharray="${s.dash}"` : "";
      out.push(
        `<path class="series" data-key="${s.key}" pointer-events="none" d="${stepD}" fill="none" stroke="${s.color}" stroke-width="1.5"${seriesDash}/>`
      );
    } else {
      // The recorded past is drawn as the forecast is: HistorySource puts
      // it on the plan's own step grid, where the curve through its held
      // values is the plan's curve (tvofi, 2026-09-26). Bug 7's held steps
      // answered a curve through irregular recorder stamps; on the grid
      // there are none.
      const d = smoothLine(pts);
      const dash = line.primary
        ? ""
        : ` stroke-dasharray="3 3" stroke-opacity="0.7"`;
      out.push(
        `<path class="series" data-key="${s.key}" pointer-events="none" d="${d}" fill="none" stroke="${s.color}" stroke-width="1.8"${dash}/>`
      );
    }
  }
  return out.join("");
}

/** A point as an SVG path writes it, to two decimals. */
function pathPoint(p) {
  return `${p.x.toFixed(2)} ${p.y.toFixed(2)}`;
}

function steppedLine(pts) {
  let d = `M ${pathPoint(pts[0])}`;
  for (let i = 1; i < pts.length; i++) {
    d += ` L ${pathPoint({ x: pts[i].x, y: pts[i - 1].y })}`;
    d += ` L ${pathPoint(pts[i])}`;
  }
  return d;
}

function smoothLine(pts) {
  if (pts.length < 3) {
    let d = `M ${pathPoint(pts[0])}`;
    for (let i = 1; i < pts.length; i++) d += ` L ${pathPoint(pts[i])}`;
    return d;
  }
  let d = `M ${pathPoint(pts[0])}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[i - 1] || pts[i];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[i + 2] || p2;
    let c1x = p1.x + (p2.x - p0.x) / 6;
    const c1y = p1.y + (p2.y - p0.y) / 6;
    let c2x = p2.x - (p3.x - p1.x) / 6;
    const c2y = p2.y - (p3.y - p1.y) / 6;
    // A control point may not leave its own segment's x range. The
    // neighbour-based 1/6 assumes even spacing, which a plan's 15-minute
    // grid is and recorded state history is not: the recorder writes a
    // state only on CHANGE, so a stable overnight stretch beside dense
    // heating puts a narrow gap next to a wide one, the control x lands
    // beyond the far knot, and the bezier then runs BACKWARD in x between
    // knots -- a temperature trace that loops through time (the owner's
    // report on #1286). Clamped to the segment's own x range -- in
    // whichever direction the path runs, because the confidence band's
    // return stroke draws right-to-left by design -- the convex hull
    // property keeps every sampled x inside the segment, so a forward
    // trace never runs backward however pathological the spacing. On even
    // spacing (and on the forecast's own mildly uneven junctions, where
    // the authored control points already sit inside) the clamp is a
    // no-op and every path the card drew before renders byte-identically.
    const xLo = Math.min(p1.x, p2.x);
    const xHi = Math.max(p1.x, p2.x);
    c1x = Math.min(Math.max(c1x, xLo), xHi);
    c2x = Math.min(Math.max(c2x, xLo), xHi);
    d += ` C ${c1x.toFixed(2)} ${c1y.toFixed(2)} ${c2x.toFixed(2)} ${c2y.toFixed(
        2
      )} ${pathPoint(p2)}`;
  }
  return d;
}

/** Hatched bands over every span where space and hot water share steps.
 *
 * Only when both power series are visible — hiding a channel hides its
 * half of the story, and a band explaining an invisible series would be
 * noise. The native <title> answers the "is this double-booking?"
 * question right where it is asked.
 */
function sharedSpanBands(
  seriesList, scaleX, plotT, plotB, plotL, plotR, nextPatternId
) {
  const powerSeries = (field) =>
    (seriesList || []).find(
      (s) => s.field === field && s.visible && s.hasData
    );
  const space = powerSeries("space_power");
  const dhw = powerSeries("dhw_power");
  if (!space || !dhw) return "";
  // Through the field helper, not `lines[0]`: a hole anywhere in a power
  // series splits it into segments, and the span search needs all of them.
  const pointsOf = (s) => fieldPoints(s, s.field);
  const spacePts = pointsOf(space);
  const dhwPts = pointsOf(dhw);
  if (spacePts.length < 2 || dhwPts.length < 2) return "";
  const spaceAt = new Map(spacePts.map((p) => [p.t, p.v]));
  let step = Infinity;
  for (let i = 1; i < dhwPts.length; i++) {
    step = Math.min(step, dhwPts[i].t - dhwPts[i - 1].t);
  }
  if (!Number.isFinite(step) || step <= 0) return "";
  const spans = [];
  for (const p of dhwPts) {
    const sv = spaceAt.get(p.t);
    if (p.v > 0.05 && sv !== undefined && sv > 0.05) {
      const last = spans[spans.length - 1];
      if (last && p.t <= last.end + step / 2) last.end = p.t + step;
      else spans.push({ start: p.t, end: p.t + step });
    }
  }
  if (!spans.length) return "";
  // The pattern id must be unique per chart: with the dialog open the
  // inline and expanded charts render into one shadow root, and two
  // <pattern> elements sharing an id is invalid markup that would
  // silently couple them. The caller hands the ids out.
  const pid = nextPatternId();
  const out = [
    `<defs><pattern id="${pid}" width="6" height="6"
        patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <line x1="0" y1="0" x2="0" y2="6"
          stroke="var(--secondary-text-color,#888)" stroke-width="1.4"/>
      </pattern></defs>`,
  ];
  for (const span of spans) {
    const x1 = Math.max(plotL, scaleX(span.start));
    const x2 = Math.min(plotR, scaleX(span.end));
    if (x2 <= x1) continue;
    // pointer-events none is load-bearing: the band spans the full plot
    // and paints after the what-if lanes, so without it a low-power
    // shared span would swallow the slot editor's drags and clicks.
    out.push(`<rect class="shared-band" pointer-events="none" x="${x1}" y="${plotT}" width="${
        x2 - x1
      }" height="${plotB - plotT}" fill="url(#${pid})" fill-opacity="0.18">
        <title>${esc(L("plan.shared_band_title"))}</title>
      </rect>`);
  }
  return out.join("");
}

// ---- The tooltip: pure functions from rows to markup -------------------------
// What the hover says. The host's `_onPointerMove` turns the pointer into a
// time, asks `tooltipRows` what is there, and writes the crosshair and the
// tooltip box; everything about WHAT is said lives here (PR 3 of #136).

/** The tooltip's rows at time `t`: one per named trace of every visible
 * series, then each series' expected-error band as a single ± row. `snapT`
 * is the first trace's nearest sample, which the crosshair snaps to; null
 * when no series has a point. `deps` are what the rows need from the plan:
 * the unit a series renders with, and whether the lower floor is modelled. */
function tooltipRows(series, t, { seriesUnit, isLowerModelled, actionMode }) {
  const visible = series.filter((s) => s.visible && s.hasData);
  const rows = [];
  let snapT = null;
  for (const s of visible) {
    // Every trace, not just the primary one. The house-temperature series
    // draws three traces and the tooltip used to report the room's value
    // for all of them, so hovering a 28 C zone line showed 21 C.
    //
    // Iterated per FIELD rather than per line: v5.2.0 lets holes break one
    // field into several segments, and one row per segment would report
    // the same trace two or three times over.
    const traces = [
      { field: s.field, primary: true, labelKey: s.labelKey },
    ].concat(extraFields(s));
    // A band's two edges are collapsed into the single ± figure they
    // actually carry, rather than reported as two absolute temperatures.
    const bandFields = s.band ? [s.band.lo, s.band.hi] : [];
    for (const line of traces) {
      if (bandFields.includes(line.field)) continue;
      const best = nearestPoint(s, line.field, t);
      if (!best) continue;
      if (snapT === null) snapT = best.t;
      rows.push({
        color: s.color,
        label: lineLabel(s, line, isLowerModelled),
        dashed: !line.primary,
        value: best.v,
        unit: seriesUnit(s),
        t: best.t,
        field: line.field,
        reason: best.reason,
        priceKnown: best.priceKnown,
      });
    }
    // ... and then the band, as one row, right under the line it brackets.
    for (const row of bandRow(s, t, seriesUnit(s))) rows.push(row);
  }
  // The actioned mode, state-first: what the pump was DOING at the hovered
  // moment, from heat_pump_action's own state history -- present on every
  // install, unlike the power attribute. A categorical row, not a number.
  if (actionMode) {
    const mode = actionMode(t);
    const act = series.find((x) => x.key === "actioned");
    if (mode && act && act.visible) {
      rows.push({
        color: act.color,
        label: L("tooltip.actioned"),
        dashed: false,
        mode,
        t,
      });
    }
  }
  return { rows, snapT };
}

/** The tooltip's body: the time, one line per row, the shared-step
 * sentence when the step is shared, why the plan is heating, and -- when
 * the host passes it -- why an idle step is idle (`whyHtml`, R9-UX-1). */
function tooltipHtml(rows, whyHtml) {
  const time = new Date(rows[0].t).toLocaleString(ACTIVE_LANG, {
    hour: "2-digit",
    minute: "2-digit",
  });
  const sharedHtml = sharedTooltipHtml(rows);
  const bodyHtml =
    `<div class="tt-time">${esc(time)}</div>` +
    rows
      .map(
        (r) =>
          `<div class="tt-row"><span class="dot" style="${dotStyle(
                r.color,
                r.dashed
              )}"></span>${esc(r.label)}: ${esc(
                r.mode !== undefined
                  ? r.mode
                  : (r.prefix || "") + fmtTick(r.value)
              )}${r.mode !== undefined ? "" : ` ${esc(r.unit)}`}</div>`
      )
      .join("") +
    sharedHtml +
    reasonHtml(rows) +
    (whyHtml || "");
  return bodyHtml;
}

/** Why the plan is heating at the hovered step, plus price provenance.
 *
 * Only reasons for steps that are actually heating are shown; "not heating"
 * is not an explanation anyone needs, and printing it for every idle hour
 * would bury the ones that matter. The one exception is a channel paused
 * by the pump's own operating mode: those steps carry no power, so the
 * hover would otherwise show nothing at all, and "the optimizer chose not
 * to" is exactly the wrong reading of a mode the unit itself enforces.
 */
const IDLE_FAMILY = new Set([
  "idle", "idle_other_channel", "idle_fuse", "idle_solar",
  "idle_dearer", "idle_coasting",
]);
// Most telling first: fitWhy drops the last line, so this is what a small
// card keeps.
const IDLE_SUB_ORDER = [
  "idle_fuse", "idle_other_channel", "idle_solar", "idle_dearer", "idle_coasting",
];
const IDLE_SUB_LINE = {
  idle_fuse: "why.sub_fuse",
  idle_other_channel: "why.sub_other",
  idle_solar: "why.sub_solar",
  idle_dearer: "why.sub_dearer",
  idle_coasting: "why.sub_coasting",
};

function reasonHtml(rows) {
  const out = [];
  const seen = new Set();
  // Which channel a pump_mode reason belongs to: several series read the
  // same forecast (the house temperatures ride the space plan's points),
  // so the reason can surface on a row whose field says nothing about the
  // channel. Decide once, from the channel rows themselves, before the
  // per-row loop dedupes the code away.
  const pumpModeChannel = rows.some((r) => r.reason === "pump_mode")
    ? rows.find((r) => r.reason === "pump_mode" &&
        (r.field === "dhw_power" || r.field === "space_power"))
    : undefined;
  const pumpModeKey = !pumpModeChannel
    ? null
    : pumpModeChannel.field === "dhw_power"
      ? "reasons.pump_mode_dhw"
      : "reasons.pump_mode_space";
  for (const r of rows) {
    const pumpMode = r.reason === "pump_mode";
    if ((!r.reason || IDLE_FAMILY.has(r.reason)) && !pumpMode) continue;
    if (seen.has(r.reason)) continue;
    seen.add(r.reason);
    let label;
    if (pumpMode) {
      // Channel-aware where the channel is known; the generic wording
      // otherwise. "Cannot do this" was true but never actionable.
      label = L(pumpModeKey || "reasons.pump_mode");
    } else {
      label = REASON_LABELS[r.reason]
        ? L(REASON_LABELS[r.reason])
        : r.reason;
    }
    out.push(`<div class="tt-reason">${esc(label)}</div>`);
  }
  if (rows.some((r) => r.priceKnown === false)) {
    out.push(
      `<div class="tt-reason">${esc(L("plan.price_estimated"))}</div>`
    );
  }
  return out.join("");
}

/** The tooltip's shared-step line, or "" when this step is not shared.
 *
 * A step carrying both circuits is the pump splitting the quarter hour,
 * and the hover tooltip is where that question is actually asked. Both
 * rows must come from the SAME timestamp: each series snaps to its own
 * nearest point, and with mismatched grids (a stale third-party sensor)
 * the two nearest points can be hours apart — pairing those would claim
 * sharing the band correctly refuses to draw.
 */
function sharedTooltipHtml(rows) {
  const rowByField = (f) => (rows || []).find((r) => r.field === f);
  const spaceRow = rowByField("space_power");
  const dhwRow = rowByField("dhw_power");
  if (
    !spaceRow ||
    !dhwRow ||
    spaceRow.t !== dhwRow.t ||
    !(spaceRow.value > 0.05) ||
    !(dhwRow.value > 0.05)
  ) {
    return "";
  }
  return `<div class="tt-shared">${L("plan.shared_step_tooltip", {
      kw: esc(fmtTick(spaceRow.value + dhwRow.value)),
    })}</div>`;
}

// ---- Why an idle step is idle (R9-UX-1) -------------------------------------
// reasonHtml names what a heating step is for and stays silent on an idle
// one. This says why the plan likely left the hovered step idle, from the
// per-step fields the plan sensors already publish and nothing else: the
// step's price rank within the horizon, the run it coasts on, the next run,
// the tank against the published hot-water minimum, and the solar surplus
// ahead. The room floor and the fuse cap are not published per step, so they
// are never claimed; the backend's exact sub-codes (R9-UX-5) are what will
// turn "likely because" into "because".

/** A step is running when it draws more than this, the threshold
 * `sharedTooltipHtml` already uses for a channel that is on. */
const WHY_RUNNING_KW = 0.05;

function whyClock(ms) {
  return new Date(ms).toLocaleString(ACTIVE_LANG, {
    hour: "2-digit",
    minute: "2-digit",
  });
}

/** The explanation for the idle channels at the hovered step, or "".
 * `ctx` is `{ space, dhw, dhwMin, priceUnit }`: the two published
 * forecasts, the published hot-water minimum (null when not published) and
 * the price unit. Both channels idle at once share one block and one price
 * line, which keeps the box short enough to stay inside a small chart; the
 * house and outdoor temperatures are already the tooltip's own rows. */
function idleWhyHtml(rows, ctx) {
  const idle = [];
  let t = null;
  for (const ch of ["space", "dhw"]) {
    const row = (rows || []).find((r) => r.field === `${ch}_power`);
    if (!row || row.value > WHY_RUNNING_KW) continue;
    if (row.reason && !IDLE_FAMILY.has(row.reason)) continue;
    const fc = ctx[ch] || [];
    const ts = fc.map((p) => Date.parse(p.t));
    const i = ts.indexOf(Number(row.t));
    if (i < 0) continue;
    if (t === null) t = ts[i];
    idle.push({ ch, fc, ts, i, reason: row.reason });
  }
  if (!idle.length) return "";
  const { ts: headTs, i: headI } = idle[0];
  const step =
    headI + 1 < headTs.length ? headTs[headI + 1] - headTs[headI]
      : headI > 0 ? headTs[headI] - headTs[headI - 1] : 900000;
  const exact = [...new Set(
    idle.map((x) => x.reason).filter((r) => IDLE_SUB_LINE[r])
  )].sort((a, b) => IDLE_SUB_ORDER.indexOf(a) - IDLE_SUB_ORDER.indexOf(b));
  const head = idle.length > 1 ? "why.both_off" : `why.${idle[0].ch}_off`;
  const whyBlock = (label, lines) => (
    `<div class="tt-why"><span class="why-head">` +
    `${esc(`${whyClock(t)}\u2013${whyClock(t + step)}`)} \u00b7 ` +
    `${esc(L(head))}. ${esc(L(label))}</span><ul>` +
    lines.map((l) => `<li>${esc(l)}</li>`).join("") +
    `</ul></div>`
  );
  // A published sub-code replaces the inferred lines. It is the exact
  // reason; the likely-because list is what remains when there is none.
  if (exact.length) {
    return whyBlock("why.because", exact.map((r) => L(IDLE_SUB_LINE[r])));
  }
  const unit = ctx.priceUnit || "";
  const money = (v) => Number(v).toFixed(2);
  const lines = [];

  // Where the step's price sits in the horizon. Only a step in the dearer
  // half is explained by its price; a cheap idle step is idle for another
  // reason the published fields do not carry.
  const { fc: pfc, i: pi } = idle[0];
  const prices = pfc.map((q) => Number(q.price)).filter(Number.isFinite);
  const price = Number(pfc[pi].price);
  if (prices.length > 1 && Number.isFinite(price)) {
    const pct = Math.ceil(
      (100 * prices.filter((v) => v >= price).length) / prices.length
    );
    if (pct <= 50) {
      lines.push(L("why.price_rank", { price: money(price), unit, pct,
        min: money(Math.min(...prices)) }));
    }
  }

  const { ts: sts, i: si } = idle[0];
  for (const { ch, fc, ts, i } of idle) {
    const running = (k) => Number(fc[k][`${ch}_power`]) > WHY_RUNNING_KW;
    // The run it coasts on: the last stretch of running steps before it.
    let end = i - 1;
    while (end >= 0 && !running(end)) end--;
    if (end >= 0) {
      let start = end;
      while (start > 0 && running(start - 1)) start--;
      lines.push(L(`why.coast_${ch}`, {
        from: whyClock(ts[start]), to: whyClock(ts[end] + step) }));
    }
    // The next run.
    let next = i + 1;
    while (next < fc.length && !running(next)) next++;
    if (next < fc.length) {
      lines.push(L(`why.next_${ch}`, { time: whyClock(ts[next]),
        price: money(fc[next].price), unit }));
    }
    // The tank against the published minimum, only when it is above it.
    const temp = Number(fc[i].dhw_temp);
    const min = ctx.dhwMin;
    if (ch === "dhw" && min !== null && min !== undefined &&
        Number.isFinite(temp) && Number.isFinite(Number(min)) && temp > min) {
      lines.push(L("why.tank_above", { temp: temp.toFixed(1), min }));
    }
  }

  // The solar surplus ahead, from the space plan's published surplus.
  const sp = ctx.space || [];
  const pv = (q) => Number(q && q.pv_surplus);
  const s0 = sp.findIndex((q) => Date.parse(q.t) >= t && pv(q) > WHY_RUNNING_KW);
  if (s0 >= 0) {
    let peak = pv(sp[s0]);
    for (let k = s0 + 1; k < sp.length && pv(sp[k]) > WHY_RUNNING_KW; k++) {
      peak = Math.max(peak, pv(sp[k]));
    }
    lines.push(L("why.solar_ahead", { kw: peak.toFixed(1),
      time: whyClock(Date.parse(sp[s0].t)) }));
  }

  if (!lines.length) return "";
  return whyBlock("why.likely", lines);
}
/** Keep the tooltip inside a chart `cap` px tall by shortening the idle
 * explanation, its last (least telling) line first. The explanation is
 * dropped whole when even its heading does not fit. If the box is still
 * too tall, the step's reason line goes next. On the phone-width dialog's chart, at the 12 px
 * floor, a shared step's value rows and sentence alone nearly fill it.
 * Text is omitted, never clipped: the box cannot scroll, so a clipped line
 * is one nobody can read. The value rows and the shared-step sentence are
 * left alone. `offsetHeight` is 0 or absent before layout, and then there
 * is nothing to measure against. */
function fitWhy(tt, cap) {
  const tall = () => Number(tt.offsetHeight) > cap;
  if (!(cap > 0) || !tall()) return;
  // removeChild rather than remove(): the Node test DOM has only the former.
  const drop = (n) => n.parentNode && n.parentNode.removeChild(n);
  const why = tt.querySelector(".tt-why");
  if (why) {
    const items = [...why.querySelectorAll("li")];
    while (items.length && tall()) drop(items.pop());
    if (tall() || !why.querySelector("li")) drop(why);
  }
  for (const sel of [".tt-reason", ".tt-shared"]) {
    const el = tt.querySelector(sel);
    if (el && tall()) drop(el);
  }
}

// ---- Legend ---------------------------------------------------------------
// The series chips under the header and in the dialog, and the one piece of
// state they toggle: which series are hidden. Seeded from the config's
// `series` map and the browser's localStorage when the config arrives, saved
// on every click, and part of the render signature so a toggle redraws.
// Uses `host.config`, `host.plan` (units and labels) and
// `host.renderForced()`. PR 4a of #136.
class Legend {
  constructor(host) {
    this.host = host;
    // key -> true when hidden.
    this.hidden = {};
    this.onChipClick = this.onChipClick.bind(this);
  }

  /** The legend's part of the render signature: a toggle must redraw even
   * when no plan data changed. */
  signature() {
    return JSON.stringify(this.hidden);
  }

  /** Wire every chip in `root` -- both copies, when the dialog is open. */
  attach(root) {
    root
      .querySelectorAll(".chip")
      .forEach((el) => el.addEventListener("click", this.onChipClick));
  }

  // Two cards can plot the same entities — a 24 h card on the wall panel
  // dashboard and a 48 h card with its own title on another — so the key
  // carries the card's config identity (title + hours), not just its data
  // sources. Otherwise a series toggled off on one card silently disappears
  // from the other.
  storageKey(cfg) {
    const title = cfg.title !== undefined ? cfg.title : "";
    // The legacy key is this one's prefix.
    return `${this.storageKeyLegacy(cfg)}:${title}:${cfg.hours}`;
  }

  /** The pre-v4.2.0 key, read as a fallback so an upgrade does not silently
   * drop every saved series toggle. Writes always go to the new key. */
  storageKeyLegacy(cfg) {
    return `${CARD_TAG}:${cfg.space_entity}:${cfg.dhw_entity}`;
  }

  load(cfg) {
    const hidden = {};
    for (const s of SERIES_DEFS) if (s.hiddenByDefault) hidden[s.key] = true;
    // Config-provided initial visibility: `false` hides, `true` shows a
    // series that starts hidden.
    if (cfg.series) {
      for (const [k, v] of Object.entries(cfg.series)) {
        if (v === false) hidden[k] = true;
        else if (v === true && hidden[k]) hidden[k] = false;
      }
    }
    // localStorage overrides config so user toggles survive reloads.
    try {
      if (typeof localStorage !== "undefined") {
        const raw =
          localStorage.getItem(this.storageKey(cfg)) ||
          localStorage.getItem(this.storageKeyLegacy(cfg));
        if (raw) {
          const saved = JSON.parse(raw);
          if (saved && typeof saved === "object") {
            for (const s of SERIES_DEFS) {
              if (typeof saved[s.key] === "boolean") {
                hidden[s.key] = saved[s.key];
              }
            }
          }
        }
      }
    } catch (e) {
      /* ignore malformed storage */
    }
    return hidden;
  }

  save() {
    try {
      if (typeof localStorage !== "undefined" && this.host.config) {
        localStorage.setItem(
          this.storageKey(this.host.config),
          JSON.stringify(this.hidden)
        );
      }
    } catch (e) {
      /* ignore quota / disabled storage */
    }
  }

  /** `idPrefix` scopes the note ids to one COPY of the legend. The dialog
   * renders a second legend beside the inline one in the same shadow root, so
   * an id minted per series alone is minted twice -- and a duplicate id makes
   * the aria-describedby that points at it ambiguous. */
  html(series, idPrefix) {
    const isLowerModelled = () => this.host.plan.lowerFloorModelled();
    // Notes rescued out of `title=`, in chip order. A `title` renders on
    // hover and on nothing else: a keyboard user never reaches it and a
    // touch device has no hover to give, so a sentence that is the only
    // explanation of a trace cannot live there. It is drawn under the chips
    // and pointed at by `aria-describedby`, which is what makes it the
    // chip's description rather than a caption next to it.
    const noteRows = [];
    const chips = SERIES_DEFS.map((def) => {
      const s = series.find((x) => x.key === def.key);
      const hasData = s ? s.hasData : false;
      if ((def.style === "band" || def.chipNeedsData) && !hasData) return "";
      const hidden = !!this.hidden[def.key];
      const cls = "chip" + (hidden ? " off" : "") + (hasData ? "" : " nodata");
      const label = L(def.labelKey);
      // One chip per series, never one per rendered line.
      //
      // v5.1.7 gave every trace of a multi-line series its own chip so the
      // house-temperature zones could be named. Every chip carries the
      // series' `data-key`, because per-line visibility does not exist — so
      // that series showed three chips in one colour, any of which hid all
      // three lines at once. Three controls doing one job is worse than one,
      // so the naming stays where it points at a single trace: the tooltip
      // has a row per line, and the chip's title lists what else rides on
      // the line it toggles.
      //
      // The chip now stands for the series rather than for its primary
      // trace, which also settles a case the per-line version got wrong:
      // with the primary field absent but the extras present, a solid
      // "House temperature" chip was emitted for a line nothing drew.
      //
      // v5.2.0 enumerates them with `extraFields()`, not `lines`: a hole now
      // splits one field into several drawn paths, and a confidence band's
      // two edges are one envelope with one name. Listing `lines` here would
      // print "Lower floor, Lower floor, Lower floor" — saying a thing three
      // times, in the title written to stop saying it twice.
      const extras = extraFields(s);
      const unit = this.host.plan.seriesUnit(def);
      // ... and any sentence a trace needs beyond its name rides along
      // after them. Only the expected-error band has one: "Upper floor"
      // explains itself, a dashed pair hugging the tank curve does not, and
      // this title is now the one place a puzzled reader can look.
      const notes = extras
        .map((line) => lineNote(s || def, line))
        .filter(Boolean)
        .join(" ");
      const noteId = notes ? `hpo-note-${idPrefix || ""}${def.key}` : "";
      if (notes) noteRows.push({ id: noteId, text: notes });
      const title = extras.length
        ? L("legend.multi_trace_title", {
            label,
            unit,
            names: extras.map((line) => lineLabel(def, line, isLowerModelled)).join(", "),
          })
        : `${label} (${unit})${def.noteKey ? ` – ${L(def.noteKey)}` : ""}`;
      return `<button type="button" class="${cls}" data-key="${
        def.key
      }" aria-pressed="${hidden ? "false" : "true"}"${
        noteId ? ` aria-describedby="${noteId}"` : ""
      } title="${esc(title)}">
        <span class="dot" style="${dotStyle(seriesPaint(def), !!def.dash)}"></span>${esc(
        label
      )}
      </button>`;
    }).join("");
    const noteHtml = noteRows
      .map((n) => `<p class="legend-note" id="${n.id}">${esc(n.text)}</p>`)
      .join("");
    return `<div class="legend"><span class="legend-chips">${chips}</span>${noteHtml}</div>`;
  }

  onChipClick(ev) {
    // A legend click must not also count as a click on the card, or toggling a
    // series would open the expanded view every time.
    if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
    const el = ev.currentTarget;
    const key = el.getAttribute("data-key");
    if (!key) return;
    this.hidden[key] = !this.hidden[key];
    this.save();
    this.host.renderForced();
  }
}

// ---- The headline row: pure functions of the plan source ------------------
// The compact stats row under the header -- projected savings, the
// optimization score with its click-opened breakdown, the first line of the
// plan narrative -- and its part of the render signature. Everything here is
// a function of `PlanSource` and the config; the one piece of state, whether
// the breakdown is open, stays on the card (`_scoreOpen`) with the click
// handlers that flip it. PR 4a of #136.

/** One entity state as a re-render signature part: its state and when it was
 * last written, or "-" with no state. A missing `last_updated` reads as an
 * empty stamp. The headline, advisor and health signatures all build theirs
 * from it. */
function stateSignature(st) {
  return st ? `${st.state}@${st.last_updated || ""}` : "-";
}

/** The headline sensors' contribution to the re-render signature.
 *
 * `indoor` is the indoor-temperature sensor's state (or null) and `now` the
 * render clock: the tile row reads both, and neither is a plan sensor, so
 * without them here a new indoor reading or the next plan step's price
 * would never redraw a card whose plan had not changed (R9-UI-3). */
function headlineSignature(plan, cfg, indoor, now) {
  if (!cfg.show_stats) return "off";
  return HEADLINE_SUFFIXES.map((sfx) => stateSignature(plan.statEntity(sfx))).concat(
    stateSignature(indoor),
    String(priceNow(plan, now)),
  ).join("~");
}

// ---- The tile row and the status pill (R9-UI-3, #1791) ---------------------
// Pure functions of the plan source, like the headline above: four figures
// in one tile style (price now, planned heating, plan cost, indoor -- D2b)
// and the header's one-word plan state. Every input is a state the
// integration already publishes; nothing here asks the backend for more.

/** The measured indoor temperature's state object, or null.
 *
 * The sensor the chart's corner "now" reading already resolves: the upper
 * floor in two-zone mode and the room otherwise, both written from one read. */
function indoorState(host) {
  const id = host.histSource.entityIds().indoor;
  const states = host._hass && host._hass.states;
  return (id && states && states[id]) || null;
}

/** An indoor state as a finite number, or null while it has no live value. */
function indoorValue(st) {
  if (!st || st.state === "unavailable" || st.state === "unknown") return null;
  const n = Number(st.state);
  return Number.isFinite(n) ? n : null;
}

/** The plan's price for the step covering `now`, or null.
 *
 * The space plan's forecast first and the hot-water plan's after it, the
 * order the chart's price series reads them in. A step covers `now` from its
 * own start to the next step's; the last step is taken to be as long as the
 * one before it, and a `now` outside the horizon has no price. */
function priceNow(plan, now) {
  for (const kind of ["space", "dhw"]) {
    const fc = plan.forecast(plan.resolveEntity(kind));
    if (!Array.isArray(fc) || !fc.length) continue;
    let hit = -1;
    for (let i = 0; i < fc.length; i++) {
      const t = Date.parse(fc[i] && fc[i].t);
      if (!Number.isFinite(t) || t > now) break;
      hit = i;
    }
    if (hit < 0) continue;
    if (hit === fc.length - 1) {
      const step = hit > 0 ? Date.parse(fc[hit].t) - Date.parse(fc[hit - 1].t) : 0;
      if (!(now < Date.parse(fc[hit].t) + step)) continue;
    }
    const v = Number(fc[hit].price);
    if (fc[hit].price !== null && fc[hit].price !== undefined && Number.isFinite(v)) {
      return v;
    }
  }
  return null;
}

/** A plan attribute summed over the plan sensors that publish it, or null. */
function planTotal(plan, attr) {
  let sum = null;
  for (const kind of ["space", "dhw"]) {
    const st = plan.stateOf(plan.resolveEntity(kind));
    if (!st || st.state === "unavailable" || st.state === "unknown") continue;
    const raw = st.attributes && st.attributes[attr];
    const v = Number(raw);
    if (raw === null || raw === undefined || raw === "" || !Number.isFinite(v)) continue;
    sum = (sum === null ? 0 : sum) + v;
  }
  return sum;
}

/** The tile row, or nothing when `show_stats` is off or no figure exists. */
function tilesHtml(plan, cfg, indoor, now) {
  if (!cfg.show_stats) return "";
  const tiles = [];
  const price = priceNow(plan, now);
  if (price !== null) {
    tiles.push({ key: "price", accent: true, label: L("tiles.price_now"),
      value: price.toFixed(2), unit: plan.priceUnit() });
  }
  const energy = planTotal(plan, "total_energy_kwh");
  if (energy !== null) {
    tiles.push({ key: "energy", label: L("tiles.planned"), title: L("tiles.planned_title"),
      value: energy.toFixed(1), unit: "kWh" });
  }
  const cost = planTotal(plan, "total_cost");
  if (cost !== null) {
    tiles.push({ key: "cost", label: L("tiles.cost"), title: L("tiles.cost_title"),
      value: cost.toFixed(2), unit: plan.currency() });
  }
  const temp = indoorValue(indoor);
  if (temp !== null) {
    const unit = (indoor.attributes && indoor.attributes.unit_of_measurement) || "°C";
    tiles.push({ key: "indoor", label: L("tiles.indoor"), value: temp.toFixed(1), unit });
  }
  if (!tiles.length) return "";
  return `<div class="tiles">${tiles
    .map(
      (t) =>
        `<div class="tile${t.accent ? " accent" : ""}" data-tile="${t.key}"` +
        `${t.title ? ` title="${esc(t.title)}"` : ""}>` +
        `<span class="tile-k">${esc(t.label)}</span>` +
        `<span class="tile-v"><span class="tile-n">${esc(t.value)}</span>` +
        `<span class="tile-u">${esc(t.unit)}</span></span></div>`
    )
    .join("")}</div>`;
}

// The integration's own staleness rule (coordinator.py, `_plan_is_stale`): a
// plan is stale once it is older than three solve intervals, and never
// sooner than 90 minutes. Mirrored, not imported -- the card cannot read the
// coordinator -- and the interval is read off what the integration does
// publish (see `planAge`).
const PLAN_STALE_INTERVALS = 3;
const PLAN_STALE_FLOOR_MIN = 90;
const DEFAULT_SOLVE_INTERVAL_MIN = 30;

/** Minutes since the last solve and the age past which the plan is stale,
 * or null while the last-optimization sensor has no time.
 *
 * The solve interval is not published, but its effect is: every cycle sets
 * the next-optimization sensor to that cycle's time plus the interval, so
 * the sensor's state minus its own `last_changed` IS the configured interval.
 * When that cannot be read the integration's default stands in. */
function planAge(plan, now) {
  const last = plan.statEntity("_last_optimization");
  const at = last ? Date.parse(last.state) : NaN;
  if (!Number.isFinite(at)) return null;
  const next = plan.statEntity("_next_optimization");
  const est = next ? (Date.parse(next.state) - Date.parse(next.last_changed)) / 60000 : NaN;
  const interval = Number.isFinite(est) && est > 0 && est <= 24 * 60
    ? est : DEFAULT_SOLVE_INTERVAL_MIN;
  return {
    minutes: Math.max(0, (now - at) / 60000),
    limit: Math.max(PLAN_STALE_INTERVALS * interval, PLAN_STALE_FLOOR_MIN),
  };
}

// The binary sensors the header and the health page read off the plan's device.
const INPUT_PROBLEM_SUFFIX = "_input_problem";
const EXTERNAL_HEAT_SUFFIX = "_external_heat_source";

/** An entity of `domain` on the plan sensors' device: its state object, or null.
 *
 * Its id is the resolved plan sensor's with the plan suffix swapped for
 * `suffix`, so the read stays scoped to this card's config entry, as
 * `statEntity` scopes the headline sensors; a scan by suffix alone could
 * read another entry's entity. */
function planTwin(plan, domain, suffix) {
  for (const [kind, planSuffixes] of Object.entries(PLAN_ID_DERIVE)) {
    const planId = plan.resolveEntity(kind) || "";
    const sfx = planSuffixes.find((s) => planId.endsWith(s));
    const st = sfx && plan.stateOf(`${domain}.${planId.slice(planId.indexOf(".") + 1, -sfx.length)}${suffix}`);
    if (st) return st;
  }
  return null;
}

/** A binary sensor on the plan sensors' device (`planTwin`). */
function planBinaryTwin(plan, suffix) {
  return planTwin(plan, "binary_sensor", suffix);
}

/** An entity of `domain` with `translationKey` on the plan sensor's own
 * device, from `hass.entities` (the frontend's registry display entries carry
 * `device_id` and `translation_key`), for an entity renamed off the twin id.
 * Never a domain-wide scan: another entry's entity is on another device. */
function deviceTwin(plan, domain, translationKey) {
  const ents = (plan.hass && plan.hass.entities) || {};
  for (const kind of Object.keys(PLAN_ID_DERIVE)) {
    const own = ents[plan.resolveEntity(kind) || ""];
    const device = own && own.device_id;
    if (!device) continue;
    for (const [id, e] of Object.entries(ents)) {
      if (id.startsWith(`${domain}.`) && e && e.device_id === device &&
          e.translation_key === translationKey) {
        const st = plan.stateOf(id);
        if (st) return st;
      }
    }
  }
  return null;
}

// The card's boost strip (R11-OWNER-BOOST-DURATION): one row per boost switch
// this card's entry has, read off the switch, written through `set_boost`.
const BOOST_ROWS = [
  { channel: "dhw", suffix: "_dhw_boost", key: "dhw_boost", block: "_block_dhw", blockKey: "block_dhw" },
  { channel: "space", suffix: "_boost_space", key: "boost_space", block: "_block_space", blockKey: "block_space" },
];
// The pills, hours; the longest is the integration's BOOST_MAX_HOURS.
// The block row (same panel, `set_boost` with `channel: "all", block: true`).
const BLOCK_ROW = { channel: "block" };
const BOOST_PILL_HOURS = [2, 4, 6, 8];
const BOOST_MAX_MIN = 480;
const BOOST_EXTEND_MIN = 60;
// How long a tap waits for its switch to read on before the row lets go.
const BOOST_START_TIMEOUT_MS = 15000;
// The countdown's minute resolution needs no faster tick than this.
const BOOST_TICK_MS = 30000;

/** A running boost's window from its switch's attributes, or null. */
function boostWindow(st) {
  const a = (st && st.attributes) || {};
  const start = Date.parse(a.started_at);
  const end = Date.parse(a.finishes_at);
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return null;
  return { start, end };
}

/** The boost row's rules, emitted with the row alone, so a card with no
 * boost switch carries the stylesheet it carried before the row existed.
 * The pills, +1 h and Stop take the card's target floor (`cardStyleBlock`),
 * keyed on the same `_coarsePointer()`. */
function boostStyleBlock(darkMode) {
  const floor = _coarsePointer() ? TARGET_MIN_PX_COARSE : TARGET_MIN_PX;
  return `<style>${themeFallbacks(`
      .boost-pill, .boost-act {
        min-height: ${floor}px; min-width: ${floor}px; box-sizing: border-box;
      }
      /* The boost row: a segmented group of pills while off, a countdown
         with a depleting bar, +1 h and Stop while on. */
      .boost-strip {
        display: flex; flex-direction: column; gap: var(--hpo-space-2, 8px);
        margin: var(--hpo-space-2, 8px) 0;
      }
      .boost-row {
        display: flex; flex-wrap: wrap; align-items: center;
        gap: var(--hpo-space-2, 8px); font-size: var(--hpo-text-sm, 13px);
        color: var(--hpo-ink, #212121);
      }
      .boost-label { flex: 0 0 auto; min-width: 8em; font-weight: 600; }
      .boost-pills {
        display: inline-flex; border: 1px solid var(--hpo-accent, #026aa8);
        border-radius: var(--hpo-radius-pill, 999px); overflow: hidden;
      }
      .boost-pill, .boost-act {
        font: inherit; cursor: pointer; background: transparent;
        color: var(--hpo-accent, #026aa8); border: none;
        padding: 0 var(--hpo-space-3, 12px);
      }
      .boost-pill + .boost-pill { border-left: 1px solid var(--hpo-accent, #026aa8); }
      .boost-pill.busy { background: var(--hpo-accent, #026aa8); color: var(--hpo-plot, #ffffff); }
      .boost-pill[disabled], .boost-act[disabled] { cursor: default; opacity: 0.6; }
      .boost-act {
        border: 1px solid var(--hpo-accent, #026aa8);
        border-radius: var(--hpo-radius-pill, 999px);
      }
      .boost-pill:focus-visible, .boost-act:focus-visible {
        outline: 2px solid var(--hpo-primary, #03a9f4); outline-offset: 2px;
      }
      .boost-left { font-variant-numeric: tabular-nums; }
      .boost-bar {
        flex: 1 1 6em; height: 6px; min-width: 4em;
        border-radius: var(--hpo-radius-pill, 999px);
        background: var(--hpo-ok-bg, #e8f1ed); overflow: hidden;
      }
      .boost-fill {
        display: block; height: 100%; background: var(--hpo-accent, #026aa8);
        transition: width 400ms linear;
      }
      @media (prefers-reduced-motion: reduce) {
        .boost-fill { transition: none; }
      }
      .boost-note, .boost-line { color: var(--hpo-ink-2, #727272); }
      .boost-line { flex: 1 1 100%; }
`, darkMode)}</style>`;
}

// ---- BoostStrip -----------------------------------------------------------
// The boost row under the tiles and on the dialog's plan page: pills that
// start a boost of that length, then a countdown with +1 h and Stop. Reads
// `host.plan` and `host.renderForced()`/`host.render()`; owns its pending taps,
// its refusal text and the countdown's interval, which `disconnect` clears.
class BoostStrip {
  constructor(host) {
    this.host = host;
    // channel -> { minutes, timer }: a tap waiting for its switch to read on.
    this.pending = {};
    // channel -> the refused call's text, until the next tap.
    this.errors = {};
    this._tick = null;
  }

  get plan() {
    return this.host.plan;
  }

  /** The rows this card's entry has: each with its switch and its block. */
  resolve() {
    const plan = this.plan;
    if (!this.host.config || this.host.config.show_boost === false) return [];
    const rows = [];
    // The twin id first, else the plan sensor's device (`deviceTwin`).
    const find = (suffix, key) => planTwin(plan, "switch", suffix) || deviceTwin(plan, "switch", key);
    for (const row of BOOST_ROWS) {
      const sw = find(row.suffix, row.key);
      if (!sw || sw.state === "unavailable") continue;
      rows.push({ row, sw, block: find(row.block, row.blockKey) });
    }
    // The block row: one panel over both block switches, drawn when the space
    // block switch exists. Its `sw` is the pair read as one window, the later end.
    const space = find("_block_space", "block_space");
    const dhw = find("_block_dhw", "block_dhw");
    if (space && space.state !== "unavailable") {
      const parts = [space, dhw].filter((x) => x && x.state === "on");
      const wins = parts.map((x) => ({ x, win: boostWindow(x) }));
      const last = wins.reduce((a, b) => (!a || (b.win && (!a.win || b.win.end > a.win.end)) ? b : a), null);
      const a = last ? last.x.attributes || {} : {};
      rows.push({ row: BLOCK_ROW, block: dhw, space, dhw, sw: {
        state: parts.length ? "on" : "off",
        attributes: { started_at: a.started_at, finishes_at: a.finishes_at,
          parts: [space, dhw].map((x) => (x ? [x.state, x.attributes || {}] : null)) } } });
    }
    return rows;
  }

  /** The render signature's share: the switches' states and attributes and
   * this strip's own pending taps and refusals, never the clock. */
  signature() {
    const parts = this.resolve().map(({ row, sw, block }) =>
      [row.channel, stateSignature(sw), JSON.stringify(sw.attributes || {}), stateSignature(block)].join(":"));
    const mode = planTwin(this.plan, "switch", "_optimizer_active");
    parts.push(mode && mode.attributes ? String(mode.attributes.mode) : "-");
    parts.push(JSON.stringify(Object.keys(this.pending)), JSON.stringify(this.errors));
    return parts.join(",");
  }

  _state(channel, sw, now) {
    const on = sw.state === "on";
    const pending = this.pending[channel];
    if (on && pending) this._settle(channel);
    if (!on && pending) return "starting";
    if (!on) return "off";
    const win = boostWindow(sw);
    return win && now >= win.end ? "expiring" : "running";
  }

  _settle(channel) {
    const p = this.pending[channel];
    if (p && p.timer) clearTimeout(p.timer);
    delete this.pending[channel];
  }

  /** The strip, or "" with no boost switch. */
  html(now, prefix = "") {
    const rows = this.resolve();
    if (!rows.length) {
      this._stopTick();
      return "";
    }
    const mode = planTwin(this.plan, "switch", "_optimizer_active");
    const modeBoost = !!(mode && mode.attributes && mode.attributes.mode === "boost");
    let running = false;
    const out = rows.map((r) => {
      const { row, sw, block } = r;
      const state = this._state(row.channel, sw, now);
      running = running || state === "running";
      return this._rowHtml(row, sw, block, state, now, modeBoost, prefix, r);
    });
    if (running) this._startTick();
    else this._stopTick();
    const hass = this.host.hass;
    const dark = !!(hass && hass.themes && hass.themes.darkMode);
    return `${boostStyleBlock(dark)}<div class="boost-strip">${out.join("")}</div>`;
  }

  _rowHtml(row, sw, block, state, now, modeBoost, prefix, r = {}) {
    const label = L(`boost.${row.channel}`);
    const id = `${prefix}hpo-boost-${row.channel}`;
    let body;
    if (state === "off" || state === "starting") {
      const busy = state === "starting" ? this.pending[row.channel].minutes : null;
      body = `<div class="boost-pills" role="group" aria-labelledby="${id}">${BOOST_PILL_HOURS.map((h) => {
        const pressed = busy === h * 60;
        return `<button type="button" class="boost-pill${pressed ? " busy" : ""}" data-boost-start="${row.channel}" data-boost-minutes="${h * 60}"${
          busy !== null ? " disabled" : ""}${pressed ? ' aria-busy="true"' : ""} aria-label="${esc(
          L(`boost.start_${row.channel}`, { hours: h }))}">${esc(L("boost.pill", { hours: h }))}</button>`;
      }).join("")}</div>${state === "starting" ? `<span class="boost-note">${esc(L("boost.starting"))}</span>` : ""}`;
    } else {
      const win = boostWindow(sw);
      const left = state === "expiring" ? L("boost.ending") : this._leftText(win, now);
      const frac = state === "expiring" || !win ? 0 : Math.max(0, Math.min(1, (win.end - now) / (win.end - win.start)));
      const capped = !!win && (win.end - win.start) / 60000 > BOOST_MAX_MIN - BOOST_EXTEND_MIN;
      body = `<span class="boost-left" role="timer" data-boost-left="${row.channel}">${esc(left)}</span>`
        + `<span class="boost-bar" aria-hidden="true"><span class="boost-fill" data-boost-bar="${row.channel}" style="width:${(frac * 100).toFixed(1)}%"></span></span>`
        + (state === "running" ? `<button type="button" class="boost-act" data-boost-extend="${row.channel}"${capped ? " disabled" : ""}>${esc(L("boost.extend"))}</button>` : "")
        + `<button type="button" class="boost-act" data-boost-stop="${row.channel}">${esc(L("boost.stop"))}</button>`;
    }
    const lines = [];
    if (row === BLOCK_ROW) {
      lines.push(L(r.dhw ? "boost.block_sub" : "boost.block_sub_nodhw"));
      if (state === "running" || state === "expiring") {
        const on = (x) => !!x && x.state === "on";
        if (r.dhw && on(r.space) !== on(r.dhw)) lines.push(L(on(r.space) ? "boost.free_dhw" : "boost.free_space"));
        for (const x of [r.space, r.dhw]) {
          if (on(x) && x.attributes && x.attributes.block_release) lines.push(L("boost.held", { reason: x.attributes.block_release }));
        }
        if (on(r.space) && r.space.attributes && r.space.attributes.cooling_not_blocked) lines.push(L("boost.cooling_continues"));
      }
    } else if (block && block.state === "on") lines.push(L(`boost.blocked_${row.channel}`));
    if (modeBoost && row.channel === "space") lines.push(L("boost.mode_on"));
    if (this.errors[row.channel]) lines.push(this.errors[row.channel]);
    return `<div class="boost-row" data-boost-row="${row.channel}" data-boost-state="${state}">`
      + `<span class="boost-label" id="${id}">${esc(label)}</span>${body}`
      + lines.map((t) => `<div class="boost-line">${esc(t)}</div>`).join("")
      + "</div>";
  }

  _leftText(win, now) {
    if (!win) return L("boost.running");
    return L("boost.left", {
      left: fmtMinutes(Math.ceil((win.end - now) / 60000)),
      time: fmtExpiry(new Date(win.end)),
    });
  }

  /** Wire the strip's buttons inside `root`. A tap never opens the dialog. */
  bind(root) {
    for (const strip of root.querySelectorAll(".boost-strip")) {
      strip.addEventListener("click", (ev) => ev.stopPropagation());
    }
    for (const btn of [...root.querySelectorAll(".boost-pill"), ...root.querySelectorAll(".boost-act")]) {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const start = btn.getAttribute("data-boost-start");
        if (start) {
          this.press(start, { duration: Number(btn.getAttribute("data-boost-minutes")) });
        } else if (btn.getAttribute("data-boost-extend")) {
          this.press(btn.getAttribute("data-boost-extend"), { extend: BOOST_EXTEND_MIN });
        } else {
          this.press(btn.getAttribute("data-boost-stop"), { active: false });
        }
      });
    }
  }

  /** One `set_boost` call for `channel`, scoped to this card's entry. A
   * start shows "starting" until the switch reads on, the call is refused
   * (its text shown at once), or BOOST_START_TIMEOUT_MS passes. */
  async press(channel, fields) {
    const hass = this.plan.hass;
    if (!hass || typeof hass.callService !== "function") return;
    delete this.errors[channel];
    if (fields.duration !== undefined) this._wait(channel, fields.duration);
    this.host.renderForced();
    // `set_boost` with no `entry_id` acts on every loaded entry, so a
    // registry that does not name this card's entry refuses the tap here.
    const entryId = await configEntryId(this.host);
    if (!entryId) return this._refused(channel, L("boost.no_entry"));
    const data = { ...(channel === "block" ? { channel: "all", block: true } : { channel }), ...fields, entry_id: entryId };
    return Promise.resolve(hass.callService("heatpump_optimizer", "set_boost", data))
      .catch((err) => this._refused(channel, serviceFailureText(hass, err)));
  }

  /** A start tapped on `channel`: "starting" until its switch reads on or
   * BOOST_START_TIMEOUT_MS passes. */
  _wait(channel, minutes) {
    this._settle(channel);
    const timer = setTimeout(() => {
      delete this.pending[channel];
      this.host.renderForced();
    }, BOOST_START_TIMEOUT_MS);
    this.pending[channel] = { minutes, timer };
  }

  /** A refused call: "starting" dropped at once, the reason shown. */
  _refused(channel, text) {
    this._settle(channel);
    this.errors[channel] = text;
    this.host.renderForced();
  }

  /** Patch each running row's remaining time and bar, without a render; a
   * row whose end has passed re-renders into "Ending...". */
  tick(root, now) {
    let crossed = false;
    for (const { row, sw } of this.resolve()) {
      const win = boostWindow(sw);
      if (sw.state !== "on" || !win) continue;
      if (now >= win.end) {
        crossed = true;
        continue;
      }
      for (const el of root.querySelectorAll(`[data-boost-left="${row.channel}"]`)) {
        el.textContent = this._leftText(win, now);
      }
      for (const el of root.querySelectorAll(`[data-boost-bar="${row.channel}"]`)) {
        el.setAttribute("style", `width:${(Math.max(0, Math.min(1, (win.end - now) / (win.end - win.start))) * 100).toFixed(1)}%`);
      }
    }
    if (crossed) this.host.render();
  }

  _startTick() {
    if (this._tick) return;
    this._tick = setInterval(() => {
      const root = this.host.shadowRoot;
      if (root) this.tick(root, Date.now());
    }, BOOST_TICK_MS);
  }

  _stopTick() {
    if (this._tick) clearInterval(this._tick);
    this._tick = null;
  }

  /** Nothing of the strip outlives the card: the tick and every pending timer. */
  disconnect() {
    this._stopTick();
    for (const channel of Object.keys(this.pending)) this._settle(channel);
  }
}

/** The header's status pill: `{ key, tone, text, title }`, or null.
 *
 * Precedence is the order an owner asks in: a plan they pinned by hand, no
 * plan at all (the integration then actuates nothing and the pump runs on its
 * own curve), a plan that has stopped being renewed, external heat holding
 * planned heating back, and only then which plan, if any, is heating right
 * now. External heat with its block ignored by the owner's switch
 * (`block_ignored`) holds nothing back, so the pill shows what the plan
 * earns. No plan sensor at all is no pill: nothing is known, and the card's
 * diagnostics already say why. */
function statusPill(plan, now) {
  const manual = plan.manualOverride();
  if (manual) {
    const until = manual.expires_at ? new Date(manual.expires_at) : null;
    const known = !!until && !Number.isNaN(until.getTime());
    return { key: "manual", tone: "accent", title: "",
      text: known ? L("status.manual", { time: fmtExpiry(until) }) : L("status.manual_open") };
  }
  const usable = (st) => st && st.state !== "unavailable" && st.state !== "unknown" ? st : null;
  const space = usable(plan.stateOf(plan.resolveEntity("space")));
  const dhw = usable(plan.stateOf(plan.resolveEntity("dhw")));
  const plans = [space, dhw].filter(Boolean);
  if (!plans.length) return null;
  if (plans.every((st) => st.state === "no plan")) {
    return { key: "fallback", tone: "crit", text: L("status.fallback"),
      title: L("status.fallback_title") };
  }
  const age = planAge(plan, now);
  if (age && age.minutes > age.limit) {
    return { key: "stale", tone: "warn", text: L("status.stale"),
      title: L("status.stale_title", { minutes: Math.round(age.limit) }) };
  }
  const ext = planBinaryTwin(plan, EXTERNAL_HEAT_SUFFIX);
  if (ext && ext.state === "on" && !(ext.attributes && ext.attributes.block_ignored === true)) {
    return { key: "external_heat", tone: "accent", text: L("status.external_heat"),
      title: L("status.external_heat_title") };
  }
  const active = (st) => !!(st && st.attributes && st.attributes.active_now);
  const heatSpace = active(space);
  const heatDhw = active(dhw);
  if (!heatSpace && !heatDhw) return { key: "idle", tone: "idle", text: L("status.idle"), title: "" };
  const text = heatSpace && heatDhw ? L("status.heating_both")
    : heatSpace ? L("status.heating_space") : L("status.heating_dhw");
  return { key: "heating", tone: "ok", text, title: "" };
}

/** The pill's markup, or nothing. */
function statusPillHtml(pill) {
  if (!pill) return "";
  return `<span class="status-pill tone-${pill.tone}" data-status="${pill.key}"` +
    `${pill.title ? ` title="${esc(pill.title)}"` : ""}>${esc(pill.text)}</span>`;
}

/** The pill's contribution to the re-render signature: its key and its text,
 * so a plan crossing the staleness limit redraws with no sensor changing. */
function statusSignature(plan, now) {
  const pill = statusPill(plan, now);
  return pill ? `${pill.key}:${pill.text}` : "-";
}

/** A published value as a finite number, or null. `Number(null)` and
 * `Number("")` are 0, and 0 is finite -- without the first test a value the
 * backend published as None would read as a measured zero. */
function readNumber(raw) {
  if (raw === null || raw === undefined || raw === "") return null;
  const n = Number(raw);
  return Number.isFinite(n) ? n : null;
}

/** The score sensor's three sub-scores, in display order.
 *
 * Read from the same entity the headline number comes from, so the two
 * can never disagree. A null value is "no evidence yet", never zero --
 * a fresh install has no grades, not failing ones -- and carries the
 * coordinator's code for why (`reasons`), so the hover and the panel say
 * the same thing rather than printing 0/100 for something unmeasured.
 */
function scoreParts(plan) {
  const st = plan.statEntity("_plan_optimization_score");
  const attrs = (st && st.attributes) || {};
  const reasons = attrs.reasons || {};
  return ["envelope", "machine", "operation"].map((key) => {
    const value = readNumber(attrs[key]);
    return { key, label: L(`score.label_${key}`), value,
      reason: value === null ? scoreReasonText(reasons[key]) : null,
      drivers: value !== null ? scoreDrivers(key, attrs[`${key}_drivers`])
        : key === "machine" ? machineEvidence(attrs.machine_evidence) : "" };
  });
}

/** What moves a sub-score off its reference (#2816): each driver the
 * coordinator published (`<part>_drivers`) with its signed whole points, or
 * the part's "typical" line when none moves it a point -- so every shown
 * grade carries at least one reason. A part with no drivers published has
 * none to show; an unknown code is skipped rather than shown raw. */
function scoreDrivers(part, drivers) {
  if (part !== "envelope" && !Array.isArray(drivers)) return "";
  const shown = knownCodes(drivers, "score.driver_")
    .map((d) => ({ code: d.code, pts: Math.round(Number(d.points) || 0) }))
    .filter((d) => d.pts !== 0)
    .map((d) => `${L(`score.driver_${d.code}`)} ${d.pts > 0 ? "+" : "−"}${Math.abs(d.pts)}`);
  return shown.length ? shown.join("; ")
    : L(part === "envelope" ? "score.driver_typical" : `score.driver_typical_${part}`);
}

/** The entries of a published code list the card has words for under
 * `prefix`; an unknown code is skipped rather than shown raw. Shared by the
 * score's drivers and the why-now block. */
function knownCodes(list, prefix) {
  return (Array.isArray(list) ? list : []).filter((d) => STRINGS.en[`${prefix}${d.code}`] !== undefined);
}

/** What an ungraded heat pump waits on (`machine_evidence`): the four
 * fullest 3 °C outdoor bands' samples against the requirement, and the
 * intervals a learner freeze refused; nothing when none was published. */
function machineEvidence(ev) {
  const signed = (v) => String(Number(v)).replace("-", "−");
  if (!ev || !Array.isArray(ev.bands)) return "";
  const bands = ev.bands.slice(0, 4).map((b) => L(
    b.hot_water ? "score.evidence_band_dhw" : "score.evidence_band",
    { lo: signed(b.outdoor_c), hi: signed(Number(b.outdoor_c) + 3), n: b.samples }));
  const parts = [bands.length
    ? L("score.evidence_bands", { required: ev.required, bands: bands.join(", ") })
    : L("score.evidence_empty")];
  if (Number(ev.refused_frozen) > 0) parts.push(L("score.evidence_frozen", { n: ev.refused_frozen }));
  return parts.join("; ");
}

/** The words for a score's no-grade code; an unknown code is no evidence. */
function scoreReasonText(code) {
  const key = `score.reason_${code}`;
  return code && STRINGS.en[key] !== undefined ? L(key) : L("score.no_evidence");
}

/** The click-opened panel: each sub-score, its value, and what it means.
 *
 * Rendered under the stats row when the host's `_scoreOpen` is set; the
 * flag lives on the card instance, so it survives the shadow-root rebuild
 * that every plan refresh performs.
 */
function scoreBreakdownHtml(plan) {
  const rows = scoreParts(plan)
    .map((p) => breakdownRow({
      key: p.key,
      label: p.label,
      valueText: p.value === null ? `— ${p.reason}` : `${Math.round(p.value)}/100`,
      muted: p.value === null,
      barPct: p.value,
      sub: [["sb-text sb-drivers", p.drivers], ["sb-text", L(`score.part_${p.key}`)]],
      title: scoreRowTitle(p),
    }))
    .join("");
  return `<div class="score-breakdown">${rows}</div>`;
}

/** One breakdown row, shared by the score panel and the why-now block: a
 * name, an optional 0-100 bar, a value (muted when it is a reason rather
 * than a figure), each non-empty `[class, text]` sub-line, and a hover. */
function breakdownRow({ key, label, valueText, muted = false, barPct = null, sub = [], title }) {
  const bar = barPct === null ? "" : `<span class="sb-bar"><span class="sb-fill" style="width:${Math.max(0, Math.min(100, barPct))}%"></span></span>`;
  return (
    `<div class="sb-row" data-part="${key}" title="${esc(title)}">` +
    `<div class="sb-head"><span class="sb-name">${esc(label)}</span>` +
    `${bar}<span class="${muted ? "sb-na" : "sb-val"}">${esc(valueText)}</span></div>` +
    sub.filter(([, text]) => text).map(([cls, text]) => `<div class="${cls}">${esc(text)}</div>`).join("") +
    `</div>`
  );
}

/** The "Why now" block (R10-WHY-NOW-WIDGET): the current step's drivers as
 * the space-plan sensor publishes them in `why_now`, one row each with its
 * direction mark and signed share of the push; one line when every driver
 * is neutral, the no-data line when the attribute is absent. Derives
 * nothing: the weights and directions are the solver's. */
function whyNowParts(plan) {
  const why = plan.attrRaw("why_now", null);
  const drivers = knownCodes(why && why.drivers, "whynow.driver_");
  const mark = { run: "↑", idle: "↓" };
  const weightOf = (d) => Math.round(Number(d.weight) || 0);
  const valueOf = (d) => `${mark[d.direction] || "·"} ${L("whynow.weight", {
    sign: weightOf(d) > 0 ? "+" : weightOf(d) < 0 ? "−" : "", w: Math.abs(weightOf(d)) })}`;
  // The folded line: the driver pushing hardest, else what the rows would say.
  const lead = drivers.filter((d) => mark[d.direction])
    .reduce((a, d) => (!a || Math.abs(weightOf(d)) > Math.abs(weightOf(a)) ? d : a), null);
  const summary = !drivers.length ? L("whynow.no_data")
    : lead ? `${L(`whynow.driver_${lead.code}`)} ${valueOf(lead)}` : L("whynow.all_neutral");
  const rows = !drivers.length
    ? `<div class="sb-text">${esc(L("whynow.no_data"))}</div>`
    : drivers.every((d) => d.direction === "neutral")
      ? `<div class="sb-text">${esc(L("whynow.all_neutral"))}</div>`
      : drivers.map((d) => {
        const label = L(`whynow.driver_${d.code}`);
        const valueText = valueOf(d);
        const dir = L(`whynow.dir_${mark[d.direction] ? d.direction : "neutral"}`);
        return breakdownRow({
          key: d.code, label, valueText, muted: d.direction === "neutral",
          barPct: Math.abs(weightOf(d)), sub: [["sb-text", dir]],
          title: `${label}: ${dir}, ${valueText}\n${L(`whynow.explain_${d.code}`)}\n${L("whynow.metric")}`,
        });
      }).join("");
  return {
    summary,
    body: `<div class="score-breakdown why-now" data-block="why-now" title="${esc(L("whynow.metric"))}">${rows}</div>`,
  };
}

/** One headline fold (R10-CARD-COLLAPSE): a header button that names the
* section and carries its one-line summary whether unfolded or not, and the
 * body only while unfolded -- genuinely unrendered when folded, as the dialog's hidden
 * pages are. No id/aria-controls: the headline renders twice in one shadow
 * root (card and Plan page), and the body follows its button directly. */
function foldHtml(key, title, summary, unfolded, body, hover) {
  return `<div class="hl-fold${unfolded ? " unfolded" : ""}" data-fold-block="${key}">` +
    `<button type="button" class="hl-fold-head" data-fold="${key}" aria-expanded="${unfolded ? "true" : "false"}" ` +
    `title="${esc(hover ? `${hover}\n${L("fold.hint")}` : L("fold.hint"))}">` +
    `<span class="hl-fold-chev" aria-hidden="true"></span>` +
    `<span class="hl-fold-title">${esc(title)}</span>` +
    `<span class="hl-fold-sum">${esc(summary)}</span></button>` +
    (unfolded ? body : "") + `</div>`;
}


/** One sub-score's hover: its grade or reason, its drivers or what it
 * waits on, and its metric in plain words -- the headline's line for it. */
function scoreRowTitle(p) {
  return `${scoreLine(p)}\n${L(`score.part_${p.key}`)}`;
}

/** A sub-score in one line: its name, grade or reason, and its drivers. */
function scoreLine(p) {
  const value = p.value === null ? `— ${p.reason}` : `${Math.round(p.value)}/100`;
  return `${p.label}: ${value}${p.drivers ? ` (${p.drivers})` : ""}`;
}

/** The currency a savings figure is denominated in: the sensor's own
 * declared unit through `currency()` (R7-D4-03, #1456), so both savings
 * surfaces and the price axis resolve in one chain.
 */
function savingsUnit(plan, statKey) {
  const st = plan.statEntity(statKey);
  return plan.currency(st && st.attributes && st.attributes.unit_of_measurement);
}

/** The narrative's rows (R9-UX-8): label left, kWh over cost right.
 *
 * Built from the sensor's structured `items`, with the label from the card's
 * own `reasons.*` strings. The published `lines` remain the source for any
 * row the card cannot label (a reason a newer integration added) and for the
 * whole list when `items` is absent or does not pair one to one with
 * `lines` (the integration skips an item it has no sentence for, so a length
 * mismatch means the pairing is unknown) -- every line still shows (R9-UX-1).
 *
 * The summary is the folded section's one line (R10-CARD-COLLAPSE): the
 * rows' kWh and cost total when every line pairs with a numeric item, else
 * the first published line.
 */
function narrativeParts(plan, narrative, lines) {
  const items = narrative && narrative.attributes && narrative.attributes.items;
  const paired = Array.isArray(items) && items.length === lines.length;
  const unit = savingsUnit(plan, "_plan_predicted_savings");
  const num = (v, d) => (Number.isFinite(Number(v)) ? Number(v).toFixed(d) : null);
  const totals = paired && items.every((it) => it && num(it.kwh, 1) !== null && num(it.sek, 2) !== null)
    ? items.reduce((t, it) => ({ kwh: t.kwh + Number(it.kwh), sek: t.sek + Number(it.sek) }), { kwh: 0, sek: 0 })
    : null;
  const summary = totals
    ? L("fold.narrative_total", { kwh: totals.kwh.toFixed(1), cost: `${totals.sek.toFixed(2)} ${unit}` })
    : lines[0] || "";
  const rows = lines
    .map((line, i) => {
      const it = paired && items[i] ? items[i] : {};
      const key = REASON_LABELS[it.reason];
      const kwh = num(it.kwh, 1), sek = num(it.sek, 2), h = num(it.hours, 1);
      const zero = it.reason === "idle" || it.reason === "pump_mode";
      if (!key || (zero ? h === null : kwh === null || sek === null)) {
        return `<li class="nl"><span class="nl-text">${esc(line)}</span></li>`;
      }
      const num2 = zero
        ? `<span class="nl-kwh">${esc(h)} h</span>`
        : `<span class="nl-kwh">${esc(kwh)} kWh</span> ` +
          `<span class="nl-cost">${esc(sek)} ${esc(unit)}</span>`;
      return `<li class="nl${zero ? " nl-status" : ""}">` +
        `<span class="nl-text">${esc(L(key))}</span>` +
        `<span class="nl-num">${num2}</span></li>`;
    })
    .join("");
  return { rows, summary };
}

/** The compact stats row under the header, or nothing at all.
 *
 * Every part is optional because every source sensor is: the score sensor
 * is unavailable until enough history exists, the savings sensors null out
 * between optimizer runs, and old integrations publish none of them. A row
 * with nothing to say renders no chrome rather than an empty strip.
 */
function headlineHtml(plan, cfg, shown = {}) {
  if (!cfg.show_stats) return "";
  const items = [];

  const savings = plan.statNumber("_plan_predicted_savings");
  if (savings !== null) {
    const pct = plan.statNumber("_plan_savings_percentage");
    // The savings sensor declares the unit its value is denominated in;
    // nothing here converts, so a card-config `currency:` must not relabel
    // it. `savingsUnit` only fills in when the sensor declares no unit.
    const unit = savingsUnit(plan, "_plan_predicted_savings");
    const value =
      `${savings.toFixed(2)} ${unit}` +
      (pct !== null
        ? ` ${L("headline.savings_pct", { pct: pct.toFixed(0) })}`
        : "");
    items.push({
      cls: "savings",
      title: L("headline.savings_title"),
      label: L("headline.savings"),
      value,
      // D4-06: the baseline qualifier used to live only in the `title`
      // attribute above -- a hover tooltip, unreachable on touch, which is
      // most Home Assistant dashboards. A short visible caveat carries the
      // same claim as plain text; the tooltip stays for the fuller wording.
      caveat: L("headline.savings_caveat"),
    });
  }

  const score = plan.statNumber("_plan_optimization_score");
  if (score !== null) {
    // The hover says what the score is; the sub-scores ride the same
    // sensor's attributes, so the hover can also say what it is MADE OF
    // -- an owner staring at 5/100 wants to know where the 95 went
    // before deciding anything.
    const parts = scoreParts(plan);
    const breakdown = parts.map(scoreLine).join(" · ");
    items.push({
      cls: "score",
      title:
        L("headline.score_title") +
        (breakdown ? `\n${breakdown}` : "") +
        // Every part's metric in plain words, beside its grade and reason or
        // drivers above (the owner's hover spec).
        parts.map((p) => `\n${L(`score.part_${p.key}`)}`).join("") +
        `\n${L("headline.score_click_hint")}`,
      label: L("headline.score"),
      value: `${Math.round(score)}/100`,
    });
  }

  // The narrative arrives already rendered in Home Assistant's language
  // (the coordinator owns those templates), so its lines are shown verbatim
  // rather than re-keyed here: every line, in the order the sensor
  // publishes them (by spend, then the idle hours), not only the first
  // (R9-UX-1).
  const narrative = plan.statEntity("_plan_narrative");
  const published =
    narrative && narrative.attributes && narrative.attributes.lines;
  const lines = Array.isArray(published)
    ? published.filter((l) => typeof l === "string" && l)
    : [];
  const { rows, summary } = narrativeParts(plan, narrative, lines);
  const why = whyNowParts(plan);

  if (!items.length && !lines.length) return "";
  const stats = items
    .map(
      (it) =>
        // data-stat gives the DOM stub's selector a single-attribute
        // handle (its matches() knows tag[attr=value], not multi-class)
        // and costs the real DOM nothing.
        `<span class="hl-stat hl-${it.cls}" data-stat="${it.cls}" ` +
        `title="${esc(it.title)}">` +
        `<span class="hl-label">${esc(it.label)}</span> ` +
        `<span class="hl-value">${esc(it.value)}</span>` +
        (it.caveat
          ? `<span class="hl-caveat">${esc(it.caveat)}</span>`
          : "") +
        `</span>`
    )
    .join("");
  return `<div class="headline">
      ${stats ? `<div class="hl-stats">${stats}</div>` : ""}
      ${shown.score && score !== null ? scoreBreakdownHtml(plan) : ""}
      ${rows ? foldHtml("narrative", L("fold.narrative_title"), summary,
        !!shown.narrative, `<ul class="hl-narrative">${rows}</ul>`) : ""}
      ${foldHtml("whynow", L("whynow.title"), why.summary, !!shown.whynow, why.body, L("whynow.metric"))}
    </div>`;
}

// ---- The advisor inbox (R9-UX-2, #1795) ------------------------------------
//
// The Advisor tab leads with an inbox ranked by monthly value. It reads only
// the advisor sensors that are on by default; an advisor that is off by
// default (wood-stove timing, fuse size, compressor frequency) is offered as
// an "enable to see" row and never read -- tests/entities.py refuses a card
// read of a disabled-by-default sensor. The advisor sensors join the render
// signature through this list, not through HEADLINE_SUFFIXES.
const ADVISOR_SUFFIXES = {
  gap: "_sensor_gap_advisor",
  dhw: "_dhw_setpoint_advisor",
  valve: "_valve_target_recommendation",
  restart: "_model_restart_advisor",
};
const ADVISOR_OPT_IN = ["wood", "fuse", "frequency"];
// The options-flow step each opt-in needs: it turns "degree" on (shown only
// while the score sensor publishes no price_tiles: their switch is off), and
// is the settings page of the three ADVISOR_OPT_IN advisors, whose sensors
// no step turns on: they stay disabled until the user enables them, and the
// row says so (`advisor.optin_sensor_off`). Home
// Assistant has no URL into a step, so the button opens the entry, whose
// Configure starts the flow, and the row names the step (R10-DEEPLINK).
const ADVISOR_OPT_IN_STEP = { degree: "tuning", wood: "building", fuse: "grid", frequency: "metering" };
const SETTINGS_PATH = "/config/integrations/integration/heatpump_optimizer";
const DAYS_PER_MONTH = 30;

function advisorSignature(plan) {
  return Object.values(ADVISOR_SUFFIXES).map((sfx) => stateSignature(plan.statEntity(sfx))).join("|");
}

/** One advisor sensor as an inbox row, or null when it has nothing to say
 * (not installed, or already at its recommendation). `ready` rows carry the
 * monthly value (null when the advisor publishes no money) and one action. */
function advisorRow(plan, kind, build) {
  const st = plan.statEntity(ADVISOR_SUFFIXES[kind]);
  if (!st) return null;
  // Home Assistant drops extra attributes while an entity is unavailable, so
  // nothing but the state is trusted there; "unknown" keeps its attributes,
  // which is where a sensor says what it is still waiting for.
  if (st.state === "unavailable") return { kind, status: "error" };
  const attrs = st.attributes || {};
  if (st.state === "unknown") {
    return attrs.waiting_for
      ? { kind, status: "waiting", reason: String(attrs.waiting_for) }
      : { kind, status: "error" };
  }
  const row = build(Number(st.state), attrs);
  return row ? { kind, status: "ready", ...row } : null;
}

/** Price of a degree: the score sensor's `price_tiles` (target -1 / +1 degC),
 * present only while the backend computes them. Null when it does not. */
function priceTiles(plan) {
  const st = plan.statEntity("_plan_optimization_score");
  const tiles = st && st.attributes && st.attributes.price_tiles;
  const down = tiles && tiles.target_minus_1;
  const up = tiles && tiles.target_plus_1;
  return down && up && Number.isFinite(Number(down.monthly_cost_delta)) ? { down, up } : null;
}

/** The price of a degree as an inbox row, checked before it is rendered
 * (#2257): a degree cooler must save and a degree warmer must cost, in the
 * whole units the row renders. That order is what the held figure keeps at
 * every start, so any mean of its samples keeps it too. How far apart the two
 * are is not checked: the thermostat's cost is linear in its target up to its
 * own discretisation, and the tiles are sampled at different solves
 * (price_tiles.py), so their gap is a few units either way and a convexity
 * check hid true pairs. A pair out of order is shown without money; a degree
 * cooler that saves nothing (no heating) is no row. */
function degreeRow(tiles, currency) {
  const save = -Math.round(Number(tiles.down.monthly_cost_delta));
  const cost = Math.round(Number(tiles.up.monthly_cost_delta));
  const days = Math.min(Number(tiles.down.horizon_days) || 1, Number(tiles.up.horizon_days) || 1);
  const row = { kind: "degree", status: "ready", act: "try_degree",
    target: Number(tiles.down.overrides && tiles.down.overrides.target_temp) };
  if (!(save >= 0 && cost >= 0)) {
    return { ...row, value: null, title: L("advisor.optin_degree"),
      detail: L("advisor.degree_unsettled", { days }) };
  }
  if (save === 0) return null;
  return { ...row, value: save, title: L("advisor.degree_title"),
    detail: L("advisor.degree_detail", { up: cost, currency, days }) };
}

/** Linear cost per day at an off-grid setpoint, clamped to the swept range. */
function dhwCostPerDay(candidates, setpoint) {
  const pts = (candidates || [])
    .map((c) => [Number(c.setpoint), Number(c.cost_per_day)])
    .filter(([x, y]) => Number.isFinite(x) && Number.isFinite(y))
    .sort((p, q) => p[0] - q[0]);
  if (!pts.length) return NaN;
  if (setpoint <= pts[0][0]) return pts[0][1];
  const last = pts[pts.length - 1];
  if (setpoint >= last[0]) return last[1];
  const i = pts.findIndex((p) => p[0] >= setpoint);
  const [x0, y0] = pts[i - 1];
  const [x1, y1] = pts[i];
  return y0 + ((y1 - y0) * (setpoint - x0)) / (x1 - x0);
}

/** The drift alarm's restart points (R9-DIAG-2S, #1936): nothing until the
 * alarm is raised, then a refit row (or its progress) and a restore row, each
 * one action through `restore_learned_snapshot`. Recommend-only: a row is
 * advice until its button is pressed. */
function restartRows(plan) {
  const head = advisorRow(plan, "restart", () => ({}));
  if (!head || head.status !== "ready") return head ? [head] : [];
  const attrs = plan.statEntity(ADVISOR_SUFFIXES.restart).attributes || {};
  if (!attrs.drift_alarm) return [];
  const row = (act, title, detail) => ({ kind: "restart", status: "ready", value: null, act, title, detail });
  const refit = attrs.refit;
  const rows = [];
  if (refit && finiteNum(refit.scale)) {
    rows.push(row("adopt_refit",
      L("advisor.refit_title", { to: Number(refit.scale).toFixed(2),
        from: readNumber(attrs.current_scale) === null ? "—" : readNumber(attrs.current_scale).toFixed(2) }),
      L("advisor.refit_detail", { days: Number(refit.settled_days).toFixed(1), pairs: refit.pairs,
        band: finiteNum(refit.band_percent) ? String(Number(refit.band_percent)) : "—" })));
  } else if (refit) {
    rows.push(row("", L("advisor.refit_wait_title"),
      L("advisor.refit_wait_detail", { need: refit.required_days, days: Number(refit.settled_days).toFixed(1) })));
  }
  if (attrs.restore) {
    rows.push(row("restore_snapshot",
      L("advisor.restore_title", { when: String(attrs.restore.taken_at || "").slice(0, 10) }),
      L("advisor.restore_detail")));
  }
  return rows;
}

function advisorRows(host) {
  const plan = host.plan;
  const tiles = priceTiles(plan);
  const rows = [
    ...restartRows(plan),
    advisorRow(plan, "gap", (value, attrs) => {
      if (!(value > 0) || !attrs.top_slot) return null;
      const gap = (attrs.gaps || []).find((g) => g.key === attrs.top_slot) || {};
      return {
        value, act: "assign", key: attrs.top_slot,
        title: L("advisor.gap_title", { label: String(gap.label || attrs.top_slot) }),
        detail: L("advisor.gap_detail"),
      };
    }),
    advisorRow(plan, "dhw", (to, attrs) => {
      const from = readNumber(attrs.current_setpoint);
      if (!Number.isFinite(to) || from === null || to === from) return null;
      const perDay = dhwCostPerDay(attrs.candidates, from) - dhwCostPerDay(attrs.candidates, to);
      // The money is interpolated off the sweep. The write is the recommended
      // setpoint the sensor publishes, never that interpolation.
      const recommended = readNumber(attrs.recommended_setpoint);
      const write = recommended !== null ? recommended : to;
      return {
        value: perDay > 0 ? perDay * DAYS_PER_MONTH : null,
        act: "apply_dhw", target: write,
        title: L("advisor.dhw_title", { from, to: write }), detail: L("advisor.dhw_detail"),
      };
    }),
    advisorRow(plan, "valve", (to, attrs) => {
      const from = readNumber(attrs.configured_target);
      if (!Number.isFinite(to) || from === null || Math.abs(to - from) < 0.5) return null;
      const target = Math.min(30, Math.max(0, Math.round(to * 2) / 2));
      return {
        value: null, target,
        // Apply writes a manual setpoint, which only a valve with no target
        // entity assigned holds: any other mode is advice without a button.
        act: attrs.mixing_valve_mode === "manual" ? "apply_valve" : "",
        title: L("advisor.valve_title", { to: target }),
        detail: L("advisor.valve_detail", { from, reason: attrs.reason || "" }),
      };
    }),
    tiles && degreeRow(tiles, plan.currency()),
  ].filter(Boolean);
  // Ranked by monthly value; a row with no money in it follows every priced one.
  return rows.sort((a, b) => (b.value ?? -1) - (a.value ?? -1));
}

function advisorRowHtml(host, row) {
  const act = {
    assign: "advisor.act_assign", apply_dhw: "advisor.act_apply",
    apply_valve: "advisor.act_apply", try_degree: "advisor.act_degree",
    adopt_refit: "advisor.act_adopt", restore_snapshot: "advisor.act_restore",
  };
  if (row.status !== "ready") {
    const text = row.status === "waiting"
      ? L("advisor.waiting", { reason: row.reason })
      : L("advisor.unavailable");
    return `<div class="fact-inbox-row fact-${row.status}"><span class="fact-text">${esc(text)}</span></div>`;
  }
  const value = row.value === null ? L("advisor.no_value")
    : L("advisor.value_month", {
      value: Math.round(row.value), currency: host.plan.currency() });
  return `<div class="fact-inbox-row">
      <span class="fact-text">${esc(row.title)}<span class="fact-sub">${esc(row.detail)}</span></span>
      <span class="fact-value">${esc(value)}</span>
      ${row.act && (isAdmin(host.hass) || !ADMIN_ACTS.has(row.act)) ? `<button type="button" class="fact-act" data-act="${row.act}"
        data-key="${esc(row.key || "")}" data-target="${row.target ?? ""}">${esc(L(act[row.act]))}</button>` : ""}
    </div>`;
}

// The feedback recommendation (R9-UX-9, #1956): the backend lists the sensor
// classes an install with no power, energy or frequency signal could add, on
// the gap advisor it already publishes. Dismissal is a per-browser
// convenience, so it lives in localStorage and never in the plan.
const FEEDBACK_DISMISS_KEY = `${CARD_TAG}:advice-dismissed:feedback`;

function feedbackDismissed() {
  try {
    return typeof localStorage !== "undefined"
      && localStorage.getItem(FEEDBACK_DISMISS_KEY) === "1";
  } catch (_err) { return false; }
}

function dismissFeedback() {
  try {
    if (typeof localStorage !== "undefined") localStorage.setItem(FEEDBACK_DISMISS_KEY, "1");
  } catch (_err) { /* storage off: the row returns on the next load */ }
}

/** The classes still worth adding, or none: an older backend publishes no
 * list, a metered install an empty one, and a dismissed row nothing. */
function feedbackGaps(plan) {
  const st = plan.statEntity(ADVISOR_SUFFIXES.gap);
  const gaps = st && st.state !== "unavailable" && st.attributes && st.attributes.feedback_gaps;
  return Array.isArray(gaps) && !feedbackDismissed()
    ? gaps.filter((g) => g && g.class && g.key) : [];
}

function feedbackRowHtml(gaps) {
  const list = gaps.map((g) => `${L(`advisor.feedback_${g.class}`)} (${g.key})`).join(", ");
  return `<div class="fact-inbox-row" data-advice="feedback">
      <span class="fact-text">${esc(L("advisor.feedback_title"))}<span class="fact-sub">${esc(L("advisor.feedback_detail", { list }))}</span><span class="fact-sub">${esc(L("advisor.step_metering"))}</span></span>
      <button type="button" class="fact-act" data-act="open_options">${esc(L("advisor.act_settings"))}</button>
      <button type="button" class="fact-act" data-act="dismiss_feedback">${esc(L("advisor.act_dismiss"))}</button>
    </div>`;
}

function advisorInboxHtml(host) {
  const rows = advisorRows(host);
  const feedback = feedbackGaps(host.plan);
  const optIn = (priceTiles(host.plan) ? ADVISOR_OPT_IN : ["degree", ...ADVISOR_OPT_IN]).map((id) => `<div class="fact-inbox-row">
      <span class="fact-text">${esc(L(`advisor.optin_${id}`))}<span class="fact-sub">${esc(L(`advisor.step_${ADVISOR_OPT_IN_STEP[id]}`))}${ADVISOR_OPT_IN.includes(id) ? esc(`; ${L("advisor.optin_sensor_off")}`) : ""}</span></span>
      <button type="button" class="fact-act" data-act="open_options">${esc(L("advisor.act_settings"))}</button>
    </div>`).join("");
  return `<div class="fact-head"><span class="fact-title">${esc(L("advisor.inbox_heading"))}</span></div>
    ${(rows.length ? rows.map((r) => advisorRowHtml(host, r)).join("")
      : feedback.length ? ""
        : `<div class="empty">${esc(L("advisor.inbox_empty"))}</div>`)
      + (feedback.length ? feedbackRowHtml(feedback) : "")}
    <div class="fact-head"><span class="fact-title">${esc(L("advisor.optin_heading"))}</span></div>
    ${optIn}`;
}

/** The card's one way out: open `path` through Home Assistant's own router,
 * or, given a file name, save `path` (an object URL) as that file. */
function navigateTo(path, download) {
  try {
    if (download) {
      const a = document.createElement("a");
      a.href = path;
      a.download = download;
      a.click();
      return;
    }
    globalThis.history.pushState(null, "", path);
    globalThis.dispatchEvent(new CustomEvent("location-changed"));
  } catch (_err) { /* no router: the row stays advice */ }
}

/** The one builder of a deep link into Home Assistant's own UI, for every
 * button that sends the user there (R10-DEEPLINK). Pure: a kind and ids in, a
 * path out, `null` for a kind it does not know or an entity link with no
 * entity. The routes are the ones Home Assistant's frontend reads
 * (home-assistant-frontend 20260826.7):
 *   "options"   the integration page with this entry highlighted and scrolled
 *               to (`#config_entry=`, ha-config-integration-page); its
 *               Configure button opens the options flow. The frontend has no
 *               route INTO an options-flow step -- the flow dialog opens only
 *               from that button -- so this is as deep as a link reaches.
 *   "entities"  the entity table filtered to this entry (`?config_entry=`,
 *               ha-config-entities). A URL filter clears the state filter,
 *               so disabled entities are listed too.
 *   "entity"    that table with one entity's settings dialog open over it
 *               (`more-info-entity-id`/`more-info-view`, home-assistant.ts),
 *               where a disabled entity is enabled.
 * With no entry id (the registry lookup failed) each falls back to the whole
 * integration (`?domain=`), never to a guessed entry. */
function haLink(kind, entryId, entityId) {
  const q = (k, v) => `${k}=${encodeURIComponent(v)}`;
  const table = `/config/entities?${entryId ? q("config_entry", entryId) : q("domain", "heatpump_optimizer")}`;
  if (kind === "options") return entryId ? `${SETTINGS_PATH}#${q("config_entry", entryId)}` : SETTINGS_PATH;
  if (kind === "entities") return table;
  if (kind === "entity" && entityId) {
    return `${table}&${q("more-info-entity-id", entityId)}&${q("more-info-view", "settings")}`;
  }
  return null;
}

/** Follow `haLink(kind, <this card's entry>, entityId)`. The entry id is not
 * in `hass` (`hass.entities` carries each entity's device, not its entry), so
 * it is asked of the entity registry for the card's own plan sensor; a failed
 * lookup leaves it null and `haLink` links the whole integration. */
async function openHaLink(host, kind, entityId) {
  const path = haLink(kind, await configEntryId(host), entityId);
  if (path) navigateTo(path);
}

/** This card's config entry id, asked of the entity registry for its own plan
 * sensor, or null when the registry does not answer. */
async function configEntryId(host) {
  try {
    const reg = await host.hass.callWS({ type: "config/entity_registry/get",
      entity_id: host.plan.resolveEntity("space") });
    return (reg && reg.config_entry_id) || null;
  } catch (_err) { return null; }
}

/** Save this entry's diagnostics through Home Assistant's authenticated
 * per-entry endpoint (the file its own menu downloads). A refused or failed
 * fetch, or no entry id, opens the entry's page, whose menu has the same. */
async function downloadDiagnostics(host) {
  const entryId = await configEntryId(host);
  let url = null;
  try {
    const res = entryId ? await host.hass.fetchWithAuth(`/api/diagnostics/config_entry/${encodeURIComponent(entryId)}`) : null;
    if (res && res.ok) url = URL.createObjectURL(await res.blob());
  } catch (_err) { url = null; }
  if (url) setTimeout(() => URL.revokeObjectURL(url), 60000);
  navigateTo(url || haLink("options", entryId), url ? `heatpump_optimizer-${entryId}.json` : undefined);
}

// ---- The Health page (R9-UX-3) ---------------------------------------------
//
// Reads the Input Problem binary sensor (the failing inputs and every input's
// age), the last/next optimization sensors, the status sensor's counts and
// solve time, and the sensors that wait for evidence. Three of those go
// unavailable while they wait, and Home Assistant hides an unavailable
// entity's attributes, so their reason is keyed by sensor; the score stays
// `unknown` with its attributes and says so in `waiting_for` (#2258), the
// rule `advisorRow` reads. Only sensors that are on by default are read.
// Not published, so not shown: which fallback the plan uses for a stale
// input, and how many insight sensors are off by default.
const HEALTH_WAITING = [
  ["savings", "_plan_monthly_savings"],
  ["cop", "_learning_observed_cop"],
  ["accuracy", "_prediction_accuracy"],
  ["score", "_plan_optimization_score"],
];
const HEALTH_STATUS_SUFFIX = "_optimization_status";
// The model status sensor (R9-UX-7): what the learners believe, as compact
// per-learner rows. On by default, and Diagnostic like the other learners.
const HEALTH_MODEL_SUFFIX = "_learning_model_status";

function healthSignature(plan, minute) {
  const sig = stateSignature;
  return [sig(planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX)), sig(plan.statEntity(HEALTH_STATUS_SUFFIX)),
    sig(plan.statEntity("_last_optimization")), sig(plan.statEntity("_next_optimization")),
    ...HEALTH_WAITING.map(([, sfx]) => sig(plan.statEntity(sfx))),
    sig(plan.statEntity(HEALTH_MODEL_SUFFIX)),
    minute ? Math.floor(minute / 60000) : 0].join("|");
}

/** "3 min", "2 h 10 min", "1 h". */
function fmtMinutes(m) {
  const t = Math.max(0, Math.round(m));
  const h = Math.floor(t / 60);
  return h ? (t % 60 ? `${h} h ${t % 60} min` : `${h} h`) : `${t} min`;
}

/** The header pill over every page of the dialog, or "" with no sensor. */
function healthPillHtml(plan) {
  const st = planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX);
  if (!st || st.state === "unavailable" || st.state === "unknown") return "";
  // Every problem kind counts (unavailable, out of range, stale, ...), one
  // per Health-page row, so the words name no single kind: "stale" here
  // contradicted a row whose own pill read "Unavailable"
  // (R10-HOTFIX-CARD-HEALTH-TEXT).
  const n = ((st.attributes || {}).problems || []).length;
  const text = n === 0 ? L("health.pill_ok")
    : L(n === 1 ? "health.pill_one" : "health.pill_other", { n });
  return `<span data-health-pill="${n ? "stale" : "fresh"}" class="status-pill tone-${n ? "warn" : "ok"}">${esc(text)}</span>`;
}

/** An input's role label, from the card's one table: `health.input_<key>`
 * exists for every entity field of the options flow, each equal to that
 * field's options-flow label less its "(optional)" marker (tests/card.mjs
 * holds the two equal). A key outside the table has no name here, so the
 * caller says "Input" and shows the entity id; never a name derived from the
 * key, which read as the user's own entity names beside it. */
function healthInputLabel(key, topo) {
  const k = HEALTH_INPUT_BY_ROLE[key] && HEALTH_INPUT_BY_ROLE[key](topo) || `health.input_${key}`;
  return STRINGS.en[k] !== undefined ? L(k) : null;
}

/** The inputs whose probe the setup description names by what it measures
 * on this install. The floor-loop return probe sits on the lower zone's
 * emitter loop, so the published lower answer (`zone_emitters`) names it, as
 * the setup diagram's slot does; with no answer it keeps the options flow's
 * own label, which names both loops. A buffer the model does not run as a
 * store is the system's water, as its box and slot are titled. */
const HEALTH_INPUT_BY_ROLE = {
  buffer_tank_temp_entity: (topo) => (topo && topo.buffer && topo.buffer.is_store === false
    ? "health.input_buffer_tank_temp_entity_system_water" : undefined),
  floor_return_temp_entity: (topo) => ({
    floor: "health.input_floor_return_temp_entity_floor",
    radiators: "health.input_floor_return_temp_entity_radiators",
  })[((topo && topo.zone_emitters) || {}).lower_zone],
};

/** Whether a setup slot has an entity: from the topology the card reads, or
 * from an input the Input Problem sensor ages. One predicate for the
 * checklist and the model block. */
function inputAssigned(plan, key) {
  const topo = plan.attrRaw("setup_topology", null);
  const ages = (planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX) || { attributes: {} }).attributes.input_ages_minutes || {};
  return !!((topo && topo.slots) || []).find((s) => s.key === key && s.entity) || key in ages;
}

function healthRow(attrs, title, detail, pill) {
  return `<div class="health-row"${attrs}><span class="fact-text">${esc(title)}` +
    `<span class="fact-sub">${esc(detail)}</span></span>${pill}</div>`;
}

function healthInputsHtml(plan) {
  const st = planBinaryTwin(plan, INPUT_PROBLEM_SUFFIX);
  if (!st || st.state === "unavailable" || st.state === "unknown") return "";
  const a = st.attributes || {};
  const problems = Array.isArray(a.problems) ? a.problems : [];
  const bad = new Set(problems.map((p) => p.input));
  const topo = plan.attrRaw("setup_topology", null);
  const entityOf = (key) => ((((topo && topo.slots) || []).find((s) => s.key === key)) || {}).entity || "";
  const pill = (tone, text) => `<span class="status-pill tone-${tone}">${esc(text)}</span>`;
  // A key the table does not name says "Input" and leads with its entity id.
  const row = (key, entityId, tone, parts, word) => {
    const label = healthInputLabel(key, topo);
    return healthRow(` data-health-input="${esc(key)}" data-tone="${tone}"`, label || L("health.input_other"),
      [label ? "" : entityId, ...parts].filter(Boolean).join(" · "), pill(tone, word));
  };
  const rows = problems.map((p) => {
    const word = p.problem === "stale" ? L("health.stale")
      : L(`health.p_${p.problem}`) === `health.p_${p.problem}` ? String(p.problem) : L(`health.p_${p.problem}`);
    const age = Number(p.age_minutes), limit = Number(p.max_age_minutes);
    return row(p.input, p.entity_id, "warn", [healthInputLabel(p.input, topo) ? p.entity_id : "",
      Number.isFinite(age) && p.age_minutes !== null ? L("health.ago", { age: fmtMinutes(age) }) : L("health.no_age"),
      Number.isFinite(limit) && p.max_age_minutes !== null ? L("health.limit", { limit: fmtMinutes(limit) }) : ""], word);
  });
  for (const [key, age] of Object.entries(a.input_ages_minutes || {})) {
    if (bad.has(key)) continue;
    rows.push(row(key, entityOf(key), "ok", [L("health.ago", { age: fmtMinutes(Number(age)) })], L("health.fresh")));
  }
  return rows.length ? `<h3 class="health-h">${esc(L("health.inputs"))}</h3><div class="health-inputs">${rows.join("")}</div>` : "";
}

function healthPlanHtml(plan) {
  const age = planAge(plan, Date.now());
  if (!age) return "";
  const next = plan.statEntity("_next_optimization");
  const due = next ? (Date.parse(next.state) - Date.now()) / 60000 : NaN;
  const steps = plan.forecast(plan.resolveEntity("space")) || plan.forecast(plan.resolveEntity("dhw"));
  const ms = Number(((plan.statEntity(HEALTH_STATUS_SUFFIX) || {}).attributes || {}).solve_time_ms);
  const parts = [
    Number.isFinite(due) ? (due > 0.5 ? L("health.next_solve", { age: fmtMinutes(due) }) : L("health.next_due")) : "",
    steps && steps.length ? L("health.steps", { n: steps.length }) : "",
    ms > 0 ? L("health.solve_time", { s: (ms / 1000).toFixed(1) }) : "",
  ].filter(Boolean).join(" · ");
  const stale = age.minutes > age.limit;
  return `<h3 class="health-h">${esc(L("health.plan"))}</h3><div class="health-plan">` +
    healthRow("", L("health.solved", { age: fmtMinutes(age.minutes) }), parts,
      `<span class="status-pill tone-${stale ? "warn" : "ok"}">${esc(L(stale ? "health.stale" : "health.fresh"))}</span>`) +
    `</div>`;
}

/** Whether a waiting sensor is still waiting: unavailable, or `unknown`
 * naming what it waits for. */
function healthWaiting(st) {
  if (!st) return false;
  return st.state === "unavailable" || (st.state === "unknown" && !!(st.attributes || {}).waiting_for);
}

/** The model status sensor's attributes, or null while it has none to trust. */
function healthModelAttrs(plan) {
  const st = plan.statEntity(HEALTH_MODEL_SUFFIX);
  return !st || st.state === "unavailable" || st.state === "unknown" ? null : st.attributes || {};
}

/** Why a waiting sensor waits, in words: the COP from the one COP reading
 * both rows share, the score from its own sensor's code. */
function healthWaitingWhy(plan, id) {
  if (id === "cop") {
    const cop = (healthModelAttrs(plan) || {}).cop;
    return cop ? copState(cop).reason : scoreReasonText("cop_watch_learning");
  }
  if (id === "score") {
    const st = plan.statEntity("_plan_optimization_score");
    return scoreReasonText((((st && st.attributes) || {}).reasons || {}).overall);
  }
  return L(`health.learn_${id}_why`);
}

function healthLearningHtml(plan) {
  const rows = HEALTH_WAITING.filter(([, sfx]) => healthWaiting(plan.statEntity(sfx)))
    .map(([id]) => healthRow("", L(`health.learn_${id}`), healthWaitingWhy(plan, id), ""));
  return rows.length ? `<div class="health-learning"><h3 class="health-h">${esc(L("health.learning"))}</h3>${rows.join("")}</div>` : "";
}

/** A model row's hover, by the owner's spec: what the figure is in plain
 * words (`health.metric_<id>`, which also says what no data means), then the
 * row's current reason -- its learner phase, its evidence or its COP reason. */
function healthModelTitle(id, reason) {
  return [L(`health.metric_${id}`), reason].filter(Boolean).join("\n");
}

/** One learner row: what it is, its evidence in words, its value and a bar. */
function healthModelRow(id, title, detail, value, share, tone) {
  const pct = Math.round(Math.max(0, Math.min(1, Number(share) || 0)) * 100);
  return `<div class="health-row model-row" data-model-row="${id}" data-tone="${tone || "ok"}" title="${esc(healthModelTitle(id, detail))}">` +
    `<span class="fact-text">${esc(title)}<span class="fact-sub">${esc(detail)}</span></span>` +
    `<span class="model-value">${esc(value)}</span>` +
    `<span class="model-bar" aria-hidden="true"><span style="width:${pct}%"></span></span></div>`;
}

/** "{what} loses heat 8 % faster than the settings estimated", from a learned factor. */
function healthVersusSettings(what, factor) {
  const f = Number(factor);
  if (!Number.isFinite(f)) return "";
  const pct = Math.round(Math.abs(f - 1) * 100);
  return pct < 2 ? L("health.model_as_set", { what })
    : L(f > 1 ? "health.model_faster" : "health.model_slower", { what, pct });
}

/** The 24 hourly internal-gains bars, in the accent colour, and the peak. */
function healthGainsRow(gains, learning) {
  const kw = gains.map((g) => Math.max(0, Number(g) || 0));
  const top = Math.max(...kw);
  const at = kw.indexOf(top);
  const bars = kw.map((g, h) => `<span class="gains-bar" title="${String(h).padStart(2, "0")}:00" ` +
    `style="height:${top > 0 ? Math.max(4, Math.round((g / top) * 100)) : 4}%"></span>`).join("");
  const peak = L("health.model_gains_peak", { kw: top.toFixed(1), hh: String(at).padStart(2, "0") });
  const detail = learning ? `${learning.text} ${peak}` : peak;
  return `<div class="health-row model-row" data-model-row="gains" data-tone="ok" title="${esc(healthModelTitle("gains", detail))}">` +
    `<span class="fact-text">${esc(L("health.model_gains"))}<span class="fact-sub">` +
    `${esc(detail)}</span></span>` +
    `<span class="gains-strip" aria-hidden="true">${bars}</span></div>`;
}

/** One learner's phase (`learner_progress`, R10-LEARNER-ETA) in words, or
 * null for "off". Only a counting learner has a day figure: a settling one
 * has passed its count and has none to give. `undefined` when the backend
 * published no phase, so the row keeps its sample count. */
function learnerPhase(p) {
  if (!p || typeof p !== "object") return undefined;
  const pct = readNumber(p.progress) === null ? null : Math.round(readNumber(p.progress) * 100);
  if (p.phase === "off") return null;
  if (p.phase === "frozen") {
    // Held by a boost, an open window or an unusable reading: only the boost has an end and a line of its own.
    const until = p.frozen_until ? new Date(p.frozen_until) : null;
    const boost = p.waiting_for === "boost_space";
    return { text: !boost ? L("health.learner_frozen_other")
      : until && !isNaN(until) ? L("health.learner_frozen", { time: fmtExpiry(until) }) : L("health.learner_frozen_any"),
      share: (pct || 0) / 100 };
  }
  if (p.phase === "waiting") {
    const why = `health.learner_wait_${p.waiting_for}`;
    return { text: STRINGS.en[why] !== undefined ? L("health.learner_waiting", { why: L(why) })
      : L("health.learner_waiting_any"), share: (pct || 0) / 100 };
  }
  if (p.phase === "counting") {
    const eta = readNumber(p.eta_days);
    return { text: [L("health.learner_counting", { pct: pct || 0 }),
      eta === null ? "" : L("health.learner_eta", { d: Math.max(1, Math.round(eta)) })].filter(Boolean).join(" "),
    share: (pct || 0) / 100 };
  }
  if (p.phase === "settling") {
    return { text: pct === null ? L("health.learner_settling_any") : L("health.learner_settling", { pct }),
      share: pct === null ? 1 : pct / 100 };
  }
  return undefined;
}

/** The heat pump's COP in one reading (`ModelStatusSensor`'s `cop`), for
 * both Health sites that show it -- the model row and the learning row --
 * so the two cannot disagree. In order: an alarm; an install the gate
 * rules cannot observe its COP (`cop_observability`, R10-COP-GATE), even
 * with buckets watched before that ruling; a watched COP; else a dash and
 * the first reason published: the learner's last refusal, the gate's wait
 * for draw evidence, or not enough data. An unknown code is not enough data,
 * never the raw code. */
function copState(cop) {
  const c = cop || {};
  if (c.basis !== "map") return copReading(c);
  // Under a performance map (`cop.basis`, R11-OUTSIDE-COP-SOURCE-CARD): with
  // learning off the reading is the map at its scale, never a wait; with it on,
  // every reading says the map is in force and one factor on it is learned.
  const scale = readNumber(c.scale);
  if (c.cop_refusal === "cop_learning_off" && !c.alarm) {
    return { value: scale === null ? "—" : L("health.model_cop_map", { v: scale.toFixed(2) }),
      reason: L("health.cop_map_fixed"), tone: "ok", watched: false };
  }
  const s = copReading(c);
  return { ...s, reason: [s.reason, L("health.cop_map_learns")].join(" ") };
}

/** The COP reading on the nameplate law, and under a map before its words. */
function copReading(c) {
  const obs = c.cop_observability;
  const words = (code) => (STRINGS.en[`health.cop_reason_${code}`] !== undefined ? L(`health.cop_reason_${code}`) : null);
  const scale = readNumber(c.scale);
  if (c.alarm) return { value: L("health.model_cop_low"), reason: L("health.model_cop_alarm"), tone: "warn", watched: true };
  if (obs === "not_measurable" || obs === "no_electric_meter" || obs === "estimated_inputs" || obs === "sensor_estimate") {
    return { value: "—", reason: words(obs), tone: "ok", watched: false };
  }
  if (readNumber(c.watched_buckets) > 0 && scale !== null) {
    const source = obs === "heat_metered" || obs === "sensor" ? words(obs) : "";
    return { value: L("health.model_cop_normal", { v: scale.toFixed(2) }),
      reason: [L("health.model_cop_fine"), source].filter(Boolean).join(" "), tone: "ok", watched: true };
  }
  return { value: "—", tone: "ok", watched: false,
    reason: words(c.cop_refusal) || scoreReasonText("cop_watch_learning") };
}

/** "What the model has learned" (R9-UX-7): the model status sensor's rows. */
function healthModelHtml(plan) {
  const a = healthModelAttrs(plan);
  if (!a) return "";
  const num = (v) => (v === null || v === undefined || v === "" ? NaN : Number(v));
  const lp = a.learner_progress || {};
  const rows = [];
  const hl = a.heat_loss || {};
  const house = learnerPhase(lp.house);
  if (Number.isFinite(num(a.heat_loss_w_per_k)) && house !== null) {
    // Without a power meter the house's scale cannot be told from what the
    // pump delivers (R10-DEMAND-OVERBOOK, #2499), so it is neither called
    // learned nor drawn with a learned bar.
    const observable = inputAssigned(plan, "heat_pump_power_entity");
    const detail = !observable ? L("health.model_unobservable")
      : hl.learned ? `${L("health.model_from", { n: hl.samples })} ${healthVersusSettings(L("health.model_house"), hl.scale)}`
        : house ? house.text : L("health.model_estimate");
    rows.push(healthModelRow("heat_loss", L("health.model_heat_loss"), detail,
      L("health.model_w_per_k", { v: Math.round(num(a.heat_loss_w_per_k)) }),
      !observable ? 0 : hl.learned ? 1 : house ? house.share : 0));
  }
  const sol = a.solar_aperture || {};
  const solar = learnerPhase(lp.solar);
  if (Number.isFinite(num(sol.scale)) && solar !== null) {
    const n = num(sol.samples) || 0, need = num(sol.needed) || 0;
    rows.push(healthModelRow("solar", L("health.model_solar"),
      solar ? solar.text : need > 0 && n < need ? L("health.model_learning", { n, need }) : L("health.model_from", { n }),
      L("health.model_window", { v: num(sol.scale).toFixed(2) }), solar ? solar.share : need > 0 ? n / need : 1));
  }
  const lf = a.lower_floor || {};
  const lower = learnerPhase(lp.lower);
  if ((lf.learned || lower) && Number.isFinite(num(lf.ratio))) {
    rows.push(healthModelRow("lower", L("health.model_lower"),
      lf.learned ? `${L("health.model_from", { n: lf.samples })} ${healthVersusSettings(L("health.model_lower_floor"), lf.ratio)}`
        : lower.text,
      L("health.model_share", { v: Math.round(num(lf.ratio) * 100) }), lf.learned ? 1 : lower.share));
  }
  const tk = a.tank_cooling;
  if (tk && Number.isFinite(num(tk.rate_c_per_h))) {
    rows.push(healthModelRow("tank", L("health.model_tank"),
      tk.learned ? L("health.model_from", { n: tk.samples }) : L("health.model_default"),
      L("health.model_per_hour", { v: num(tk.rate_c_per_h).toFixed(1) }), tk.learned ? 1 : 0));
  }
  const cop = a.cop;
  if (cop && (cop.alarm || Number.isFinite(num(cop.scale)) || cop.cop_observability || cop.cop_refusal)) {
    const s = copState(cop);
    const at = Date.parse(cop.measured_cop_at);
    const age = Number.isFinite(at) && at <= Date.now() ? L("health.cop_measured", { age: fmtMinutes((Date.now() - at) / 60000) }) : "";
    rows.push(healthModelRow("cop", L("health.model_cop"), [s.reason, age].filter(Boolean).join(" "),
      s.value, s.watched ? 1 : 0, s.tone));
  }
  const gains = learnerPhase(lp.gains);
  if (Array.isArray(a.internal_gains_kw) && a.internal_gains_kw.length === 24 && gains !== null) {
    rows.push(healthGainsRow(a.internal_gains_kw, gains && gains.share < 1 ? gains : null));
  }
  return rows.length ? `<div class="health-model"><h3 class="health-h">${esc(L("health.model"))}</h3>${rows.join("")}</div>` : "";
}

function healthChecklistHtml(plan, admin) {
  const status = (plan.statEntity(HEALTH_STATUS_SUFFIX) || {}).attributes || {};
  const items = [
    ["price", Number(status.prices_available) > 0, ""],
    ["weather", Number(status.weather_forecast_available) > 0, ""],
    ["indoor", inputAssigned(plan, "indoor_temp_entity"), ""],
    ["control", inputAssigned(plan, "heat_pump_switch_entity"), ""],
    ["power", inputAssigned(plan, "heat_pump_power_entity"), "assign"],
    ["insight", false, "show_entities"],
  ];
  return `<h3 class="health-h">${esc(L("health.checklist"))}</h3>` + items.map(([id, done, act]) =>
    `<div class="health-row" data-check="${id}" data-done="${done}"><span class="health-mark">${done ? "✓" : ""}</span>` +
    `<span class="fact-text">${esc(L(`health.check_${id}`))}</span>` +
    (!done && act && (admin || !ADMIN_ACTS.has(act)) ? `<button type="button" class="fact-act" data-act="${act}"${act === "assign" ? ' data-key="heat_pump_power_entity"' : ""}>` +
      `${esc(L(act === "assign" ? "health.act_assign" : "health.act_show"))}</button>` : "") + `</div>`).join("");
}

const DEBUG_DAYS = 7; // debugger.py's collection window

/** This entry's debug collection, from the `debug_collect` service's
 * response (`{context, response: {debug: {<entry id>: status}}}`), or null:
 * a status at any other level, or keyed by another entry, is not ours. */
function debugStatusOf(res, entryId) {
  const s = res && res.response && res.response.debug && res.response.debug[entryId];
  return s && typeof s === "object" ? s : null;
}

/** Whether the logged-in user may call the integration's admin actions
 * (`services.py` registers them through Home Assistant's admin gate): the
 * frontend's `hass.user.is_admin`. Only an explicit `false` hides a control;
 * a hass with no user object (an older frontend, a preview) keeps them, since
 * the backend refuses a non-admin's call either way. */
function isAdmin(hass) {
  return !(hass && hass.user && hass.user.is_admin === false);
}

/** The inbox and Health checklist actions that end in an admin action: the
 * setup picker (`assign_entity`), `apply_schedule`,
 * `restore_learned_snapshot` and `debug_collect`. A non-admin sees the row's
 * advice without its button. */
const ADMIN_ACTS = new Set([
  "assign", "apply_dhw", "apply_valve", "adopt_refit", "restore_snapshot", "debug_start",
]);

/** Ask the backend for this entry's collection and redraw when it changed.
 * The state is on no entity, only in the service's response (#2809). */
async function healthDebugRefresh(host, action = "status") {
  host._debugAt = Date.now();
  const entryId = await configEntryId(host);
  if (!entryId) return;
  let res = null;
  try {
    res = await host.hass.callService("heatpump_optimizer", "debug_collect",
      { action, entry_id: entryId }, undefined, false, true);
  } catch (_err) { /* no answer: off */ }
  const st = debugStatusOf(res, entryId);
  if (JSON.stringify(st) === JSON.stringify(host._debug || null)) return;
  host._debug = st;
  host._render();
}

/** The collection row: active, finished, or off, and a Start that discards a
 * finished collection only on a second press, after saying so (#2815). */
function healthDebugHtml(host) {
  // `debug_collect` is an admin action, its status included: a non-admin's
  // card neither asks for it nor draws a row it could not act on.
  if (!isAdmin(host.hass)) return "";
  if (Date.now() - (host._debugAt || 0) > 60000) healthDebugRefresh(host);
  const st = host._debug || {};
  const rows = Number(st.rows) || 0;
  const start = Date.parse(st.started_at);
  const days = Number.isFinite(start) ? Math.max(0, Math.ceil((start + DEBUG_DAYS * 864e5 - Date.now()) / 864e5)) : DEBUG_DAYS;
  const state = st.active ? "active" : st.final ? "final" : "off";
  const text = host._debugArmed && state === "final" ? L("health.debug_confirm")
    : state === "active" ? L("health.debug_active", { rows, days })
      : state === "final" ? L("health.debug_final", { rows }) : L("health.debug_off");
  return `<div class="health-row health-debug" data-debug="${state}"><span class="fact-text">${esc(L("health.debug_title"))}` +
    `<span class="fact-sub">${esc(text)}</span></span>` +
    (state === "active" ? "" : `<button type="button" class="fact-act" data-act="debug_start">${esc(L("health.act_debug_start"))}</button>`) +
    `</div>`;
}

// Scoped to the page that draws it, like RECEIPT_CSS: the card's shared style
// block and every other page's markup stay as they were. The inputs span the
// page in as many columns as fit (owner, item 2).
const HEALTH_CSS = `.health-inputs {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(18em, 1fr)); gap: 0 12px;
}`;

function healthPageHtml(host) {
  const plan = host.plan;
  return `<style>${HEALTH_CSS}</style><div class="setup-page health-page">
    <div class="health-cols">
      <div class="health-col">${healthPlanHtml(plan)}</div>
      <div class="health-col">${healthLearningHtml(plan)}</div>
    </div>
    ${healthInputsHtml(plan)}
    ${healthModelHtml(plan)}
    <div class="health-row health-support"><span class="fact-text">${esc(L("health.support_title"))}
      <span class="fact-sub">${esc(L("health.support_detail"))}</span></span>
      <button type="button" class="fact-act" data-act="diagnostics">${esc(L("health.act_diagnostics"))}</button></div>
    ${healthDebugHtml(host)}
    ${healthChecklistHtml(plan, isAdmin(host.hass))}
    <div class="setup-result" role="status"></div></div>`;
}

// ---- The Savings tab's receipt and replay (R9-UX-6) -------------------------
//
// Both read the enabled monthly-savings sensor: `receipts` (every month the
// ledger froze, oldest first) and `plan_replay` (yesterday's promise beside
// what was measured). The total, the lines it adds (`basis`) and the
// partition by reason are the backend's; this only lays them out.
// Module-level, like the advisor page, for the host's own-member ratchet.

// Scoped to the page that draws them, so the card's shared style block and
// every other page's markup stay as they were.
const RECEIPT_CSS = `
/* The month's receipt beside where its spot money went, and
   yesterday's plan against what was measured. Rows are the savings
   table's typography; the reason bars are one hue, labelled directly. */
.receipt-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(18em, 1fr));
  gap: var(--hpo-space-3, 12px) var(--hpo-space-5, 24px); margin: 0.5em 0 1em;
}
.receipt-sub, .replay-sub { color: var(--hpo-text-2, #727272); font-size: var(--hpo-text-sm, 13px); }
.receipt-total { font-size: 2em; font-weight: 600; font-variant-numeric: tabular-nums; }
.receipt-h { margin: 0 0 6px; font-size: 1em; font-weight: 600; }
.receipt-bar {
  display: grid; grid-template-columns: minmax(0, 1fr) 7em auto;
  gap: 8px; align-items: center; font-size: var(--hpo-text-sm, 13px); padding: 3px 0;
}
.receipt-bar .rb-track {
  height: 10px; border-radius: 5px; overflow: hidden;
  background: var(--hpo-divider, #e0e0e0);
}
.receipt-bar .rb-fill { display: block; height: 100%; background: var(--hpo-accent, #026aa8); }
.receipt-bar .rb-val { text-align: right; font-weight: 600; font-variant-numeric: tabular-nums; }
.replay { margin: 0.5em 0 1em; }
.replay-leg {
  display: flex; flex-wrap: wrap; gap: 4px 18px; margin: 4px 0;
  font-size: var(--hpo-text-sm, 13px); color: var(--hpo-text-2, #727272);
}
.replay-leg span { display: inline-flex; gap: 6px; align-items: center; }
.replay svg { width: 100%; height: auto; display: block; }
`;

const finiteNum = (n) => typeof n === "number" && Number.isFinite(n);

/** The note a fuel source's month carries, by its own row's saving_<source>_cost
 * (ledger _fuel_columns), never the price in force now: the fuel cost subtracted,
 * or the cost not counted, where the row states no saving; "" without that source. */
function sourceNoteKey(row, source) {
  const cost = row ? row[`saving_${source}_cost`] : undefined;
  return cost === "estimated" ? `savings.${source}_estimated` : cost === "not_counted" ? `savings.${source}_note` : "";
}

/** The latest receipt's lines, its total and where its spot money went. */
function receiptHtml(st, rows, cur) {
  const list = Array.isArray(st.attributes.receipts) ? st.attributes.receipts : [];
  const r = list.length ? list[list.length - 1] : null;
  if (!r || !r.lines || typeof r.lines !== "object") return "";
  const basis = Array.isArray(r.basis) ? r.basis.filter((n) => r.lines[n]) : [];
  const money = (n) => (finiteNum(n) ? `${n.toFixed(2)} ${cur}` : "—");
  const kwh = (e) => (finiteNum(e.kwh) ? `${e.kwh.toFixed(0)} kWh` : "");
  const starts = L("receipt.starts", { n: finiteNum(r.compressor_starts) ? r.compressor_starts : 0 });
  const what = {
    capacity: () => (finiteNum(r.capacity_peak_kw) ? L("receipt.peak", { kw: r.capacity_peak_kw.toFixed(1) }) : ""),
    wear: () => starts,
  };
  const tr = (label, basisText, cost, cls = "") =>
    `<tr${cls}><td>${esc(label)}</td><td class="num">${esc(basisText)}</td><td class="num">${esc(cost)}</td></tr>`;
  const lines = basis.map((n) =>
    tr(L(`receipt.line_${n}`), (what[n] || (() => kwh(r.lines[n])))(), money(r.lines[n].sek)));
  // Wear is booked only once the user prices a start; until then the
  // receipt says so rather than showing a zero it never measured.
  if (!basis.includes("wear") && finiteNum(r.compressor_starts) && r.compressor_starts > 0) {
    lines.push(tr(L("receipt.line_wear"), starts, L("receipt.not_priced")));
  }
  const row = rows.find((x) => x && x.month === r.month);
  const fuelNotes = ["wood", "hybrid"].map((s) => {
    const k = sourceNoteKey(row, s);
    return k ? `<div class="receipt-sub receipt-${s}-note">${esc(L(k))}</div>` : "";
  }).join("");
  const saved = row && finiteNum(row.savings_sek)
    ? `<div>${esc(L("receipt.saved", {
        amount: row.savings_sek.toFixed(2), unit: cur,
        pct: finiteNum(row.savings_pct) ? `${row.savings_pct.toFixed(0)} %` : "—",
      }))}</div>${fuelNotes}`
    : row && row.below_meter_floor
      ? `<div class="receipt-sub receipt-floor-note">${esc(L("savings.meter_floor_note"))}</div>`
      : fuelNotes;
  const covers = basis.map((n) => L(`receipt.line_${n}`).toLowerCase()).join(", ");
  const reasons = Object.entries(r.reasons || {})
    .filter(([, e]) => e && finiteNum(e.sek) && e.sek > 0)
    .sort((a, b) => b[1].sek - a[1].sek);
  const top = reasons.length ? reasons[0][1].sek : 0;
  const bars = reasons.map(([code, e]) => {
    const label = REASON_LABELS[code] ? L(REASON_LABELS[code]) : code;
    return `<div class="receipt-bar"><span>${esc(label)}</span><span class="rb-track"><i class="rb-fill" style="width:${((e.sek / top) * 100).toFixed(1)}%"></i></span><span class="rb-val">${esc(money(e.sek))}</span></div>`;
  }).join("");
  return `<div class="receipt-grid"><div class="receipt">
      <div class="receipt-sub">${esc(L("receipt.closed", { month: String(r.month || "") }))}</div>
      <div class="receipt-total">${esc(money(r.total_sek))}</div>${saved}
      <table class="savings-table receipt-table"><thead><tr>
        <th>${esc(L("receipt.col_line"))}</th><th class="num">${esc(L("receipt.col_basis"))}</th>
        <th class="num">${esc(L("receipt.col_cost"))}</th></tr></thead>
      <tbody>${lines.join("")}${tr(L("receipt.total"), "", money(r.total_sek), ' class="receipt-total-row"')}</tbody></table>
      <div class="receipt-sub">${esc(L("receipt.covers", { lines: covers }))}</div></div>
    ${bars ? `<div class="receipt-reasons"><h3 class="receipt-h">${esc(L("receipt.by_reason"))}</h3>${bars}</div>` : ""}</div>`;
}

/** The promise's value at `h` hours, interpolated between its steps. */
function promiseAt(values, stepH, h) {
  const i = Math.min(Math.max(h / stepH, 0), values.length - 1);
  const lo = Math.floor(i);
  const hi = Math.min(lo + 1, values.length - 1);
  return values[lo] + (values[hi] - values[lo]) * (i - lo);
}

/** One concept-A panel: a dashed promise and a solid measurement, one colour. */
function replayPanel(y0, series, colour, title, unit) {
  const W = 600, LEFT = 40, RIGHT = 8, H = 110;
  const vals = series.flatMap((pts) => pts.map((p) => p[1]));
  let lo = Math.floor(Math.min(...vals)), hi = Math.ceil(Math.max(...vals));
  if (hi <= lo) hi = lo + 1;
  const x = (h) => LEFT + ((W - LEFT - RIGHT) * h) / 24;
  const y = (v) => y0 + H - ((v - lo) / (hi - lo)) * H;
  const grid = [lo, (lo + hi) / 2, hi].map((v) =>
    `<line x1="${LEFT}" x2="${W - RIGHT}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" stroke="var(--hpo-divider, #e0e0e0)"/><text x="${LEFT - 6}" y="${(y(v) + 4).toFixed(1)}" font-size="11" text-anchor="end" fill="var(--hpo-text-2, #727272)">${Number(v.toFixed(1))}</text>`).join("");
  const paths = series.map((pts, k) => pts.length < 2 ? "" :
    `<path d="${pts.map((p, j) => `${j ? "L" : "M"}${x(p[0]).toFixed(1)} ${y(p[1]).toFixed(1)}`).join(" ")}" fill="none" stroke="${colour}" stroke-width="2" stroke-linejoin="round"${k === 0 ? ' stroke-dasharray="6 4"' : ""}/>`).join("");
  return `<text x="${LEFT}" y="${y0 - 8}" font-size="12" font-weight="600" fill="var(--hpo-text, #212121)">${esc(title)}</text><text x="${W - RIGHT}" y="${y0 - 8}" font-size="11" text-anchor="end" fill="var(--hpo-text-2, #727272)">${esc(unit)}</text>${grid}${paths}`;
}

/** Yesterday: the plan's promise at midnight against what was measured. */
function replayHtml(st, cur) {
  const rp = st.attributes.plan_replay;
  if (!rp || !Array.isArray(rp.room) || !Array.isArray(rp.cost) || !(rp.step_minutes > 0)) return "";
  const stepH = rp.step_minutes / 60;
  const m = rp.measured || {};
  const t = Array.isArray(m.t) ? m.t : [];
  const room = t.map((h, i) => [h, m.room && m.room[i]]).filter((p) => finiteNum(p[1]));
  const cost = Array.isArray(m.cost) ? t.map((h, i) => [h, m.cost[i]]).filter((p) => finiteNum(p[1])) : null;
  const promised = (vals) => vals.map((v, i) => [i * stepH, v]);
  const dev = room.length
    ? room.reduce((n, p) => n + Math.abs(p[1] - promiseAt(rp.room, stepH, p[0])), 0) / room.length
    : null;
  const words = [];
  if (dev !== null) words.push(L("replay.summary_temp", { dev: dev.toFixed(1) }));
  if (cost && cost.length) {
    const last = cost[cost.length - 1];
    words.push(L("replay.summary_cost", {
      measured: last[1].toFixed(2), promised: promiseAt(rp.cost, stepH, last[0]).toFixed(2), unit: cur,
    }));
  } else {
    words.push(L("replay.no_meter"));
  }
  const ticks = [0, 6, 12, 18, 24].map((h) =>
    `<text x="${(40 + (552 * h) / 24).toFixed(1)}" y="324" font-size="11" text-anchor="${h === 0 ? "start" : h === 24 ? "end" : "middle"}" fill="var(--hpo-text-2, #727272)">${String(h).padStart(2, "0")}:00</text>`).join("");
  const house = "var(--hpo-series-house_temp, #008300)";
  const price = "var(--hpo-series-price, #4a3aa7)";
  const svg = `<svg viewBox="0 0 600 330" role="img" aria-label="${esc(L("replay.title"))}">${
    replayPanel(28, [promised(rp.room), room], house, L("replay.indoor"), "°C")}${
    replayPanel(182, [promised(rp.cost), cost || []], price, L("replay.cost"), L("replay.cost_unit", { unit: cur }))}${ticks}</svg>`;
  const key = (dash) => `<svg width="26" height="8" aria-hidden="true"><line x1="0" x2="26" y1="4" y2="4" stroke="currentColor" stroke-width="2"${dash ? ' stroke-dasharray="6 4"' : ""}/></svg>`;
  const at = typeof rp.start === "string" ? rp.start.slice(11, 16) : "00:00";
  return `<div class="replay"><h3 class="receipt-h">${esc(L("replay.title"))}</h3>
    <div class="replay-sub">${esc(words.join(" "))}</div>
    <div class="replay-leg"><span>${key(true)}${esc(L("replay.promised", { time: at }))}</span><span>${key(false)}${esc(L("replay.measured"))}</span></div>${svg}</div>`;
}

// ---- The sensor advisor page (#1269) ---------------------------------------
//
// Draws the `sensor_advisor` attribute the plan sensors publish: the
// backend's ranking of which UNCONFIGURED optional temperature sensors
// would tighten the thermal model most. The card renders the ranking and
// routes action through the setup page's assign picker -- the physics
// never crosses into JavaScript, so the page can never disagree with what
// the model believes a sensor is worth. Module-level functions rather than
// element members: the host's own-member ratchet exists to push exactly
// this kind of page renderer out to a collaborator shape.
function advisorPageHtml(host) {
  const adv = host.plan.attrRaw("sensor_advisor", null);
  const rows = adv && Array.isArray(adv.candidates) ? adv.candidates : [];
  const inbox = advisorInboxHtml(host);
  if (!rows.length) {
    // Absent means the backend ranked nothing: every optional temperature
    // sensor is configured. Same shape as the savings page's empty copy
    // -- a page that explains itself rather than drawing an empty table.
    return `<div class="setup-page advisor-page">${inbox}<div class="empty">
      ${esc(L("advisor.empty"))}</div>
      <div class="setup-result" role="status"></div></div>`;
  }
  const spread = (row) => {
    const value = Number(row.spread_c);
    return Number.isFinite(value)
      ? `±${value.toFixed(2)} °C <span class="fact-est">${esc(L("advisor.estimated"))}</span>`
      : "—";
  };
  const isPriced = (row) => !!(row && row.priced);
  const priced = rows.filter(isPriced);
  const unpriced = rows.filter((row) => row && !row.priced);
  // Every quantified row carries the estimate badge and its spread; a row
  // the proxy cannot price renders its reason instead of a number, below
  // every ranked row, so it can never pose as one.
  // A row's action is the assign picker, an admin action: a non-admin's
  // ranking is the same rows as text, without the hint to act on them.
  const admin = isAdmin(host.hass);
  const tag = admin ? 'button type="button"' : "div";
  const rowHtml = (row) => `<${tag} class="fact-row"
      data-key="${esc(String(row.key || ""))}">
      <span class="fact-label">${esc(String(row.label || row.key || ""))}</span>
      <span class="fact-value">${isPriced(row)
        ? spread(row)
        : esc(L(`advisor.reason_${row.reason || "no_clamped_parameter"}`))}
      </span>
    </${admin ? "button" : "div"}>`;
  return `<div class="setup-page advisor-page">
    ${inbox}
    <div class="fact-head">
      <span class="fact-title">${esc(L("advisor.heading"))}</span>
      <span class="fact-basis">${esc(L(
        adv.basis === "history" ? "advisor.basis_history" : "advisor.basis_config"
      ))}</span>
    </div>
    <div class="fact-note">${esc(L("advisor.spread_note"))}</div>
    ${priced.map(rowHtml).join("")}
    ${unpriced.length ? `<div class="fact-unpriced-head">${esc(L("advisor.unpriced_heading"))}</div>` : ""}
    ${unpriced.map(rowHtml).join("")}
    ${admin ? `<div class="setup-hint">${esc(L("advisor.act_hint"))}</div>` : ""}
    <div class="setup-result" role="status"></div>
  </div>`;
}

/** Wire the advisor page's rows: acting on a suggestion lands in the setup
 * page's assign picker for that exact slot, pre-opened -- the one editing
 * lane the card already owns, rather than a second one grown here. */
function attachAdvisorPage(host, root) {
  attachAdvisorInbox(host, root);
  for (const row of root.querySelectorAll(".fact-row")) {
    row.addEventListener("click", (ev) => {
      stop(ev);
      const key = row.dataset.key;
      if (!key) return;
      openSetupSlot(host, key, ev);
    });
  }
}

const ASSISTANT_CSS = `
.setup-assistant {
  margin-top: var(--hpo-space-4, 16px);
  padding-top: var(--hpo-space-3, 12px);
  border-top: 1px solid var(--hpo-divider, #e0e0e0);
}
.setup-assistant .asst-head { margin: 0 0 6px; font-size: 1em; font-weight: 600; color: var(--hpo-text, #212121); }
.setup-assistant .asst-note { margin: 6px 0; font-size: var(--hpo-text-sm, 13px); color: var(--hpo-text-2, #727272); line-height: 1.4; }
.setup-assistant .asst-row { display: flex; flex-wrap: wrap; gap: var(--hpo-space-2, 8px); margin: var(--hpo-space-2, 8px) 0; }
.setup-assistant .asst-btn {
  min-height: 44px; min-width: 44px; box-sizing: border-box;
  padding: 8px 14px; border-radius: var(--hpo-radius-s, 6px);
  border: 1px solid var(--hpo-divider, #e0e0e0);
  background: var(--hpo-surface-2, #f7f9fb); color: var(--hpo-ink, #212121);
  font-size: var(--hpo-text-sm, 13px); font-weight: 500; cursor: pointer;
}
.setup-assistant .asst-btn:disabled {
  background: var(--hpo-surface, #ffffff); color: var(--hpo-text-2, #727272);
  border-style: dashed; cursor: default;
}
.setup-assistant .asst-answer {
  width: 100%; box-sizing: border-box; min-height: 88px; padding: 8px;
  font-family: monospace; font-size: var(--hpo-text-sm, 13px);
  border: 1px solid var(--hpo-divider, #e0e0e0); border-radius: var(--hpo-radius-s, 6px);
  background: var(--hpo-surface, #ffffff); color: var(--hpo-text, #212121);
}
.setup-assistant .asst-brief {
  max-height: 220px; overflow: auto; padding: 8px; white-space: pre-wrap;
  word-break: break-word; font-size: 12px;
  border: 1px solid var(--hpo-divider, #e0e0e0); border-radius: var(--hpo-radius-s, 6px);
  background: var(--hpo-surface-2, #f7f9fb); color: var(--hpo-ink, #212121);
}
.setup-assistant .asst-table { width: 100%; border-collapse: collapse; margin: 8px 0; font-size: var(--hpo-text-sm, 13px); }
.setup-assistant .asst-table th, .setup-assistant .asst-table td {
  text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--hpo-divider, #e0e0e0); vertical-align: top;
}
.setup-assistant .asst-status { margin-top: 6px; font-size: var(--hpo-text-sm, 13px); color: var(--hpo-text, #212121); }
`;

function setupAssistantHtml(host) {
  if (!isAdmin(host.hass)) return "";
  const res = host._asstResult;
  const escL = (k) => esc(L(k));
  const list = (k) => (res && Array.isArray(res[k]) && res[k]) || [];
  const accepted = list("accepted");
  const refused = list("refused");
  const unchanged = list("unchanged");
  const table = accepted.length
    ? `<table class="asst-table"><thead><tr>
        ${[
          "setup.assistant_col_setting",
          "setup.assistant_col_current",
          "setup.assistant_col_proposed",
          "setup.assistant_col_reason",
        ]
          .map((k) => `<th>${escL(k)}</th>`)
          .join("")}
      </tr></thead><tbody>${accepted.map((item) => `<tr>
        <td><code>${esc(String(item.key || ""))}</code></td>
        <td>${esc(String(item.current ?? ""))}</td>
        <td>${esc(String(item.value ?? ""))}</td>
        <td>${esc(String(item.reason || ""))}</td>
      </tr>`).join("")}</tbody></table>`
    : "";
  const refBlock = refused.length
    ? `<p class="asst-note"><strong>${escL("setup.assistant_refused_head")}:</strong> ${refused.map(
        (r) => `${esc(String(r.key || ""))} (${esc(String(r.reason_class || ""))})`
      ).join(", ")}</p>`
    : "";
  const unchBlock = unchanged.length
    ? `<p class="asst-note"><strong>${escL("setup.assistant_unchanged_head")}:</strong> ${unchanged.map((k) => esc(String(k))).join(", ")}</p>`
    : "";
  const dark = Boolean(host.hass && host.hass.themes && host.hass.themes.darkMode);
  return `<style>${themeFallbacks(ASSISTANT_CSS, dark)}</style>
    <div class="setup-assistant">
      <h3 class="asst-head">${escL("setup.assistant_title")}</h3>
      <p class="asst-note">${escL("setup.assistant_disclaimer")}</p>
      <div class="asst-row">
        <button type="button" class="asst-btn asst-export">${escL("setup.assistant_btn_export")}</button>
      </div>
      ${host._asstPrompt ? `<pre class="asst-brief">${esc(host._asstPrompt)}</pre>` : ""}
      <textarea class="asst-answer" rows="5" placeholder="${escL("setup.assistant_answer_ph")}">${esc(host._asstAnswer || "")}</textarea>
      <div class="asst-row">
        <button type="button" class="asst-btn asst-validate">${escL("setup.assistant_btn_validate")}</button>
        <button type="button" class="asst-btn asst-apply"${accepted.length ? "" : " disabled"}>${escL("setup.assistant_btn_apply")}</button>
      </div>
      <p class="asst-note">${escL("setup.assistant_stage_hint")}</p>
      ${table}${refBlock}${unchBlock}
      <div class="asst-status" role="status">${esc(host._asstStatus || "")}</div>
    </div>`;
}

function attachSetupAssistant(host, root) {
  const box = root.querySelector(".setup-assistant");
  if (!box) return;
  const setStatus = (msg) => {
    host._asstStatus = msg;
    const el = box.querySelector(".asst-status");
    if (el) el.textContent = msg;
  };
  const ta = box.querySelector(".asst-answer");
  ta?.addEventListener("input", (ev) => {
    host._asstAnswer = (ev.target && ev.target.value) || "";
  });
  const call = async (svc, payload) => {
    const entryId = await configEntryId(host);
    const args = entryId ? { entry_id: entryId, ...payload } : payload;
    const res = await host.hass.callService("heatpump_optimizer", svc, args, undefined, false, true);
    return (res && res.response) || res || {};
  };
  const readAnswer = () => (ta && ta.value) || host._asstAnswer || "";
  const runAction = async (ev, handler) => {
    stop(ev);
    try {
      await handler();
    } catch (err) {
      setStatus(L("setup.assistant_err", { err: serviceFailureText(host.hass, err) }));
    }
  };
  const wireAction = (selector, handler) => {
    box.querySelector(selector)?.addEventListener("click", (ev) => runAction(ev, handler));
  };
  wireAction(".asst-export", async () => {
    const out = await call("export_tuning_brief", {});
    host._asstPrompt = out.prompt || "";
    host._asstStatus = "";
    host._render();
  });
  wireAction(".asst-validate", async () => {
    const answer = readAnswer();
    host._asstAnswer = answer;
    const out = await call("suggest_settings", { answer, stage: false });
    host._asstResult = out;
    host._asstStatus = (!(out.accepted || []).length && !(out.refused || []).length)
      ? L("setup.assistant_empty") : "";
    host._render();
  });
  if (host._asstResult && Array.isArray(host._asstResult.accepted) && host._asstResult.accepted.length) {
    box.querySelector(".asst-apply")?.addEventListener("click", (ev) => runAction(ev, async () => {
      const out = await call("suggest_settings", { answer: readAnswer(), stage: true });
      if (out && out.staged === false) {
        setStatus(L("setup.assistant_empty"));
        return;
      }
      host._asstStatus = L("setup.assistant_applied");
      host._render();
      await openHaLink(host, "options", null);
    }));
  }
}

/** The deep link into the Setup tab: that slot's assign picker, open. The
 * one owner of "take me to this sensor", for every tab that offers it (the
 * advisor ranking, the inbox's Assign, the Health checklist's Assign); the
 * picker's own state belongs to `SetupPage.openPicker`.
 *
 * Keyboard activation (Enter/Space on a button) fires click with detail 0;
 * those users need focus handed into the picker the way the setup page's own
 * keyboard path does, or the rebuild drops them at the top of the dialog. */
function openSetupSlot(host, key, ev) {
  if (!host.setup.openPicker(key, !(ev && ev.detail > 0))) return;
  host.dialog.page = "setup";
  host.dialog.scroll = 0;
  host._render();
}

/** The inbox's actions, each through a lane the card already owns: the
 * setup picker, the plan page's schedule editor, the `assign_entity`
 * service, or Home Assistant's own settings page. */
function attachAdvisorInbox(host, root) {
  const note = (text) => {
    const out = root.querySelector(".setup-result");
    if (out) out.textContent = text;
  };
  for (const btn of root.querySelectorAll(".fact-act")) {
    btn.addEventListener("click", async (ev) => {
      stop(ev);
      const act = btn.dataset.act;
      if (act === "assign") {
        openSetupSlot(host, btn.dataset.key, ev);
        return;
      } else if (act === "apply_dhw") {
        const to = Number(btn.dataset.target);
        if (!Number.isFinite(to)) return;
        try {
          await host.hass.callService("heatpump_optimizer", "apply_schedule", {
            dhw_setpoint: to,
          });
          note(L("advisor.applied_setpoint", { to }));
        } catch (err) {
          note(L("advisor.apply_failed", { error: serviceFailureText(host.hass, err) }));
        }
        return;
      } else if (act === "try_degree") {
        // Seed the what-if slider with the tile's target and run it.
        const to = Number(btn.dataset.target);
        if (Number.isFinite(to)) host.whatIf.draft().comfort = Math.min(24, Math.max(16, to));
        host.dialog.page = "plan";
        host.dialog.scroll = 0;
        host._render();
        host.whatIf.run();
        return;
      } else if (act === "dismiss_feedback") {
        dismissFeedback();
        host._render();
        return;
      } else if (act === "open_options") {
        openHaLink(host, "options", null);
        return;
      } else if (act === "show_entities") {
        openHaLink(host, "entities", null);
        return;
      } else if (act === "diagnostics") {
        await downloadDiagnostics(host);
        return;
      } else if (act === "debug_start") {
        // A finished collection is discarded by a start: the first press only
        // says so (#2815).
        if ((host._debug || {}).final && Number(host._debug.rows) > 0 && !host._debugArmed) {
          host._debugArmed = true;
          host._render();
          return;
        }
        host._debugArmed = false;
        await healthDebugRefresh(host, "start");
        return;
      } else if (act === "apply_valve") {
        const to = Number(btn.dataset.target);
        try {
          await host.hass.callService("heatpump_optimizer", "assign_entity", {
            key: "mixing_valve_target_entity", entity_id: "", manual_setpoint: to,
          });
          note(L("advisor.applied", { to }));
        } catch (err) {
          note(L("advisor.apply_failed", { error: serviceFailureText(host.hass, err) }));
        }
        return;
      } else if (act === "adopt_refit" || act === "restore_snapshot") {
        try {
          await host.hass.callService("heatpump_optimizer", "restore_learned_snapshot",
            act === "adopt_refit" ? { source: "refit" } : {});
          note(L("advisor.restarted"));
        } catch (err) {
          note(L("advisor.apply_failed", { error: serviceFailureText(host.hass, err) }));
        }
        return;
      }
      host.dialog.scroll = 0;
      host._render();
    });
  }
}

// ---- ExpandedDialog -------------------------------------------------------
// The enlarged view: a native <dialog> shown with showModal(), its Plan and
// Setup tabs, the scroll offset carried across the rebuild every plan
// refresh performs, and the font size its chrome derives from its measured
// width. Owns whether the card is expanded and which page shows; the host
// composes the page's body and wires it through `sync`'s hooks. Uses
// `host.shadowRoot`, `host.renderForced()` and `host.view.onDialogClosed()`.
// PR 4b of #136.
class ExpandedDialog {
  constructor(host) {
    this.host = host;
    this.expanded = false;
    // Which page the dialog shows. `undefined` means "not chosen yet": the
    // render cycle picks the first page once it knows whether there is a
    // plan (`pickDefaultPage`), and only then, so a tab the user chose is
    // never overridden by a later refresh.
    this.page = undefined;
    // The body's scroll offset, carried across the rebuild.
    this.scroll = 0;
    // The font size last written to the dialog, so an unchanged value is
    // not rewritten on every pointer move (`scaleFont`).
    this.fontPx = 0;
    this.onDialogClick = this.onDialogClick.bind(this);
    this.onDialogClose = this.onDialogClose.bind(this);
  }

  /** The page to draw: "setup" when chosen, "plan" otherwise. */
  activePage() {
    if (this.page === "setup") return "setup";
    if (this.page === "savings") return "savings";
    if (this.page === "advisor") return "advisor";
    if (this.page === "health") return "health";
    return "plan";
  }

  /** Remember where the user was before `root` is rebuilt: the body scrolls,
   * and a plan refresh on the coordinator's schedule must not jump it back
   * to the top mid-edit. A body still showing another page than the one
   * about to be drawn (a tab was just pressed, which zeroed the offset) has
   * no position to carry: the new page opens at its top (R10-UX-HEALTH
   * item 3, its first row drawn under the head at the old page's offset). */
  saveScroll(root) {
    const [body, shown] = [".dlg-body", ".dlg-tab.active"].map((sel) => root.querySelector(`dialog.expanded ${sel}`));
    if (body && (!shown || shown.dataset.page === this.activePage())) this.scroll = body.scrollTop;
  }

  /** Which page an expanded dialog opens on, decided once `anyData` is known
   * and only while the dialog is actually open. */
  pickDefaultPage(anyData) {
    if (this.expanded && this.page === undefined) {
      this.page = anyData ? "plan" : "setup";
    }
  }

  /** The rebuild replaces the <dialog> element wholesale, so the font memo
   * must forget the old element's size or `scaleFont` will skip the write
   * and leave the fresh dialog's chrome at card size. */
  resetFontMemo() {
    this.fontPx = 0;
  }

  /** The dialog's markup: head, tabs, the legend when the plan page has
   * one, and `body` -- the page the host composed for `activePage()`. */
  html({ title, legend, body, pill }) {
    const page = this.activePage();
    const tab = (id, label) =>
      `<button type="button" class="dlg-tab${page === id ? " active" : ""}"
         data-page="${id}" role="tab"
         aria-selected="${page === id}">${label}</button>`;
    return `
      <dialog class="expanded" aria-label="${esc(title)}">
        <div class="dlg-head">
          <span class="title">${esc(title)}</span>${pill || ""}
          <div class="dlg-tabs" role="tablist">
            ${tab("plan", esc(L("header.tab_plan")))}
            ${tab("setup", esc(L("header.tab_setup")))}
            ${tab("savings", esc(L("header.tab_savings")))}
            ${tab("advisor", esc(L("header.tab_advisor")))}
            ${tab("health", esc(L("header.tab_health")))}
          </div>
          <button type="button" class="close" title="${esc(L("header.close"))}"
            aria-label="${esc(L("header.close"))}">${CLOSE_ICON}</button>
        </div>
        ${legend}
        <div class="dlg-body">
          ${body}
        </div>
      </dialog>
    `;
  }

  /** Bring the dialog element in `root` into line with `expanded`.
   *
   * `_render` rebuilds the shadow root wholesale, so on every data refresh the
   * open dialog is replaced by a fresh element that has to be shown again.
   * `attachBody(dlg)` wires whatever page is inside (the host's business),
   * before `showModal` because the setup page's picker takes focus when it
   * opens; `onPageChange()` is what a tab click asks the host to do once the
   * page and the scroll offset are reset.
   */
  sync(root, { attachBody, onPageChange }) {
    const dlg = root.querySelector("dialog");
    if (!dlg) return;

    dlg.addEventListener("click", this.onDialogClick);
    dlg.addEventListener("close", this.onDialogClose);
    dlg.addEventListener("cancel", this.onDialogClose);
    const closeBtn = dlg.querySelector(".close");
    if (closeBtn) closeBtn.addEventListener("click", this.onDialogClick);

    // Page tabs. Switching re-renders so the hidden page is genuinely gone
    // from the DOM, and the scroll offset is reset because carrying the plan
    // page's position into a differently sized setup page lands nowhere.
    for (const tab of dlg.querySelectorAll(".dlg-tab")) {
      tab.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const page = ev.currentTarget.dataset.page;
        if (page && page !== this.page) {
          this.page = page;
          this.scroll = 0;
          onPageChange();
        }
      });
    }

    attachBody(dlg);

    if (this.expanded && !dlg.open) {
      // showModal promotes the dialog to the top layer, which is what keeps it
      // clear of the dashboard's stacking contexts and any clipping ancestor.
      if (typeof dlg.showModal === "function") dlg.showModal();
      else dlg.setAttribute("open", "");
    }

    // Restore where the user was. Done after showModal, because a dialog that
    // is not yet in the top layer has no laid-out scroll height to set against.
    const body = dlg.querySelector(".dlg-body");
    if (body && this.scroll) body.scrollTop = this.scroll;
  }

  onDialogClick(ev) {
    const dlg = this.host.shadowRoot && this.host.shadowRoot.querySelector("dialog");
    if (!dlg) return;
    // A click on the dialog element itself is a click on the backdrop: the
    // content sits in child elements, so anything else has a deeper target.
    const onBackdrop = ev && ev.target === dlg;
    const onClose =
      ev &&
      ev.currentTarget &&
      ev.currentTarget.classList &&
      ev.currentTarget.classList.contains("close");
    if (onBackdrop || onClose) this.close();
  }

  onDialogClose() {
    // Fires for Escape and for close() alike, so this is the single place the
    // flag is cleared and the two cannot drift apart.
    this.expanded = false;
    // Reopening should start at the top rather than resuming a scroll position
    // from a session the user has already dismissed.
    this.scroll = 0;
    // The pan/zoom view dies with the session it belonged to (see
    // ViewWindow.onDialogClosed for why).
    this.host.view.onDialogClosed();
  }

  open() {
    if (this.expanded) return;
    this.expanded = true;
    this.host.renderForced();
  }

  close() {
    this.closeQuietly();
    this.host.renderForced();
  }

  /** Dismiss the dialog without re-rendering, for teardown paths. */
  closeQuietly() {
    const dlg = this.host.shadowRoot && this.host.shadowRoot.querySelector("dialog");
    this.expanded = false;
    if (dlg && dlg.open && typeof dlg.close === "function") {
      dlg.close(); // triggers onDialogClose, which is idempotent
    }
  }

  /** Size the dialog's own text from how wide the dialog actually is.
   *
   * The chart scales itself, because it is stretched from a fixed coordinate
   * system. The chrome around it -- header, legend, tooltip, what-if panel --
   * is ordinary HTML inheriting the card's font, so it stays at card size no
   * matter how large the dialog gets, which is what made it look cramped
   * beside a chart three times its size.
   *
   * Setting one font size on the dialog fixes all of it at once, because every
   * measurement in the chrome is expressed in `em`. This is done here rather
   * than with container query units because `container-type: inline-size`
   * applies inline-axis containment, and a dialog sized by its own contents
   * then has nothing to size itself from.
   */
  scaleFont() {
    const root = this.host.shadowRoot;
    if (!root || !this.expanded) return;
    const dlg = root.querySelector("dialog");
    if (!dlg || typeof dlg.getBoundingClientRect !== "function") return;
    const rect = dlg.getBoundingClientRect();
    const width = (rect && Number(rect.width)) || 0;
    if (!Number.isFinite(width) || width <= 0) return;

    // Clamped at both ends: a phone-width dialog has to stay legible, and a
    // very wide monitor must not turn the legend into a headline.
    const px = Math.min(
      DIALOG_FONT_PX_MAX,
      Math.max(DIALOG_FONT_PX_MIN, width * DIALOG_FONT_RATIO)
    );
    // Writing an unchanged value would dirty style on every pointer move.
    if (significantlyDifferent(px, this.fontPx)) {
      this.fontPx = px;
      dlg.style.fontSize = `${px.toFixed(2)}px`;
      if (typeof dlg.style.setProperty === "function") {
        dlg.style.setProperty("--hpo-type-scale", (px / DIALOG_FONT_PX_MIN).toFixed(4));
      }
    }
  }
}

// ---- ManualPlan -----------------------------------------------------------
// Today's hand-arranged slots: the draft the lanes edit (seeded from the
// published plan, kept while the user is part way through rearranging it),
// the bounds an edit may reach (the current step, the manual-plan window,
// the plan's end, the visible window), what the arrangement costs against
// the plan in force, and the apply / undo / back-to-automatic actions that
// reach `apply_manual_plan` and `clear_manual_plan`. Uses `host.plan`,
// `host.geomAt()` (the chart's window), `host.view.reset()`, `host.hass`,
// `host.shadowRoot` and `host.render()`. The lane editor (PR 5b) edits the
// draft through `set`. PR 5a of #136.
class ManualPlan {
  constructor(host) {
    this.host = host;
    // The draft: {dhw: [...runs], space: [...runs]}, or null until seeded.
    this.runs = null;
    // Whether the user has edited it since it was seeded.
    this.dirty = false;
  }

  /** A newly published plan replaces the slot draft, unless the user is part
   * way through rearranging it. Their edits have to survive a refresh -- but
   * an untouched draft must not survive one, or the lanes would keep showing
   * an arrangement the optimizer has already moved on from, the cost delta
   * would compare against a plan that no longer exists, and Apply would pin
   * something the user is not looking at. */
  onPlanRefresh() {
    if (!this.dirty) this.runs = null;
  }

  /** Replace one channel's runs with an edited arrangement. */
  set(channel, runs) {
    this.draft();
    this.runs[channel] = runs;
    this.dirty = true;
  }

  /** The arrangement being edited, seeded from the published plan.
   *
   * Held on the instance because a data refresh rebuilds the whole shadow
   * root; without this, an incoming plan update would throw away a drag the
   * user was halfway through.
   */
  draft() {
    if (!this.runs) {
      this.runs = {};
      for (const spec of this.laneSpecs()) {
        this.runs[spec.channel] = SlotModel.runsFrom(
          this.host.plan.forecastOf(spec.channel), spec.field, 0.05, PLAN_STEP_MS
        );
      }
      this.dirty = false;
    }
    return this.runs;
  }

  /** Discard local edits and follow the published plan again. */
  reset() {
    this.runs = null;
    this.dirty = false;
  }

  /** The editable channels, in the order they are drawn: no hot-water lane
   * on an install without hot water. */
  laneSpecs() {
    return [
      {
        channel: "dhw",
        label: L("slots.lane_dhw"),
        field: "dhw_power",
        color: "#e0544e",
      },
      {
        channel: "space",
        label: L("slots.lane_space"),
        field: "space_power",
        color: "#4a90e2",
      },
    ].filter((spec) => spec.channel !== "dhw" || !this.host.plan.hotWaterAbsent());
  }

  /** Whether the on-chart schedule editor is available. */
  enabled() {
    return !!this.host.config.what_if;
  }

  /** Earliest time a slot may be edited.
   *
   * The past cannot be rescheduled, and an override only ever applies from now
   * on, so editing has to stop at the current step boundary rather than at the
   * start of the horizon.
   */
  editFloor() {
    const start = this.host.geomAt() ? this.host.geomAt().windowStart : Date.now();
    return Math.max(start, SlotModel.snap(Date.now(), PLAN_STEP_MS));
  }

  /** The last instant a hand-arranged slot can reach.
   *
   * Three separate limits, and the smallest wins:
   *
   * 1. **The expiry this card would send if the user applied right now** --
   *    `now + MANUAL_PLAN_WINDOW_HOURS`, published by the integration rather
   *    than copied here so the two cannot drift. Deliberately *not* the expiry
   *    of the override currently in force: an override applied 15 hours ago
   *    expires in 5, but the user editing now is composing a new plan that will
   *    last the full window from this moment. Deriving the ceiling from the
   *    active override would shrink the editable window as the day wore on and
   *    stop the user extending their own plan.
   * 2. **The end of the plan.** Past it there is nothing to pin.
   * 3. **The visible window**, which pan and zoom can narrow. Without this a
   *    slot could be dragged out of the region the pointer can actually reach.
   *
   * Beyond the first of these, `manual_plan.channel_pins` frees every step at or
   * after the expiry, so a slot shown as pinned there would quietly do nothing.
   */
  editCeiling() {
    const p = this.ceilingParts();
    return Math.min(p.visibleEnd, p.applyEnd, p.planEnd);
  }

  /** The ceiling's three inputs, separately, so the lanes can say WHICH one
   * is in charge. When the visible window is the binding limit the user is
   * zoomed in, and an edit stopping there reads as an arbitrary rule unless
   * the card says so — a real user diagnosed it as "slots end at midnight".
   */
  ceilingParts() {
    const visibleEnd = this.host.geomAt() ? this.host.geomAt().windowEnd : Infinity;
    const windowHours = this.host.plan.attr(
      "manual_plan_window_hours",
      MANUAL_PLAN_WINDOW_FALLBACK_H
    );
    return {
      visibleEnd,
      applyEnd: Date.now() + windowHours * 3600 * 1000,
      planEnd: this.planEnd(),
    };
  }

  /** Whether the zoomed-in view, not the plan or the 20 h window, is what
   * currently stops editing. The one-second slack keeps float noise from
   * flickering the hint on an unzoomed card whose window ends at the plan.
   */
  viewLimitsEditing() {
    const p = this.ceilingParts();
    return p.visibleEnd < Math.min(p.applyEnd, p.planEnd) - 1000;
  }

  /** The last timestamp the published plan covers. */
  planEnd() {
    let end = -Infinity;
    for (const channel of ["space", "dhw"]) {
      const fc = this.host.plan.forecastOf(channel);
      if (!fc.length) continue;
      const t = Date.parse(fc[fc.length - 1].t);
      if (Number.isFinite(t)) end = Math.max(end, t + PLAN_STEP_MS);
    }
    return end === -Infinity ? Infinity : end;
  }

  bounds() {
    return [this.editFloor(), this.editCeiling()];
  }

  /** What the current arrangement would cost against the published plan.
   *
   * Both sides are priced over the same horizon at the same prices, so the
   * difference isolates the effect of moving the slots. It is an estimate:
   * the arrangement fixes when the pump runs, not how hard, and the optimizer
   * still chooses the power within each slot.
   */
  costDelta() {
    let planned = 0;
    let edited = 0;
    const runs = this.draft();
    for (const spec of this.laneSpecs()) {
      const forecast = this.host.plan.forecastOf(spec.channel);
      if (!forecast.length) continue;
      const power = SlotModel.typicalPower(forecast, spec.field);
      const base = SlotModel.runsFrom(
        forecast, spec.field, 0.05, PLAN_STEP_MS
      );
      planned += SlotModel.cost(base, forecast, power, PLAN_STEP_MS);
      edited += SlotModel.cost(
        runs[spec.channel] || [], forecast, power, PLAN_STEP_MS
      );
    }
    return { planned, edited, delta: edited - planned };
  }

  deltaHtml() {
    const { planned, edited, delta } = this.costDelta();
    if (!Number.isFinite(delta) || (!planned && !edited)) {
      return `<span class="wi-hint">${L("stats.no_plan_to_compare")}</span>`;
    }
    const cur = this.host.plan.currency();
    const cls = delta < -0.005 ? "cheaper" : delta > 0.005 ? "dearer" : "";
    const sign = delta > 0 ? "+" : "";
    const verdict = L(
      cls === "cheaper"
        ? "stats.cheaper"
        : cls === "dearer"
          ? "stats.dearer"
          : "stats.the_same"
    );
    const detailKey =
      cls === "cheaper" || cls === "dearer"
        ? "stats.delta_detail"
        : "stats.delta_detail_same";
    return `
      <span class="delta ${cls}">${sign}${delta.toFixed(2)}&nbsp;${esc(cur)}</span>
      <span class="wi-hint">${L(detailKey, {
        verdict,
        planned: planned.toFixed(2),
        edited: edited.toFixed(2),
        currency: esc(cur),
      })}</span>`;
  }

  updateDelta() {
    const root = this.host.shadowRoot;
    const box = root && root.querySelector(".wi-delta");
    if (box) box.innerHTML = this.deltaHtml();
  }

  /** How the override is going, in the user's terms.
   *
   * A pinned slot is not a guarantee: the optimizer releases pins that would
   * take the house below its comfort floor or the tank below its minimum. That
   * has to be said out loud, because the whole point of pinning is that the
   * user believes the plan they see is the plan that will run.
   */
  overrideHtml() {
    const info = this.host.plan.manualOverride();
    if (!info) return "";
    const until = info.expires_at ? new Date(info.expires_at) : null;
    const when =
      until && !Number.isNaN(until.getTime())
        ? L("slots.until_suffix", { expiry: fmtExpiry(until) })
        : "";
    const released =
      (info.released_space || []).length + (info.released_dhw || []).length;
    const note = released
      ? ` <span class="dearer">${esc(
          L(
            released === 1 ? "slots.released_one" : "slots.released_other",
            { n: released }
          )
        )}</span>`
      : "";
    return `<div class="wi-row wi-override" role="status">${L(
      "slots.pinned_status",
      { until: esc(when) }
    )}${note}</div>`;
  }

  /** Pin the current arrangement for the manual-plan window.
   *
   * Only the part of the horizon the window covers is sent: the past cannot
   * be rescheduled, and `build_override` refuses any slot starting beyond now
   * plus the window, so one run past it would fail the whole apply (#3636).
   * The ceiling is the window alone (`applyEnd`), not `editCeiling`, which
   * also carries the zoomed visible end; a run straddling it is sent whole,
   * since the backend frees every step past the expiry itself.
   */
  apply() {
    if (!this.host.hass || !this.host.hass.callService) return;
    const lo = this.editFloor();
    const hi = this.ceilingParts().applyEnd - APPLY_CLOCK_SKEW_MS;
    const runs = this.draft();
    const payload = {};
    for (const spec of this.laneSpecs()) {
      // Omitting a channel leaves it automatic; sending an empty list means
      // "off until the override expires". A channel whose plan sensor is
      // missing or has not published yet has an empty draft that means neither
      // of those things, so it must be left out rather than silently switched
      // off for the rest of the day.
      if (!this.host.plan.forecastOf(spec.channel).length) continue;
      payload[`${spec.channel}_slots`] = (runs[spec.channel] || [])
        .filter((r) => r.end > lo && r.start < hi)
        .map((r) => ({
          start: new Date(Math.max(r.start, lo)).toISOString(),
          end: new Date(r.end).toISOString(),
        }));
    }
    if (!Object.keys(payload).length) {
      this.slotResult(L("slots.no_plan_to_pin"), "dearer");
      return;
    }
    this.slotResult(L("slots.applying"));
    Promise.resolve(
      this.host.hass.callService(
        "heatpump_optimizer",
        "apply_manual_plan",
        payload,
        undefined,
        false,
        true
      )
    )
      .then((response) => {
        this.dirty = false;
        const applied = Object.values(
          (response && response.response && response.response.applied) || {}
        )[0];
        const until = applied && applied.expires_at
          ? new Date(applied.expires_at)
          : null;
        const when =
          until && !Number.isNaN(until.getTime())
            ? L("slots.until_suffix", { expiry: fmtExpiry(until) })
            : "";
        // Deliberately not a promise that these slots will run: the optimizer
        // releases a pin that would take the house or the tank below its
        // limits, and saying otherwise would be a lie the user acts on.
        this.slotResult(L("slots.pinned_result", { until: when }), "cheaper");
      })
      .catch((err) => {
        this.slotResult(
          L("errors.could_not_apply", { err: serviceFailureText(this.host.hass, err) }),
          "dearer"
        );
      });
  }

  clear() {
    if (!this.host.hass || !this.host.hass.callService) return;
    this.slotResult(L("slots.clearing"));
    Promise.resolve(
      this.host.hass.callService("heatpump_optimizer", "clear_manual_plan", {})
    )
      .then(() => {
        this.reset();
        this.slotResult(L("slots.back_to_auto_result"));
        this.host.render();
      })
      .catch((err) => {
        this.slotResult(
          L("errors.could_not_clear", { err: serviceFailureText(this.host.hass, err) }),
          "dearer"
        );
      });
  }

  /** Wire the buttons that act on today's hand-arranged slots, and the
   * zoom-limit hint's show-the-whole-plan button that sits among them. */
  attach(root) {
    const viewReset = root.querySelector(".wi-viewreset");
    if (viewReset) viewReset.addEventListener("click", () => this.host.view.reset());
    const pin = root.querySelector(".wi-pin");
    if (pin) {
      pin.addEventListener("click", (ev) => {
        stop(ev);
        this.apply();
      });
    }
    const revert = root.querySelector(".wi-revert");
    if (revert) {
      revert.addEventListener("click", (ev) => {
        stop(ev);
        this.reset();
        this.host.render();
      });
    }
    const auto = root.querySelector(".wi-auto");
    if (auto) {
      auto.addEventListener("click", (ev) => {
        stop(ev);
        this.clear();
      });
    }
  }

  slotResult(message, cls) {
    const box = this.host.shadowRoot && this.host.shadowRoot.querySelector(".wi-pin-result");
    if (box) box.innerHTML = `<span class="${cls || ""}">${esc(message)}</span>`;
  }

  /** "Today's slots": the what-if panel's first section. The hint carries
   * the manual-plan window, the zoom-limit line appears when the view is
   * what stops editing, then the override banner, the running cost delta,
   * the apply / undo / back-to-automatic buttons and the result line. The
   * markup is the host's what-if template's, verbatim; the host places it
   * with the same indentation it always had. */
  sectionHtml(windowHours) {
    return `<div class="wi-section">
          <div class="wi-group-title">${esc(L("whatif.todays_slots"))}</div>
          <div class="wi-hint">
            ${L("whatif.slots_hint", { hours: windowHours })}
          </div>
          ${
            this.viewLimitsEditing()
              ? `<div class="wi-viewlimit">${L("whatif.zoom_limit_hint", {
                  button:
                    `<button type="button" class="wi-viewreset">` +
                    `${esc(L("whatif.show_whole_plan_button"))}</button>`,
                })}</div>`
              : ""
          }
          ${this.overrideHtml()}
          <div class="wi-row wi-delta">${this.deltaHtml()}</div>
          <div class="wi-row wi-actions">
            <button type="button" class="wi-pin">${esc(
              L("whatif.apply_plan")
            )}</button>
            <button type="button" class="wi-revert">${esc(
              L("whatif.undo_changes")
            )}</button>
            ${
              this.host.plan.manualOverride()
                ? `<button type="button" class="wi-auto">${esc(
                    L("whatif.back_to_auto")
                  )}</button>`
                : ""
            }
          </div>
          <div class="wi-pin-result" role="status"></div>
        </div>`;
  }
}

// ---- LaneEditor -----------------------------------------------------------
// The editable lanes drawn along the bottom of the chart: the lane and slot
// markup the chart's overlay asks for, the drag that moves or resizes a
// slot (with the edge auto-pan that carries a zoomed view along), the slot
// menu -- with the Escape listener it parks on the document, which
// `teardown` must remove because a rebuild destroys the menu but not the
// listener -- the keyboard form of all of it, and where focus goes after a
// render destroyed the element that had it. Edits go to `host.manual`;
// gestures read `host.geom` and `host.view`; a drag redraws through
// `host.render()`. PR 5b of #136. The gesture closures inside `attach` are
// as they were: promoting them to methods is a later cleanup, not a move.

/** A lane's label on its own opaque plate, as SVG (R4-D4-01, #935).
 *
 * A lane label used to be painted straight over its lane's slot blocks and
 * whatever series bar the plot drew through the strip, and took its
 * contrast from whatever happened to be behind it -- 1.01:1 where the wood
 * lane's own brown ran under the word "Wood", against AA's 4.5:1. No text
 * colour fixes that: the backdrop has to change. The plate is a rounded
 * rect of the card's own background, so the pixels under the glyphs are the
 * ones `--secondary-text-color` was measured against (4.8:1 on HA's light
 * card, 6.1:1 on its dark one), and it is `pointer-events="none"` so the
 * label's strip stays a drag surface. Width is the card's own per-em
 * estimate with margin, because the label is laid out before any glyph
 * exists to measure; height is the full ascent-plus-descent of the font
 * around the label's baseline -- where the 8 px floor has lifted the label
 * to nearly the band's own height that pokes a rounding into the lane gap
 * above, which is empty by construction and cheaper than clipping the
 * backing off the tops of the letters.
 */
function laneLabelMarkup(label, laneX, y, laneH, font) {
  const pad = font * 0.7;
  const width = Math.max(font, label.length * font * 0.62 + pad);
  const baseline = y + laneH - 4 * (laneH / LANE_H);
  return (
    `<rect class="lane-label-plate" pointer-events="none" x="${laneX + 2}" y="${baseline - 0.8 * font}" width="${width}"` +
    ` height="${1.05 * font}" rx="1.5" fill="var(--card-background-color,#fff)"/>` +
    `<text class="lane-label" x="${laneX + 4}" y="${baseline}" font-size="${font}"` +
    ` fill="var(--secondary-text-color,#888)">${esc(label)}</text>`
  );
}

/** The strip's top edge: `renderChart` decides where the strip sits -- inside
 * the plot, or in its own band below the axis when the pixel floor needs more
 * room than the plot can spare -- and a redraw must land in the same place,
 * so both the lanes and their labels read it off the recorded geometry. */
function laneStripTop(geom, lanes) {
  const { plotB, laneH = LANE_H, laneGap = LANE_GAP, laneInset = LANE_BOTTOM_INSET } =
    geom || {};
  if (!geom) return 0;
  return geom.laneTop === undefined
    ? plotB - laneInset - lanes * (laneH + laneGap)
    : geom.laneTop;
}

class LaneEditor {
  constructor(host) {
    this.host = host;
    // A slot drag in progress, the edge auto-pan interval it may run, and
    // the move/up handlers it parked on `window` for the duration.
    this.drag = null;
    this.dragPan = null;
    this.gesture = null;
    // The open slot menu, where it was opened from, and the Escape listener
    // it parked on the document.
    this.menu = null;
    this.menuOrigin = null;
    this.menuEscape = null;
    this.menuEscapeTarget = null;
  }

  /** Everything this editor attached OUTSIDE the card's shadow root: the
   * menu's document-level Escape listener. Called before every rebuild and
   * when the card leaves the document. */
  teardown() {
    this.closeMenu();
  }

  /** End the edge auto-pan, if it is running. */
  stopAutoPan() {
    if (this.dragPan) {
      clearInterval(this.dragPan);
      this.dragPan = null;
    }
  }

  /** Nothing of this editor may outlive the card (#137): the auto-pan
   * interval would keep rendering into a detached shadow root every 90 ms,
   * and a drag in flight parked its move/up handlers on `window`. The drag
   * is abandoned, not finished: finishing it would render, and open a
   * menu, on a card that is gone. */
  disconnect() {
    this.stopAutoPan();
    if (this.gesture && typeof window !== "undefined") {
      window.removeEventListener("pointermove", this.gesture.move);
      window.removeEventListener("pointerup", this.gesture.up);
      window.removeEventListener("pointercancel", this.gesture.up);
    }
    this.gesture = null;
    this.drag = null;
    this.teardown();
  }

  /** The lanes, their slots and the grab handles, as SVG.
   *
   * Rebuilt from the recorded geometry rather than from the chart's locals, so
   * a drag can redraw the lanes alone without re-rendering the whole card.
   */
  laneGroupInner(geom) {
    if (!geom) return "";
    const {
      windowStart, windowEnd, plotL, plotW, plotR, plotB, font,
      laneH = LANE_H, laneGap = LANE_GAP, laneInset = LANE_BOTTOM_INSET,
      // D4-02 (#257): the compact tile draws the schedule but does not offer
      // to edit it -- a tap there opens the dialog, and a 2.7 px slot
      // carrying a tabindex was an operable control nobody could operate.
      // Only the expanded chart's lanes and slots are targets, and only
      // there does a slot get a hit rect wider than its ink.
      interactive = true, minTargetX = 0,
    } = geom;
    const span = windowEnd - windowStart || 1;
    const scaleX = (t) => plotL + ((t - windowStart) / span) * plotW;
    const runs = this.host.manual.draft();
    const [lo, hi] = this.host.manual.bounds();
    const specs = this.host.manual.laneSpecs();
    const out = [];
    const clampX = (t) => Math.max(plotL, Math.min(plotR, scaleX(t)));
    // Where the strip sits. `renderChart` decides -- inside the plot, or in
    // its own band below the axis when the pixel floor needs more room than
    // the plot can spare -- and a redraw during a drag must land in the same
    // place, so it comes off the recorded geometry.
    const laneTop =
      geom.laneTop === undefined
        ? plotB - laneInset - specs.length * (laneH + laneGap)
        : geom.laneTop;

    specs.forEach((spec, row) => {
      const y = laneTop + row * (laneH + laneGap);
      // The track, so an empty lane is still an obvious drop target. Also a
      // tab stop: Enter on it opens the same add-slot menu a right-click
      // does, which is the whole editor without a pointer.
      const laneKbd = interactive
        ? ` data-channel="${spec.channel}" tabindex="0" role="button" aria-label="${esc(
            L("slots.lane_aria", { lane: spec.label })
          )}"`
        : ' pointer-events="none"';
      out.push(
        `<rect class="lane"${laneKbd} x="${plotL}" y="${y}" width="${
          plotR - plotL
        }" height="${laneH}" rx="2" fill="var(--secondary-text-color,#888)" fill-opacity="0.07"/>`
      );
      // The parts of the lane that cannot be changed: what has already run,
      // and what lies beyond the point where the override expires.
      const floorX = clampX(lo);
      if (floorX > plotL) {
        out.push(
          `<rect class="lane-past" x="${plotL}" y="${y}" width="${
            floorX - plotL
          }" height="${laneH}" fill="var(--secondary-text-color,#888)" fill-opacity="0.12"/>`
        );
      }
      // What the pump actually ran before the editable window, drawn in
      // the lane the way the plan's own slots are (tvofi, 2026-09-26: the
      // past should look like the plan): heat_pump_action's mode runs,
      // hot_water in the hot water lane, every other heating mode in the
      // heating lane. Locked-looking, and never a target: the past is not
      // editable.
      const hist = this.host.histSource;
      for (const run of hist && hist.overlays() ? hist.actionRuns() : []) {
        if (!ACTION_HEATING_MODES.has(run.mode)) continue;
        if ((run.mode === "hot_water") !== (spec.channel === "dhw")) continue;
        const stop = Math.min(run.end, lo);
        if (stop <= windowStart || run.start >= Math.min(windowEnd, stop)) continue;
        const x1 = clampX(run.start);
        out.push(
          `<rect class="slot-past" pointer-events="none" x="${x1}" y="${y}" width="${Math.max(
            1, clampX(stop) - x1
          )}" height="${laneH}" rx="2" fill="${spec.color}" fill-opacity="0.35"/>`
        );
      }
      const ceilX = clampX(hi);
      if (ceilX < plotR) {
        out.push(
          `<rect class="lane-past" x="${ceilX}" y="${y}" width="${
            plotR - ceilX
          }" height="${laneH}" fill="var(--secondary-text-color,#888)" fill-opacity="0.12"/>`
        );
      }
      // The lane runs out at the zoomed window, not at any rule of the
      // plan's: mark it, or the invisible remainder reads as a hard limit.
      if (this.host.manual.viewLimitsEditing()) {
        out.push(
          `<text class="lane-more" x="${plotR - 3}" y="${
            y + laneH - 3 * (laneH / LANE_H)
          }" font-size="${font}" text-anchor="end" fill="var(--primary-text-color,#212121)">»</text>`
        );
      }

      // The drawn extents of this lane's runs, so a widened hit target can be
      // stopped at its neighbour rather than swallowing it (below).
      const drawn = (runs[spec.channel] || []).map((run) => ({
        run,
        x1: clampX(run.start),
        x2: clampX(run.end),
        shown: !(run.end <= windowStart || run.start >= windowEnd),
      }));

      const targets = slotHitGroups(drawn, plotL, plotR, minTargetX, (d) =>
        interactive && !(d.run.end <= lo || d.run.start >= hi));
      const targetOf = new Map(targets.map((t) => [t.members[0], t]));

      drawn.forEach((d, index) => {
        // Zooming can put a run wholly outside the window. Clamping alone would
        // collapse it onto the edge and leave a one-pixel sliver pretending to
        // be a slot, so drop it instead. `index` still refers to its place in
        // the full array, which is what hit-testing and editing use.
        if (!d.shown) return;
        const { run, x1, x2 } = d;
        const w = Math.max(1, x2 - x1);
        const locked = run.end <= lo || run.start >= hi;
        // The drawn slot is ink: it says WHEN the pump runs, so its width is
        // the run's real duration and nothing may round it up. What a pointer
        // or a Tab lands on is the separate `.slot-hit` rect below.
        out.push(
          `<rect class="slot${locked ? " locked" : ""}" pointer-events="none" x="${x1}" y="${y}" width="${w}" height="${laneH}" rx="2" fill="${
            spec.color
          }" fill-opacity="${locked ? 0.35 : 0.85}"/>`
        );
        if (locked || !interactive) return;
        // D4-02 (#257): a 15-minute slot on a 24-hour axis is 2.7 px of ink
        // and was its own hit target -- below every target-size minimum
        // there is. The target is therefore grown to `minTargetX` around the
        // ink, within the lane's partition of empty space, and shared where
        // that space is under the floor (`slotHitGroups`). A shared target is
        // emitted at its first member, so every member's handles lie above it.
        const target = targetOf.get(index);
        if (target) {
          const { left, right, members } = target;
          const hitW = Math.max(1, right - left);
          const label = members.length > 1
            ? L("slots.group_aria", {
                lane: spec.label,
                times: members.map((m) => {
                  const r = drawn[m].run;
                  return `${whyClock(r.start)}–${whyClock(r.end)}`;
                }).join(", "),
              })
            : L("slots.slot_aria", {
                lane: spec.label,
                start: whyClock(run.start),
                end: whyClock(run.end),
              });
          const shared = members.length > 1 ? ` data-members="${members.join(" ")}"` : "";
          out.push(
            `<rect class="slot-hit" data-channel="${spec.channel}" data-index="${index}"${shared} tabindex="0" role="button" aria-label="${esc(
              label
            )}" x="${left}" y="${y}" width="${hitW}" height="${laneH}" rx="2" fill="#fff" fill-opacity="0.001"/>`
          );
        }
        // Explicit edge handles: without them a narrow slot is impossible to
        // resize, because the whole rect reads as "move". They stay on the
        // INK's edges, so the margin a widened target adds around a narrow
        // slot is move area rather than more resize area.
        const grab = _coarsePointer() ? LANE_EDGE_GRAB_COARSE : LANE_EDGE_GRAB;
        for (const edge of ["start", "end"]) {
          const ex = edge === "start" ? x1 : x2 - grab;
          out.push(
            `<rect class="slot-handle" data-channel="${spec.channel}" data-index="${index}" data-edge="${edge}" x="${ex}" y="${y}" width="${grab}" height="${laneH}" fill="#fff" fill-opacity="0.001"/>`
          );
        }
      });
    });
    if (this.host.plan.showWoodLane()) {
      const y = laneTop + specs.length * (laneH + laneGap);
      const label = L("slots.lane_wood");
      out.push(
        `<rect class="lane" data-channel="wood" pointer-events="none" x="${plotL}" y="${y}" width="${
          plotR - plotL
        }" height="${laneH}" rx="2" fill="var(--secondary-text-color,#888)" fill-opacity="0.07"/>`
      );
      for (const run of this.woodRuns()) {
        if (run.end <= windowStart || run.start >= windowEnd) continue;
        const x1 = clampX(run.start);
        const x2 = clampX(run.end);
        out.push(
          `<rect class="slot" pointer-events="none" x="${x1}" y="${y}" width="${Math.max(
            1,
            x2 - x1
          )}" height="${laneH}" rx="2" fill="${WOOD_LANE_COLOR}" fill-opacity="${
            run.source === "whatif" ? 0.55 : 0.85
          }"/>`
        );
      }
    }
    return out.join("");
  }

  /** The lane labels on their plates, as SVG -- the strip's own top layer
   * (R4-D4-01, #935).
   *
   * `renderChart` paints the series AFTER the lanes' group, so anything the
   * lanes draw -- the labels included, before this existed -- ends up under
   * the bars wherever the strip sits inside the plot. The labels are
   * therefore emitted into their own `<g class="lane-labels">` that the
   * chart places after the series: the label names the lane a user is about
   * to drag on, and the plate under it, not the bar behind it, is what its
   * colour is measured against. Redraws go through `refreshLanes`, which
   * rebuilds this group from the same recorded geometry as the lanes'.
   */
  laneLabelGroupInner(geom) {
    if (!geom) return "";
    const { plotL, font, laneH = LANE_H, laneGap = LANE_GAP, laneLabelFont = font * 0.8 } =
      geom;
    const specs = this.host.manual.laneSpecs();
    const out = [];
    const laneTop = laneStripTop(geom, specs.length);
    specs.forEach((spec, row) => {
      out.push(
        laneLabelMarkup(
          spec.label,
          plotL,
          laneTop + row * (laneH + laneGap),
          laneH,
          laneLabelFont
        )
      );
    });
    if (this.host.plan.showWoodLane()) {
      const label = L("slots.lane_wood");
      out.push(
        laneLabelMarkup(
          label,
          plotL,
          laneTop + specs.length * (laneH + laneGap),
          laneH,
          laneLabelFont
        )
      );
    }
    return out.join("");
  }

  woodRuns() {
    const out = [];
    const add = (slots, source) => {
      for (const s of slots || []) {
        const start = Date.parse(s.start);
        const end = Date.parse(s.end);
        if (Number.isFinite(start) && Number.isFinite(end) && end > start) {
          out.push({ start, end, source });
        }
      }
    };
    const f = this.host.plan.woodFuel();
    add(f && f.slots, "detected");
    const draft = this.host.whatIf && this.host.whatIf.values;
    add(draft && draft.woodSlots, "whatif");
    return out;
  }

  /** Redraw only what a drag changes.
   *
   * A full re-render on every pointer move would rebuild the shadow root
   * dozens of times a second and lose the drag with it.
   */
  refreshLanes() {
    const root = this.host.shadowRoot;
    if (!root) return;
    // Each chart copy's lanes, in that copy's own geometry: the inline
    // chart's font floor and margins are not the dialog's (#138). The
    // labels ride in their own group above the series and are refreshed
    // with the same geometry (#935).
    chartSvgs(root).forEach((svg, index) => {
      const geom = this.host.geomAt(index);
      const group = svg.querySelector(".lanes");
      if (geom && group) group.innerHTML = this.laneGroupInner(geom);
      const labels = svg.querySelector(".lane-labels");
      if (geom && labels) labels.innerHTML = this.laneLabelGroupInner(geom);
    });
    this.host.manual.updateDelta();
  }

  /** An edit: replace one channel's runs in the draft and redraw only
   * what a drag changes. */
  commitRuns(channel, runs) {
    this.host.manual.set(channel, runs);
    this.refreshLanes();
  }

  /** The right-click menu for a lane.
   *
   * Rendered as plain HTML positioned over the card rather than as SVG, so it
   * is not clipped by the chart and inherits the dialog's font.
   *
   * `members` are the runs the pressed target routes to (`targetMembers`):
   * a press in a grown target's margin is off its ink, so the time alone
   * would offer Add. A shared target lists one remove row per member;
   * `null` (the lane) asks what is at `at`.
   */
  openMenu(channel, at, clientX, clientY, svg, focusMenu, members = null) {
    const root = this.host.shadowRoot;
    if (!root) return;
    this.closeMenu();
    const runs = this.host.manual.draft()[channel] || [];
    const index = members ? members[0] : SlotModel.indexAt(runs, at);
    const [lo] = this.host.manual.bounds();
    const editable = index >= 0 && !!runs[index] && runs[index].end > lo;

    // Anchored to the chart it was opened from: when the card is expanded
    // there are two, and the menu must not land on the wrong one.
    const host = wrapOf(svg, this.host.shadowRoot);
    if (!host) return;
    const rect = host.getBoundingClientRect
      ? host.getBoundingClientRect()
      : { left: 0, top: 0, width: 0, height: 0 };
    const menu = document.createElement("div");
    menu.className = "slot-menu";
    // Whole sentences per channel rather than an interpolated noun: gendered
    // articles and compound nouns make "Remove this {channel} slot" untranslatable.
    const dhw = channel === "dhw";
    const rows = members && members.length > 1
      ? members.filter((m) => runs[m] && runs[m].end > lo)
      : [];
    menu.innerHTML = rows.length
      ? rows.map((m) => `<button type="button" data-act="remove" data-index="${m}">${esc(
          L(dhw ? "menu.remove_slot_at_dhw" : "menu.remove_slot_at_space", {
            start: whyClock(runs[m].start),
            end: whyClock(runs[m].end),
          })
        )}</button>`).join("")
      : editable
      ? `<button type="button" data-act="remove">${esc(
          L(dhw ? "menu.remove_slot_dhw" : "menu.remove_slot_space")
        )}</button>`
      : `<button type="button" data-act="add">${esc(
          L(dhw ? "menu.add_slot_dhw" : "menu.add_slot_space")
        )}</button>`;

    const svgIndex = chartSvgs(this.host.shadowRoot).indexOf(svg);
    menu.addEventListener("click", (ev) => {
      const picked = (ev.target || {}).dataset || {};
      const act = picked.act;
      stop(ev);
      if (act === "add") {
        this.commitRuns(
          channel,
          SlotModel.add(runs, at, PLAN_STEP_MS, this.host.manual.bounds())
        );
      } else if (act === "remove") {
        const which = picked.index === undefined ? index : Number(picked.index);
        this.commitRuns(channel, SlotModel.remove(runs, which));
      }
      this.closeMenu();
      this.host.render();
      // The render just destroyed the element that had focus (the menu's
      // button, or the slot). Falling to document.body strands a keyboard
      // user; the lane the action happened in is the logical successor —
      // the acted-on slot itself no longer exists (removed) or has a new
      // index (added).
      this.restoreFocus(channel, null, svgIndex);
    });
    // Escape dismisses the menu whichever way it was opened. The menu's own
    // listener covers the keyboard-opened case, where its button holds
    // focus; a MOUSE-opened menu leaves focus on the chart, so Escape must
    // also be caught at the document (registered below, removed on close).
    const onEscape = (ev) => {
      if (ev.key !== "Escape") return;
      stop(ev);
      const origin = this.menuOrigin;
      this.closeMenu();
      // Nothing re-rendered, but a keyboard-opened menu moved focus into
      // its button, which is now gone: send it back where the menu came
      // from.
      if (origin) {
        this.restoreFocus(origin.channel, origin.index, origin.svgIndex);
      }
    };
    menu.addEventListener("keydown", onEscape);
    host.appendChild(menu);
    // Clamped to the chart it is anchored to, both edges (D4-s1-02): opened
    // near the right edge or the bottom of a short chart, the menu placed at
    // the raw tap point spilled past its own chart and the viewport.
    // `offsetWidth`/`offsetHeight` are 0 before layout and absent in the
    // test DOM, hence the fallback this menu was originally sized for (one
    // single-line button).
    const menuW = menu.offsetWidth || 180;
    const menuH = menu.offsetHeight || 40;
    const maxLeft = Math.max(0, (rect.width || menuW) - menuW);
    const maxTop = Math.max(0, (rect.height || menuH) - menuH);
    const rawLeft = clientX - (rect.left || 0);
    const rawTop = clientY - (rect.top || 0);
    menu.style.left = `${Math.min(Math.max(0, rawLeft), maxLeft)}px`;
    menu.style.top = `${Math.min(Math.max(0, rawTop), maxTop)}px`;
    this.menu = menu;
    this.menuOrigin = { channel, index: editable ? index : null, svgIndex };
    const escTarget = this.globalKeyTarget();
    if (escTarget) {
      this.menuEscape = onEscape;
      this.menuEscapeTarget = escTarget;
      escTarget.addEventListener("keydown", onEscape);
    }
    if (focusMenu) {
      const btn = menu.querySelector("button");
      if (btn && typeof btn.focus === "function") btn.focus();
    }
  }

  closeMenu() {
    const menu = this.menu;
    if (menu && menu.parentNode && menu.parentNode.removeChild) {
      menu.parentNode.removeChild(menu);
    }
    this.menu = null;
    this.menuOrigin = null;
    if (this.menuEscapeTarget && this.menuEscape) {
      this.menuEscapeTarget.removeEventListener("keydown", this.menuEscape);
    }
    this.menuEscape = null;
    this.menuEscapeTarget = null;
  }

  /** Where a while-the-menu-is-open key listener can live: keydown events
   * are composed, so they bubble out of the shadow root to the document. */
  globalKeyTarget() {
    if (typeof document !== "undefined" && document.addEventListener) {
      return document;
    }
    if (typeof window !== "undefined" && window.addEventListener) {
      return window;
    }
    return null;
  }

  /** Put keyboard focus back near a slot action after the DOM it happened
   * in was rebuilt (or its menu closed): the same slot re-located by its
   * channel and index in the fresh chart, else that channel's lane, else
   * the chart svg itself — never document.body.
   */
  restoreFocus(channel, index, svgIndex) {
    const svgs = chartSvgs(this.host.shadowRoot);
    const svg = svgs[svgIndex] || svgs[svgs.length - 1];
    if (!svg) return;
    const focus = (el) =>
      !!(el && typeof el.focus === "function" && (el.focus(), true));
    if (index !== null && index !== undefined && index >= 0) {
      // `.slot-hit`, not `.slot`: the drawn slot is ink, and the target that
      // takes focus is the one sized to be operable (D4-02).
      for (const slot of svg.querySelectorAll(".slot-hit")) {
        const d = slot.dataset || {};
        if (d.channel === channel && targetMembers(d).includes(Number(index))) {
          if (focus(slot)) return;
        }
      }
    }
    for (const lane of svg.querySelectorAll(".lane")) {
      if ((lane.dataset || {}).channel === channel) {
        if (focus(lane)) return;
      }
    }
    focus(svg);
  }

  /** Drag to move a slot, drag its edge to resize, right-click to add or
   * remove. Wired by delegation on the svg, because the chart markup is
   * rebuilt wholesale on every refresh and per-rect listeners would not
   * survive it.
   */
  attach(root) {
    if (!this.host.manual.enabled()) return;
    const svgs = chartSvgs(root);
    if (!svgs.length) return;

    const onDown = (svg, ev) => {
      const target = ev.target || {};
      const data = target.dataset || {};
      if (!data.channel) return;
      const at = timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg));
      if (at === null) return;
      const channel = data.channel;
      const runs = this.host.manual.draft()[channel] || [];
      const members = targetMembers(data);
      // A drag on a shared target takes the member whose ink is nearest.
      const off = (m) => (runs[m] ? Math.max(0, runs[m].start - at, at - runs[m].end) : Infinity);
      let index = members ? members.reduce((a, m) => (off(m) < off(a) ? m : a)) : -1;
      if (index < 0) index = SlotModel.indexAt(runs, at);
      // No slot under the press: not draggable, but a press RELEASED here
      // without movement must still open the add-slot menu — on touch it
      // is the only way to reach it. menuOnly presses ignore movement.
      let menuOnly = index < 0;
      if (!menuOnly) {
        // A slot outside the editable range -- already run, or beyond the
        // point where the override expires -- must not be draggable.
        const [lo, hi] = this.host.manual.bounds();
        const run = runs[index];
        if (run && (run.end <= lo || run.start >= hi)) menuOnly = true;
      }

      this.drag = {
        channel,
        index,
        members,
        menuOnly,
        edge: data.edge || null,
        from: at,
        svgIndex: svgs.indexOf(svg),
        lastClientX: ev.clientX,
        lastClientY: ev.clientY,
        // Edits apply to the arrangement as it was when the drag began, so a
        // slow drag does not compound its own deltas.
        original: runs.map((r) => ({ ...r })),
      };
      // The svg-bound listeners below serve the common case, but an auto-pan
      // re-render replaces the svg mid-gesture and its listeners with it, so
      // the gesture's continuation also lives on `window` for the duration —
      // the same survival trick the chart's pan drag uses. Both firing for
      // one event is harmless: the second apply lands on identical state.
      const winMove = (e) => {
        const d = this.drag;
        if (!d) return;
        d.lastClientX = e.clientX;
        const cur = svgAt(d.svgIndex);
        if (cur) applyDragAt(cur, e.clientX);
        maybeAutoPan(d.svgIndex, e.clientX);
      };
      const winUp = () => {
        window.removeEventListener("pointermove", winMove);
        window.removeEventListener("pointerup", winUp);
        window.removeEventListener("pointercancel", winUp);
        this.gesture = null;
        stopAutoPan();
        onUp();
      };
      window.addEventListener("pointermove", winMove);
      window.addEventListener("pointerup", winUp);
      window.addEventListener("pointercancel", winUp);
      // Remembered so `disconnect` can take them off again (#137).
      this.gesture = { move: winMove, up: winUp };
      stop(ev);
      if (ev.preventDefault) ev.preventDefault();
    };

    const svgAt = (index) => {
      // Auto-pan re-renders, replacing the svg the gesture started on; the
      // chart at the same position in the fresh shadow root is its heir.
      const current = chartSvgs(this.host.shadowRoot || root);
      return current[index] || current[current.length - 1] || null;
    };

    const applyDragAt = (svg, clientX) => {
      const drag = this.drag;
      if (!drag || drag.menuOnly) return;
      const at = timeAtClientX(svg, clientX, geomOfChart(this.host, svg));
      if (at === null) return;
      drag.moved = true;
      const delta = at - drag.from;
      const bounds = this.host.manual.bounds();
      const next = drag.edge
        ? SlotModel.resize(
            drag.original, drag.index, drag.edge, delta, PLAN_STEP_MS, bounds
          )
        : SlotModel.move(
            drag.original, drag.index, delta, PLAN_STEP_MS, bounds
          );
      this.commitRuns(drag.channel, next);
    };

    const onMove = (svg, ev) => {
      if (this.drag) this.drag.lastClientX = ev.clientX;
      applyDragAt(svg, ev.clientX);
    };

    const stopAutoPan = () => this.stopAutoPan();

    // Holding a dragged slot against the plot's edge pans the view under it.
    // Without this, a zoomed-in view is a wall: the edit ceiling clamps to
    // the visible window (a slot must not land where the pointer cannot
    // reach), so a user who zoomed — often accidentally, by pinch or
    // ctrl-wheel — finds editing "stops" at an arbitrary-looking time.
    const maybeAutoPan = (index, clientX) => {
      if (!this.drag || this.drag.menuOnly || !this.host.view.adjustable()) {
        stopAutoPan();
        return;
      }
      const svg = svgAt(index);
      const rect =
        svg && svg.getBoundingClientRect ? svg.getBoundingClientRect() : null;
      if (!rect || !rect.width) {
        stopAutoPan();
        return;
      }
      const dir =
        clientX > rect.left + rect.width - AUTOPAN_MARGIN_PX
          ? 1
          : clientX < rect.left + AUTOPAN_MARGIN_PX
            ? -1
            : 0;
      if (!dir) {
        stopAutoPan();
        return;
      }
      if (this.dragPan) return;
      this.dragPan = setInterval(() => {
        const drag = this.drag;
        const lim = this.host.view.limits;
        if (!drag || !lim) {
          stopAutoPan();
          return;
        }
        const cur = this.host.view.current();
        const step = dir * Math.max(PLAN_STEP_MS, cur.span * 0.04);
        const maxStart = Math.max(lim.floor, lim.rightBound - cur.span);
        const start = clampNum(cur.start + step, lim.floor, maxStart);
        if (start === cur.start) {
          stopAutoPan();
          return;
        }
        this.host.view.setStart(start);
        // A full render: the gesture survives it because move/up also live
        // on `window` (registered per drag below), exactly as the pan
        // gesture does and for the same reason.
        this.host.render();
        const fresh = svgAt(drag.svgIndex);
        if (fresh && drag.lastClientX !== undefined) {
          applyDragAt(fresh, drag.lastClientX);
        }
      }, AUTOPAN_INTERVAL_MS);
    };

    const onUp = () => {
      if (!this.drag) return;
      const drag = this.drag;
      // The browser synthesises a click after pointerup — preventDefault on
      // pointerdown suppresses compatibility mouse events but not click — and
      // on the inline chart that click bubbles to ha-card and pops the
      // expanded dialog open at the end of every drag. Same one-shot
      // suppression the pan gesture uses; a drag ending off-svg spends it on
      // nothing, which the pan path already accepts.
      if (drag.moved) this.host.suppressNextClick();
      this.drag = null;
      this.host.render();
      // A press released without movement is a tap: open the slot menu the
      // desktop reaches by right-click. iOS Safari never synthesises
      // contextmenu (no long-press equivalent), so before this a touch
      // user could not add or remove a slot at all. Desktop gains the
      // same affordance — a menu on plain click is more discoverable than
      // one hidden behind the right button. After _render so the menu
      // attaches to the fresh shadow root, and suppressClick still spends
      // the synthetic click before it can pop the dialog.
      if (
        !drag.moved &&
        drag.lastClientX !== undefined &&
        drag.lastClientY !== undefined
      ) {
        this.host.suppressNextClick();
        const fresh = svgAt(drag.svgIndex);
        if (fresh) {
          const at = timeAtClientX(fresh, drag.lastClientX, geomOfChart(this.host, fresh));
          if (at !== null) {
            this.openMenu(
              drag.channel, at, drag.lastClientX, drag.lastClientY, fresh,
              false, drag.members
            );
          }
        }
      }
    };

    const onContext = (svg, ev) => {
      const data = (ev.target || {}).dataset || {};
      if (!data.channel) return;
      const at = timeAtClientX(svg, ev.clientX, geomOfChart(this.host, svg));
      if (at === null) return;
      if (ev.preventDefault) ev.preventDefault();
      stop(ev);
      this.openMenu(
        data.channel, at, ev.clientX, ev.clientY, svg, false, targetMembers(data)
      );
    };

    // The keyboard equivalent of the pointer gestures, delegated on the svg
    // like everything else here (the rects are rebuilt on every refresh).
    // Enter/Space on a focused slot or lane opens the same menu a
    // right-click does; Delete removes the focused slot outright, or on a
    // shared target, where which slot is meant is not known, opens that
    // menu. Dragging has no keyboard form — the menu's add/remove covers the
    // same edits, just in more steps.
    const onKeydown = (svg, ev) => {
      const data = (ev.target || {}).dataset || {};
      if (!data.channel) return;
      const key = ev.key;
      const wantsMenu =
        key === "Enter" || key === " " || key === "ContextMenu";
      const wantsRemove = key === "Delete" || key === "Backspace";
      if (!wantsMenu && !wantsRemove) return;
      const geom = geomOfChart(this.host, svg);
      if (!geom) return;
      if (ev.preventDefault) ev.preventDefault();
      stop(ev);

      const channel = data.channel;
      const runs = this.host.manual.draft()[channel] || [];
      const index = data.index === undefined ? -1 : Number(data.index);
      const run = index >= 0 ? runs[index] : null;
      const [lo, hi] = this.host.manual.bounds();
      const members = targetMembers(data);

      if (wantsRemove && !(members && members.length > 1)) {
        if (run && run.end > lo && run.start < hi) {
          this.commitRuns(channel, SlotModel.remove(runs, index));
          this.host.render();
          // The focused slot is gone and the render rebuilt everything
          // around it; without this, focus drops to document.body and a
          // keyboard user restarts from the top. Its lane is the successor.
          this.restoreFocus(channel, null, svgs.indexOf(svg));
        }
        return;
      }

      // The menu asks "what is at this time?", so aim it at the middle of
      // the focused slot — or, from a lane, at the middle of the editable
      // stretch of the visible window.
      let at;
      if (run) {
        at = (run.start + run.end) / 2;
      } else {
        const s = Math.max(lo, geom.windowStart);
        const e = Math.min(hi, geom.windowEnd);
        if (e <= s) return;
        at = (s + e) / 2;
      }
      // Anchor the menu where that time is drawn. The pointer paths get
      // client coordinates for free; here they are reconstructed from the
      // viewBox geometry, and degrade to the svg's own corner when the
      // element cannot be measured.
      const rect = svg.getBoundingClientRect
        ? svg.getBoundingClientRect()
        : null;
      let clientX = rect ? rect.left : 0;
      let clientY = rect ? rect.top : 0;
      if (rect && rect.width) {
        const span = geom.windowEnd - geom.windowStart || 1;
        const vx =
          geom.plotL + ((at - geom.windowStart) / span) * geom.plotW;
        clientX = rect.left + (vx / VIEW_W) * rect.width;
        // The lane strip is no longer always inside the plot: the expanded
        // editor gives it its own band below the chart and the viewBox is
        // taller by that much (D4-02), so both numbers come off the recorded
        // geometry rather than off the module constants.
        const laneY =
          geom.laneTop === undefined
            ? geom.plotB - (geom.laneH || LANE_H)
            : geom.laneTop;
        clientY =
          rect.top + (laneY / (geom.viewH || VIEW_H)) * (rect.height || 0);
      }
      this.openMenu(channel, at, clientX, clientY, svg, true, members);
    };

    for (const svg of svgs) {
      svg.addEventListener("pointerdown", (ev) => onDown(svg, ev));
      svg.addEventListener("pointermove", (ev) => onMove(svg, ev));
      svg.addEventListener("pointerup", onUp);
      svg.addEventListener("pointerleave", onUp);
      svg.addEventListener("contextmenu", (ev) => onContext(svg, ev));
      svg.addEventListener("keydown", (ev) => onKeydown(svg, ev));
    }
  }
}

// ---- WhatIfPanel ----------------------------------------------------------
// The schedule editor and what-if simulator in the expanded view: the draft
// of the heating hours, the hot water windows and the two temperatures
// (held here so a plan refresh does not throw away half-finished edits),
// the sliders' shared debounce, the simulate call, and the two-press save
// through `apply_schedule`. Its first section, "Today's slots", belongs to
// `host.manual`; this panel places it. Uses `host.plan`, `host.hass`,
// `host.shadowRoot`, `host.config` and `host.renderForced()`. PR 6 of #136.
class WhatIfPanel {
  constructor(host) {
    this.host = host;
    // The values the editor is showing; null until first asked for (`draft`).
    this.values = null;
    // The sliders' one shared debounce timer (see `attach`).
    this.timer = null;
    // The save confirmation: armed by the first press, lapses on its own.
    this.pendingSave = false;
    this.saveTimer = null;
    this.onInput = this.onInput.bind(this);
    this.onSlotEdit = this.onSlotEdit.bind(this);
    this.onAddWindow = this.onAddWindow.bind(this);
    this.onRemoveWindow = this.onRemoveWindow.bind(this);
    this.onAddQuietWindow = this.onAddQuietWindow.bind(this);
    this.onRemoveQuietWindow = this.onRemoveQuietWindow.bind(this);
    this.onAddWood = this.onAddWood.bind(this);
    this.onRemoveWood = this.onRemoveWood.bind(this);
    this.onWoodEdit = this.onWoodEdit.bind(this);
    this.onApplySlots = this.onApplySlots.bind(this);
    this.onSaveSchedule = this.onSaveSchedule.bind(this);
    this.onReset = this.onReset.bind(this);
  }

  /** Nothing of this panel may outlive the card: a pending what-if solve
   * would fire after the card is gone, spending seconds of coordinator CPU
   * to write into a detached DOM, and an armed save confirmation must not
   * survive it either. */
  disconnect() {
    if (this.timer) {
      clearTimeout(this.timer);
      this.timer = null;
    }
    if (this.saveTimer) {
      clearTimeout(this.saveTimer);
      this.saveTimer = null;
    }
    this.pendingSave = false;
  }

  /** The what-if panel, shown in the expanded view only.
   *
   * Two different questions live here, so they are kept visibly apart.
   *
   * "Today's slots" is about *this* day. The plan is drawn as draggable slots
   * on their own lanes under the chart, and moving them re-prices the day
   * against the published plan so the cost of the change is visible before it
   * is made. "Apply this plan" pins the arrangement through the
   * `apply_manual_plan` service; the optimizer then keeps the timing but is
   * still free to choose how hard to run, and safety limits still override it.
   *
   * "My usual schedule" is about *every* day: the hours the house is heated
   * and the hot water demand windows. "Temperatures" holds the two setpoints
   * those hours are measured against -- the comfort target and the usable hot
   * water minimum. They are split because a lone temperature slider inside a
   * section about scheduling reads as a stray control with no context; paired
   * under a heading of their own, both are obviously the same kind of setting.
   *
   * All of it is priced per month against a copy of the configuration on the
   * coordinator side, so exploring cannot disturb operation. Both temperature
   * sliders are debounced, and deliberately share one timer: two independent
   * debounces racing on one service call is how the delta ends up showing the
   * price of the previous drag. The time fields apply on an explicit button,
   * because editing a time range is not a drag gesture and half-typed times
   * should not trigger a solve. "Save as my schedule" writes all of it into the
   * config entry through `apply_schedule`, and asks for confirmation first.
   */
  html() {
    if (!this.host.config.what_if) return "";
    const draft = this.draft();
    const windows = draft.dhwWindows;
    const noDhw = this.host.plan.hotWaterAbsent();
    const setpoint = this.host.plan.attr("dhw_setpoint", null);
    const ceiling = this.dhwMinCeiling();
    // Re-clamp on every render rather than only when the draft is seeded: the
    // setpoint is configurable and may have moved since, and a slider whose
    // maximum was computed against a stale setpoint is precisely the bug this
    // item warns about. `clamped` is the value the user had *before* the clamp,
    // and is non-null only when it genuinely had to be lowered -- silently
    // reducing someone's hot water minimum deserves saying so out loud.
    let clamped = null;
    if (draft.dhwMin > ceiling) {
      clamped = draft.dhwMin;
      draft.dhwMin = ceiling;
    }
    const windowHours = this.host.plan.attr(
      "manual_plan_window_hours",
      MANUAL_PLAN_WINDOW_FALLBACK_H
    );
    return `
      <div class="whatif">
        ${this.host.manual.sectionHtml(windowHours)}${this.woodSectionHtml()}

        <div class="wi-section">
          <div class="wi-group-title">${esc(L("whatif.usual_schedule"))}</div>
          <div class="wi-hint">
            ${L("whatif.schedule_hint")}
          </div>
        <div class="wi-row wi-slots">
          <div class="wi-group">
            <div class="wi-group-title">${esc(L("whatif.heating_hours"))}</div>
            <label class="wi-field">
              <span>${esc(L("whatif.day_from"))}</span>
              <input type="time" class="wi-day-start" step="3600"
                value="${hhmm(draft.dayStart)}" aria-label="${esc(
                  L("whatif.day_start_aria")
                )}">
            </label>
            <label class="wi-field">
              <span>${esc(L("whatif.day_to"))}</span>
              <input type="time" class="wi-day-end" step="3600"
                value="${hhmm(draft.dayEnd)}" aria-label="${esc(
                  L("whatif.day_end_aria")
                )}">
            </label>
            <div class="wi-hint">${L("whatif.setback_hint")}</div>
          </div>

          ${noDhw ? "" : `<div class="wi-group">
            <div class="wi-group-title">${esc(L("whatif.dhw_windows"))}</div>
            <div class="wi-windows">
              ${windows.length
                ? windows
                    .map(
                      (w, i) => `
                <div class="wi-window" data-index="${i}">
                  <select class="wi-win-days" aria-label="${esc(
                    L("whatif.window_days_aria", { n: i + 1 })
                  )}">${daysOptionsHtml(w.days)}</select>
                  <input type="time" class="wi-win-start" step="900"
                    value="${esc(w.start)}" aria-label="${esc(
                      L("whatif.window_start_aria", { n: i + 1 })
                    )}">
                  <span>–</span>
                  <input type="time" class="wi-win-end" step="900"
                    value="${esc(w.end)}" aria-label="${esc(
                      L("whatif.window_end_aria", { n: i + 1 })
                    )}">
                  <button type="button" class="wi-remove" data-index="${i}"
                    title="${esc(L("whatif.remove"))}" aria-label="${esc(
                      L("whatif.remove_window_aria", { n: i + 1 })
                    )}">×</button>
                </div>`
                    )
                    .join("")
                : `<div class="wi-hint">${L("whatif.no_windows_hint")}</div>`}
            </div>
            <button type="button" class="wi-add">${esc(
              L("whatif.add_window")
            )}</button>
          </div>`}
          ${this.quietGroupHtml(draft)}
        </div>

        <div class="wi-row wi-actions">
          <button type="button" class="wi-apply">${esc(
            L("whatif.simulate")
          )}</button>
          ${isAdmin(this.host.hass) ? `<button type="button" class="wi-save">${esc(
            L("whatif.save_schedule")
          )}</button>` : ""}
          <button type="button" class="wi-reset">${esc(
            L("whatif.reset")
          )}</button>
        </div>

        <div class="wi-result" role="status">
          ${L("whatif.idle_status")}
        </div>
        </div>

        <div class="wi-section">
          <div class="wi-group-title">${esc(L("whatif.temperatures"))}</div>
          <div class="wi-hint">
            ${L("whatif.temperatures_hint")}
          </div>
          <div class="wi-row">
            <label class="wi-field">
              <span>${esc(L("whatif.comfort_temp"))}</span>
              <input type="range" class="wi-temp" min="16" max="24" step="0.5"
                value="${draft.comfort}" aria-label="${esc(
                  L("whatif.comfort_temp")
                )}">
              <span class="wi-value wi-comfort-value">${draft.comfort.toFixed(1)}&nbsp;°C</span>
            </label>
          </div>
          ${noDhw ? "" : `<div class="wi-row">
            <label class="wi-field">
              <span>${esc(L("whatif.dhw_min"))}</span>
              <input type="range" class="wi-dhw-min" min="${DHW_MIN_FLOOR}"
                max="${ceiling}" step="0.5" value="${draft.dhwMin}"
                aria-label="${esc(L("whatif.dhw_min_aria"))}">
              <span class="wi-value wi-dhw-value">${draft.dhwMin.toFixed(1)}&nbsp;°C</span>
            </label>
          </div>
          <div class="wi-hint">
            ${
              setpoint === null
                ? L("whatif.cap_no_setpoint", { t: fmtTemp(ceiling) })
                : L("whatif.cap_with_setpoint", {
                    t: fmtTemp(ceiling),
                    band: fmtTemp(setpoint - ceiling),
                    setpoint: fmtTemp(setpoint),
                  })
            }
          </div>
          ${
            clamped
              ? `<div class="wi-hint wi-warn">${L("whatif.clamped_warning", {
                  a: fmtTemp(clamped),
                  b: fmtTemp(draft.dhwMin),
                })}</div>`
              : ""
          }`}
        </div>
      </div>
    `;
  }

  /** The values the editor is currently showing.
   *
   * Held on the instance so a data refresh, which rebuilds the whole shadow
   * root, does not throw away half-finished edits.
   */
  draft() {
    if (!this.values) {
      this.values = {
        comfort: this.currentComfortTemp(),
        dhwMin: this.currentDhwMin(),
        dayStart: this.host.plan.attr("day_start_hour", 7),
        dayEnd: this.host.plan.attr("day_end_hour", 22),
        // None on an install without hot water, so the save's and the
        // simulation's window checks judge no window the panel does not show.
        dhwWindows: this.host.plan.hotWaterAbsent() ? [] : this.currentDhwWindows(),
        quietWindows: this.currentQuietWindows(),
        silentFraction: this.currentSilentFraction(),
        woodSlots: [],
      };
    }
    return this.values;
  }

  woodSectionHtml() {
    const fuel = this.host.plan.woodFuel();
    if (!fuel || !fuel.show_whatif) return "";
    const slots = this.draft().woodSlots || [];
    const rows = slots
      .map(
        (s, i) => `
            <div class="wi-wood-slot" data-index="${i}">
              <input type="datetime-local" class="wi-wood-start" value="${esc(
                isoToDatetimeLocal(s.start)
              )}" aria-label="${esc(L("whatif.wood"))}">
              <span>–</span>
              <input type="datetime-local" class="wi-wood-end" value="${esc(
                isoToDatetimeLocal(s.end)
              )}">
              <label class="wi-field"><span>${esc(L("whatif.wood_liters"))}</span>
                <input type="number" class="wi-wood-liters" min="1" step="1" value="${
                  s.liters || ""
                }"></label>
              <button type="button" class="wi-remove-wood" data-index="${i}" title="${esc(
          L("whatif.remove")
        )}">×</button>
            </div>`
      )
      .join("");
    return `
        <div class="wi-section">
          <div class="wi-group-title">${esc(L("whatif.wood"))}</div>
          <div class="wi-wood-slots">${rows}</div>
          <button type="button" class="wi-add-wood">${esc(
            L("whatif.add_wood_slot")
          )}</button>
        </div>`;
  }

  onWoodEdit(ev) {
    stop(ev);
    const root = this.host.shadowRoot;
    if (!root) return;
    const draft = this.draft();
    draft.woodSlots = [...root.querySelectorAll(".wi-wood-slot")].map((row) => {
      const startEl = row.querySelector(".wi-wood-start");
      const endEl = row.querySelector(".wi-wood-end");
      const litEl = row.querySelector(".wi-wood-liters");
      const start =
        startEl && startEl.value ? new Date(startEl.value).toISOString() : "";
      const end = endEl && endEl.value ? new Date(endEl.value).toISOString() : "";
      return { start, end, liters: Number(litEl && litEl.value) || 0 };
    });
  }

  onAddWood(ev) {
    stop(ev);
    this.onWoodEdit(ev);
    const start = new Date();
    this.draft().woodSlots.push({
      start: start.toISOString(),
      end: new Date(start.getTime() + 3600 * 1000).toISOString(),
      liters: 50,
    });
    this.host.renderForced();
  }

  onRemoveWood(ev) {
    stop(ev);
    this.onWoodEdit(ev);
    const index = Number(ev.currentTarget.getAttribute("data-index"));
    const draft = this.draft();
    if (Number.isFinite(index)) draft.woodSlots.splice(index, 1);
    this.host.renderForced();
  }

  /** Current comfort target, as the optimizer itself is planning against.
   *
   * This has to come from our own plan sensor. Scanning `climate.*` picks an
   * arbitrary thermostat -- a frost-protection TRV, an AC, a towel rail --
   * whose setpoint has nothing to do with the space-heating plan.
   */
  currentComfortTemp() {
    return this.host.plan.attr("comfort_temp_day", 21);
  }

  /** Current usable hot water minimum, as configured. */
  currentDhwMin() {
    return Math.min(
      this.host.plan.attr("dhw_min_temperature", DHW_MIN_FALLBACK),
      this.dhwMinCeiling()
    );
  }

  /** Highest hot water minimum that still leaves a deadband under the setpoint.
   *
   * Computed by the integration and published on the plan sensor, so the margin
   * exists in one place: the backend validates `apply_schedule` against the same
   * number, and the card cannot drift away from it. The fallback only matters
   * before the first plan arrives, when no setpoint has been published yet.
   */
  dhwMinCeiling() {
    const published = this.host.plan.attr("dhw_min_temperature_max", null);
    return published === null ? DHW_MIN_FALLBACK : published;
  }

  /** Demand windows the DHW plan sensor is currently planning against.
   *
   * Normalised to what the editor's own validator accepts, which is what an
   * `<input type="time">` can hold. The SAVE path never needed this -- it
   * calls `onSlotEdit()` first, which re-reads the window rows out of the DOM
   * -- but the slider path does not touch the DOM at all: `onInput()`
   * writes one number into this memoised draft and `run()` validates
   * the draft. A household whose hot water is guaranteed until midnight
   * therefore could not price a single change; every simulate was refused by
   * the card, blaming the schedule the integration had just published.
   */
  currentDhwWindows() {
    const st = this.host.plan.stateOf(this.host.plan.resolveEntity("dhw"));
    const attrs = (st && st.attributes) || {};
    // The configuration itself when the integration publishes it
    // (`dhw_windows_spec`, v6.2.12+), in the grammar this editor writes back;
    // the plan's flat reading of the windows otherwise -- what older
    // integrations publish, and what a fresh install with nothing configured
    // plans against (learned windows). A weekly schedule is only editable
    // through the former: the latter is one day's set of it.
    const spec =
      typeof attrs.dhw_windows_spec === "string" && attrs.dhw_windows_spec.trim()
        ? attrs.dhw_windows_spec
        : attrs.dhw_windows;
    return parseWindows(spec).map((w) => ({
      days: w.days,
      start: endOfDayAsMidnight(w.start),
      end: endOfDayAsMidnight(w.end),
    }));
  }

  currentQuietWindows() {
    const silent = this.host.plan.attrRaw("quiet_silent_windows_spec", "") || "";
    const off = this.host.plan.attrRaw("quiet_off_windows_spec", "") || "";
    const asRows = (spec, action) =>
      parseWindows(spec).map((w) => ({
        days: w.days,
        start: endOfDayAsMidnight(w.start),
        end: endOfDayAsMidnight(w.end),
        action,
      }));
    return asRows(silent, "silent").concat(asRows(off, "off"));
  }

  currentSilentFraction() {
    return this.host.plan.attr("silent_mode_power_fraction", 1);
  }

  quietGroupHtml(draft) {
    const rows = draft.quietWindows || [];
    const notEnforced = this.host.plan.attrRaw("quiet_silent_not_enforced", false);
    const markSilent = notEnforced && notEnforced !== "false";
    const hasSilent = rows.some((w) => w.action === "silent");
    const frac = Number(draft.silentFraction);
    const fracVal = Number.isFinite(frac) ? frac : 1;
    const rowHtml = rows.length
      ? rows
          .map((w, i) => {
            const silent = w.action !== "off";
            return `
                <div class="wi-quiet-window" data-index="${i}">
                  <select class="wi-quiet-days wi-win-days" aria-label="${esc(
                    L("whatif.window_days_aria", { n: i + 1 })
                  )}">${daysOptionsHtml(w.days)}</select>
                  <input type="time" class="wi-quiet-start" step="900"
                    value="${esc(w.start)}" aria-label="${esc(
                      L("whatif.window_start_aria", { n: i + 1 })
                    )}">
                  <span>–</span>
                  <input type="time" class="wi-quiet-end" step="900"
                    value="${esc(w.end)}" aria-label="${esc(
                      L("whatif.window_end_aria", { n: i + 1 })
                    )}">
                  <select class="wi-quiet-action wi-win-days" aria-label="${esc(
                    L("whatif.quiet_action_aria", { n: i + 1 })
                  )}">
                    <option value="silent"${silent ? " selected" : ""}>${esc(
                      L("whatif.quiet_action_silent")
                    )}</option>
                    <option value="off"${silent ? "" : " selected"}>${esc(
                      L("whatif.quiet_action_off")
                    )}</option>
                  </select>
                  <button type="button" class="wi-quiet-remove" data-index="${i}"
                    title="${esc(L("whatif.remove"))}" aria-label="${esc(
                      L("whatif.remove_window_aria", { n: i + 1 })
                    )}">×</button>
                  ${
                    silent && markSilent
                      ? `<span class="wi-quiet-unenforced wi-hint wi-warn">${esc(
                          L("whatif.quiet_not_enforced")
                        )}</span>`
                      : ""
                  }
                </div>`;
          })
          .join("")
      : `<div class="wi-hint">${L("whatif.no_quiet_hint")}</div>`;
    const slider = hasSilent
      ? `<label class="wi-field">
              <span>${esc(L("whatif.quiet_frac"))}</span>
              <input type="range" class="wi-quiet-frac" min="0.6" max="1" step="0.05"
                value="${fracVal}" aria-label="${esc(L("whatif.quiet_frac"))}">
              <span class="wi-value">${fracVal.toFixed(2)}</span>
            </label>${
              fracVal >= 1
                ? `<div class="wi-quiet-frac-note wi-hint">${L("whatif.quiet_frac_note")}</div>`
                : ""
            }`
      : "";
    return `
          <div class="wi-quiet">
            <div class="wi-group-title">${esc(L("whatif.quiet_windows"))}</div>
            <div class="wi-hint">${L("whatif.quiet_hint")}</div>
            ${rowHtml}
            <button type="button" class="wi-add-quiet">${esc(
              L("whatif.add_quiet")
            )}</button>
            ${slider}
          </div>`;
  }

  /** Wire the what-if controls, if the panel is present. */
  attach(root) {
    const panel = root.querySelector(".whatif");
    if (!panel) return;

    // Every control stops propagation: without it, a click inside the panel
    // reaches the card handler and toggles the expanded view underneath.
    // Both temperature sliders share this handler, and therefore share the
    // single debounce timer it sets. Giving each its own timer would let two
    // solves race on one service call, and the delta would end up reporting the
    // price of whichever drag happened to land second.
    [".wi-temp", ".wi-dhw-min"].forEach((sel) => {
      root.querySelectorAll(sel).forEach((slider) => {
        slider.addEventListener("input", this.onInput);
        slider.addEventListener("click", stop);
      });
    });
    root.querySelectorAll("input[type=time]").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onSlotEdit);
    });
    const add = root.querySelector(".wi-add");
    if (add) add.addEventListener("click", this.onAddWindow);
    const addQuiet = root.querySelector(".wi-add-quiet");
    if (addQuiet) addQuiet.addEventListener("click", this.onAddQuietWindow);
    root
      .querySelectorAll(".wi-quiet-remove")
      .forEach((el) => el.addEventListener("click", this.onRemoveQuietWindow));
    root.querySelectorAll(".wi-quiet-days, .wi-quiet-action").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onSlotEdit);
    });
    const frac = root.querySelector(".wi-quiet-frac");
    if (frac) {
      frac.addEventListener("click", stop);
      frac.addEventListener("change", this.onSlotEdit);
    }
    const addWood = root.querySelector(".wi-add-wood");
    if (addWood) addWood.addEventListener("click", this.onAddWood);
    root
      .querySelectorAll(".wi-remove-wood")
      .forEach((el) => el.addEventListener("click", this.onRemoveWood));
    root.querySelectorAll(".wi-wood-start, .wi-wood-end, .wi-wood-liters").forEach((el) => {
      el.addEventListener("click", stop);
      el.addEventListener("change", this.onWoodEdit);
    });
    root
      .querySelectorAll(".wi-remove")
      .forEach((el) => el.addEventListener("click", this.onRemoveWindow));
    const apply = root.querySelector(".wi-apply");
    if (apply) apply.addEventListener("click", this.onApplySlots);
    const save = root.querySelector(".wi-save");
    if (save) save.addEventListener("click", this.onSaveSchedule);
    const reset = root.querySelector(".wi-reset");
    if (reset) reset.addEventListener("click", this.onReset);
  }

  onInput(ev) {
    stop(ev);
    const value = Number(ev.target.value);
    if (!Number.isFinite(value)) return;
    const draft = this.draft();
    const target = ev.target || {};
    const isDhw = !!(
      target.classList &&
      target.classList.contains &&
      target.classList.contains("wi-dhw-min")
    );
    if (isDhw) draft.dhwMin = value;
    else draft.comfort = value;

    // Each readout carries its own class. There are two `.wi-value` spans now,
    // so a lookup on the shared class would keep rewriting whichever came
    // first regardless of which slider actually moved.
    const label = this.host.shadowRoot.querySelector(
      isDhw ? ".wi-dhw-value" : ".wi-comfort-value"
    );
    if (label) label.textContent = `${value.toFixed(1)}\u00a0°C`;

    // Debounce so a drag does not fire a solve per pixel. The coordinator
    // rate-limits as well, but sending the calls at all is wasteful.
    if (this.timer) clearTimeout(this.timer);
    this.timer = setTimeout(() => this.run(), 400);
  }

  /** Read the editors back into the draft, without simulating. */
  onSlotEdit(ev) {
    stop(ev);
    const root = this.host.shadowRoot;
    const draft = this.draft();
    const before = this.draftSignature();

    const dayStart = root.querySelector(".wi-day-start");
    const dayEnd = root.querySelector(".wi-day-end");
    if (dayStart) draft.dayStart = hourOf(dayStart.value, draft.dayStart);
    if (dayEnd) draft.dayEnd = hourOf(dayEnd.value, draft.dayEnd);

    draft.dhwWindows = [...root.querySelectorAll(".wi-window")].map((row) => ({
      days: (row.querySelector(".wi-win-days") || {}).value || "daily",
      start: (row.querySelector(".wi-win-start") || {}).value || "00:00",
      end: (row.querySelector(".wi-win-end") || {}).value || "00:00",
    }));
    draft.quietWindows = [...root.querySelectorAll(".wi-quiet-window")].map(
      (row) => ({
        days: (row.querySelector(".wi-quiet-days") || {}).value || "daily",
        start: (row.querySelector(".wi-quiet-start") || {}).value || "00:00",
        end: (row.querySelector(".wi-quiet-end") || {}).value || "00:00",
        action:
          (row.querySelector(".wi-quiet-action") || {}).value === "off"
            ? "off"
            : "silent",
      })
    );
    const fracEl = root.querySelector(".wi-quiet-frac");
    if (fracEl) {
      const frac = Number(fracEl.value);
      if (Number.isFinite(frac)) draft.silentFraction = frac;
    }

    // An armed confirmation refers to the values that were on screen when it
    // was armed. Only disarm if they actually changed — the save handler
    // itself calls this to flush the editors, and that must not cancel the
    // confirmation it is in the middle of.
    if (this.pendingSave && this.draftSignature() !== before) {
      this.cancelPendingSave();
    }
  }

  /** A comparable summary of the draft, for spotting real edits. */
  draftSignature() {
    const d = this.draft();
    const windowSig = (w) => `${w.days || "daily"} ${windowRange(w)}`;
    return JSON.stringify([
      d.comfort,
      d.dhwMin,
      d.dayStart,
      d.dayEnd,
      d.dhwWindows.map(windowSig),
      (d.quietWindows || []).map(
        (w) => `${windowSig(w)} ${w.action || "silent"}`
      ),
      d.silentFraction,
    ]);
  }

  onAddWindow(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    this.draft().dhwWindows.push({ days: "daily", start: "06:00", end: "08:00" });
    this.host.renderForced();
  }

  onRemoveWindow(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    const index = Number(ev.currentTarget.getAttribute("data-index"));
    const draft = this.draft();
    if (Number.isFinite(index)) draft.dhwWindows.splice(index, 1);
    this.host.renderForced();
  }

  onAddQuietWindow(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    const d = this.draft();
    if (!Array.isArray(d.quietWindows)) d.quietWindows = [];
    d.quietWindows.push({
      days: "daily",
      start: "22:00",
      end: "06:00",
      action: "silent",
    });
    this.host.renderForced();
  }

  onRemoveQuietWindow(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    const index = Number(ev.currentTarget.getAttribute("data-index"));
    const draft = this.draft();
    if (Number.isFinite(index)) draft.quietWindows.splice(index, 1);
    this.host.renderForced();
  }

  onApplySlots(ev) {
    stop(ev);
    this.onSlotEdit(ev);
    if (this.timer) clearTimeout(this.timer);
    this.run();
  }

  onReset(ev) {
    stop(ev);
    this.values = null;
    this.pendingSave = false;
    this.host.renderForced();
  }

  /** Persist the edited schedule, on a deliberate second press.
   *
   * Simulating is free and reversible, so it happens on one click. Saving
   * replaces the schedule the house actually runs on and reloads the
   * integration, so it asks first. The confirmation lives in the button label
   * rather than a `confirm()` dialog because the card is already inside a
   * modal, and a nested browser prompt inside a `showModal()` dialog is easy
   * to miss behind the backdrop.
   */
  async onSaveSchedule(ev) {
    stop(ev);
    this.onSlotEdit(ev);

    const root = this.host.shadowRoot;
    const out = root && root.querySelector(".wi-result");
    const button = root && root.querySelector(".wi-save");
    if (!out || !button) return;

    if (!this.host.hass || typeof this.host.hass.callService !== "function") {
      out.className = "wi-result dearer";
      out.textContent = L("errors.not_connected");
      return;
    }

    const draft = this.draft();
    const invalid = draft.dhwWindows.find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    ) || (draft.quietWindows || []).find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    );
    if (invalid) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.invalid_window_time", {
        window: windowRange(invalid),
      });
      return;
    }
    const clash = quietOverlapProblem(
      formatWindows((draft.quietWindows || []).filter((w) => w.action !== "off")),
      formatWindows((draft.quietWindows || []).filter((w) => w.action === "off")),
      formatWindows(draft.dhwWindows)
    );
    if (clash) {
      out.className = "wi-result dearer";
      out.textContent = clash;
      return;
    }
    if (draft.dayStart === draft.dayEnd) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.day_start_equals_end");
      return;
    }

    if (!this.pendingSave) {
      this.pendingSave = true;
      button.textContent = L("whatif.confirm_overwrite");
      button.classList.add("confirm");
      out.className = "wi-result";
      out.textContent = L("whatif.confirm_hint");
      // Let the decision lapse rather than sit armed indefinitely: a stray
      // click minutes later should not rewrite the configuration.
      clearTimeout(this.saveTimer);
      this.saveTimer = setTimeout(() => this.cancelPendingSave(), 8000);
      return;
    }

    this.cancelPendingSave();
    out.className = "wi-result";
    out.textContent = L("whatif.saving");
    button.disabled = true;
    try {
      await this.host.hass.callService("heatpump_optimizer", "apply_schedule", {
        day_start_hour: draft.dayStart,
        day_end_hour: draft.dayEnd,
        ...this.hotWaterFields(draft),
        ...quietServiceFields(draft),
        comfort_temp_day: draft.comfort,
        target_temperature: draft.comfort,
      });
      out.className = "wi-result cheaper";
      out.textContent = L("whatif.saved_result");
      // The draft has become the configuration, so drop it: keeping it would
      // leave the editor showing an "unsaved" copy of what is now saved.
      this.values = null;
    } catch (err) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.could_not_save", {
        err: serviceFailureText(this.host.hass, err),
      });
    } finally {
      button.disabled = false;
    }
  }

  cancelPendingSave() {
    clearTimeout(this.saveTimer);
    this.saveTimer = null;
    this.pendingSave = false;
    const button =
      this.host.shadowRoot && this.host.shadowRoot.querySelector(".wi-save");
    if (button) {
      button.textContent = L("whatif.save_schedule");
      button.classList.remove("confirm");
    }
  }

  /** The hot-water half of a simulate or save call, none on an install
   * without hot water: a `dhw_windows` the save stores is a presence key,
   * and it configured a tank the install never had
   * (R11-D12-apply-schedule-dhw). */
  hotWaterFields(draft) {
    if (this.host.plan.hotWaterAbsent()) return {};
    return {
      // Accepted by SERVICE_SCHEMA_SIMULATE_PLAN, which applies it to the
      // coordinator's scratch parameters, and by
      // SERVICE_SCHEMA_APPLY_SCHEDULE, which stores it as an option.
      dhw_min_temperature: draft.dhwMin,
      // Deliberately sent even when empty: an empty schedule is a legitimate
      // thing to price, and it is how a user asks "what if I stopped
      // guaranteeing hot water at fixed times?"
      dhw_windows: formatWindows(draft.dhwWindows),
    };
  }

  /** Everything the draft changes, as service call arguments. */
  overrides() {
    const draft = this.draft();
    const out = {
      target_temp: draft.comfort,
      comfort_temp_day: draft.comfort,
      day_start_hour: draft.dayStart,
      day_end_hour: draft.dayEnd,
      ...this.hotWaterFields(draft),
      ...quietServiceFields(draft),
    };
    const slots = (draft.woodSlots || []).filter(
      (s) => s.liters > 0 && s.start && s.end
    );
    if (slots.length) {
      out.wood_slots = slots.map((s) => ({
        start: s.start,
        end: s.end,
        liters: s.liters,
      }));
    }
    return out;
  }

  async run() {
    const out = this.host.shadowRoot && this.host.shadowRoot.querySelector(".wi-result");
    if (!out || !this.host.hass || typeof this.host.hass.callService !== "function") {
      return;
    }
    const draft = this.draft();
    const invalid = draft.dhwWindows.find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    ) || (draft.quietWindows || []).find(
      (w) => hourOf(w.start, null) === null || hourOf(w.end, null) === null
    );
    if (invalid) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.invalid_window_time", {
        window: windowRange(invalid),
      });
      return;
    }
    const clash = quietOverlapProblem(
      formatWindows((draft.quietWindows || []).filter((w) => w.action !== "off")),
      formatWindows((draft.quietWindows || []).filter((w) => w.action === "off")),
      formatWindows(draft.dhwWindows)
    );
    if (clash) {
      out.className = "wi-result dearer";
      out.textContent = clash;
      return;
    }

    out.className = "wi-result";
    out.textContent = L("whatif.simulating");
    try {
      const response = await this.host.hass.callService(
        "heatpump_optimizer",
        "simulate_plan",
        this.overrides(),
        undefined,
        false,
        true
      );
      const results =
        (response && response.response && response.response.results) || {};
      const first = Object.values(results)[0];
      // The service raises its translated refusal for an answer carrying an
      // error, so one arriving here is no answer: its text is untranslated (#3798).
      if (!first || "error" in first) {
        out.className = "wi-result dearer";
        out.textContent = L("errors.no_answer");
        return;
      }
      out.className = "wi-result";
      out.innerHTML = this.summary(first);
    } catch (err) {
      out.className = "wi-result dearer";
      out.textContent = L("errors.could_not_simulate", {
        err: serviceFailureText(this.host.hass, err),
      });
    }
  }

  /** Money first, then what it costs in comfort.
   *
   * Reporting only the saving would invite the obvious mistake: a plan is
   * always cheaper if it is allowed to be colder, or to let the tank run down.
   *
   * The money is the steady-state monthly estimate and nothing else (#2257):
   * an answer without that figure shows the comfort consequence and no money,
   * never the plan's own spend, which carries a one-off coast or heat-up.
   *
   * A schedule change carries the figure twice, at the day's average price
   * and at the plan's own average purchase price: where the two round apart
   * the money is the range between them, never one of them alone.
   */
  summary(result) {
    // The answer's figures are numbers or absent; Number(null) would be a 0.
    const num = (v) => (typeof v === "number" ? v : NaN);
    const delta = num(result.monthly_steady_cost_delta);
    const shifted = num(result.monthly_steady_cost_delta_shifted);
    const parts = [];
    let money = "";

    if (Number.isFinite(delta)) {
      const basis = L(
        "monthly_steady_cost_delta_shifted" in result ? "whatif.basis_schedule" : "whatif.basis_plans"
      );
      const ends = [delta, Number.isFinite(shifted) ? shifted : delta]
        .map((v) => Math.abs(v).toFixed(0))
        .sort((a, b) => a - b);
      money =
        Math.abs(delta) < 0.5
          ? L("whatif.same_cost", { basis })
          : L(delta < 0 ? "whatif.cheaper_per_month" : "whatif.dearer_per_month", {
              amount: ends[0] === ends[1] ? ends[0] : `${ends[0]}–${ends[1]}`,
              basis,
            });
    }

    // A minimum's change against the baseline, shown from 0.1 °C.
    const dropText = (drop) =>
      drop !== null && Math.abs(drop) >= 0.1
        ? ` (${drop > 0 ? "+" : ""}${drop.toFixed(1)})`
        : "";
    const room = Number(result.min_room_temperature);
    const roomBase = Number(result.baseline_min_room_temperature);
    if (Number.isFinite(room)) {
      const drop = Number.isFinite(roomBase) ? room - roomBase : null;
      parts.push(
        L("whatif.min_room_temp", { t: room.toFixed(1) }) + dropText(drop)
      );
    }

    const dhw = Number(result.min_dhw_temperature);
    const dhwBase = Number(result.baseline_min_dhw_temperature);
    if (Number.isFinite(dhw)) {
      const drop = Number.isFinite(dhwBase) ? dhw - dhwBase : null;
      parts.push(
        L("whatif.min_dhw_temp", { t: dhw.toFixed(1) }) + dropText(drop)
      );
    }

    if (Number.isFinite(Number(result.compressor_starts))) {
      parts.push(
        L(
          Number(result.compressor_starts) === 1
            ? "whatif.compressor_starts_one"
            : "whatif.compressor_starts_other",
          { n: result.compressor_starts }
        )
      );
    }
    if (result.rate_limited) {
      parts.push(L("whatif.rate_limited"));
    }

    if (!money && !parts.length) {
      return L("errors.no_answer");
    }
    return (
      (money ? `<div>${money}</div>` : "") +
      `<div class="wi-detail">${parts.join(" · ")}</div>`
    );
  }
}

// ---- SetupPage ------------------------------------------------------------
// The Setup tab: the configured system as a picture with live readings in
// place (drawn by the top-level `setupSvgHtml`, #95), the click-to-assign
// entity picker with its per-visit state and its clear-confirmation, the
// page's status line, and where focus goes on the way in and out. Knows
// nothing of the layout editor: the host composes the page from both and
// tells `attach` whether the editor is open. Uses `host.plan`, `host.hass`,
// `host.shadowRoot` and `host.render()`. PR 7 of #136.
class SetupPage {
  constructor(host) {
    this.host = host;
    // The picker's per-visit state: which slot is open, what has been typed
    // into its filter, which entity is chosen (null = "whatever the slot
    // already holds"), whether it was opened from the keyboard (focus goes
    // into it, and back to the row on the way out), and whether an Assign
    // that would CLEAR the slot has been armed.
    this.pickerKey = null;
    this.pickerFilter = "";
    this.pickerChoice = null;
    this.pickerFocus = false;
    this.pickerViaKeyboard = false;
    this.pendingClear = false;
    this.clearTimer = null;
    // The status line under the diagram, re-applied after every rebuild.
    this.note = null;
    // The slot keys whose folded "N optional inputs not set" block the
    // reader has opened (R10-UX-SETUP). Keys rather than boxes, so a deep
    // link that names one slot opens the block that slot is in without
    // having to know which box that is.
    this.unsetOpen = new Set();
  }

  /** The slot the open picker is for, read afresh from the topology the
   * card holds now (#140). It used to be remembered from inside the
   * picker's own markup builder -- a render with a side effect -- and a
   * topology republished mid-visit (an assignment reloads the integration)
   * could leave the memo describing a slot that no longer says that. */
  openSlot() {
    if (!this.pickerKey) return null;
    const topo = this.host.plan.attrRaw("setup_topology", null);
    return ((topo && topo.slots) || []).find((s) => s.key === this.pickerKey) || null;
  }

  /** Put the status line back after a rebuild replaced its element. */
  applyNote(root) {
    const note = root.querySelector(".setup-result");
    if (note && this.note) note.textContent = this.note;
  }

  /** The entity picker for one slot, or nothing when none is open.
   *
   * Item 32's click-to-assign, on the card rather than in a custom panel: the
   * card is already authenticated, already draws the diagram and already has
   * `hass`, so this needs one validated service instead of a second frontend
   * with its own hand-rolled config-write path.
   *
   * Candidates come from `hass.states`, filtered to the domains the slot
   * accepts -- the same list the service validates against, published on the
   * slot itself so the picker cannot offer what the service would refuse.
   */
  pickerHtml(topo) {
    const key = this.pickerKey;
    if (!key) return "";
    const slot = (topo.slots || []).find((s) => s.key === key);
    if (!slot) return "";
    const model = this.pickerModel(slot);
    const filter = this.pickerFilter || "";
    return `
      <div class="setup-picker">
        <div class="sp-title">${esc(slot.label)}</div>
        <input class="sp-filter" type="text" value="${esc(filter)}"
          placeholder="${esc(L("setup.picker_filter_placeholder"))}"
          aria-label="${esc(
            L("setup.picker_filter_aria", { slot: slot.label })
          )}" />
        <select class="sp-select" size="8" aria-label="${esc(
          L("setup.picker_aria", { slot: slot.label })
        )}">${model.options}</select>${this.setpointHtml(key, slot)}
        <div class="sp-actions">
          <button type="button" class="sp-save">${esc(L("setup.assign"))}</button>
          <button type="button" class="sp-cancel">${esc(L("setup.cancel"))}</button>
        </div>
        <div class="sp-note">${esc(model.note)}</div>
      </div>`;
  }

  /** Number field for a dumb mixing valve. Empty string on every other slot
   * so the picker markup for those slots stays byte-identical. */
  setpointHtml(key, slot) {
    if (key !== "mixing_valve_target_entity") return "";
    return `
        <label class="sp-note">${esc(L("setup.manual_setpoint"))}
          <input class="sp-filter sp-setpoint" type="number" min="0" max="30"
            step="0.5"
            value="${esc(String(
              slot.manual_setpoint == null ? 0 : slot.manual_setpoint
            ))}"
            aria-label="${esc(L("setup.manual_setpoint_aria"))}" />
        </label>
        <div class="sp-note">${esc(L("setup.manual_setpoint_hint"))}</div>`;
  }

  /** The picker's option list and its footnote, for one slot.
   *
   * Three rules this had wrong before v5.1.4, each of them destructive:
   *
   *  - The entity the slot ALREADY holds is always an option, and always the
   *    selected one. It used to be offered only if it happened to fall
   *    inside the candidate list; when it did not -- a renamed entity, one
   *    past the cap, one whose domain the slot no longer lists -- the
   *    `<select>` fell back to "(not configured)", and pressing Assign
   *    wrote that emptiness back and reloaded the integration. The user was
   *    shown a cleared slot and a destructive default in the same control.
   *  - The cap applies AFTER the filter, so every entity on the install is
   *    reachable by typing. It used to truncate the alphabetical candidate
   *    list, which on a large install simply hid the user's own probe with
   *    no way to reach it.
   *  - Every option shows the entity id next to the friendly name.
   *    Auto-generated names collide ("Example sensor" twice, one of
   *    them silently `..._2`), and a list of identical labels is a list
   *    nobody can choose from.
   */
  pickerModel(slot) {
    const domains = slot.domains || [];
    const states = (this.host.hass && this.host.hass.states) || {};
    const nameOf = (id) => {
      const st = states[id];
      return (st && st.attributes && st.attributes.friendly_name) || id;
    };
    // A slot that wants a temperature says so; a matching device class is
    // ranked first so the probe the slot is for is near the top before a
    // single character is typed. Ranking only -- nothing is hidden by it,
    // because a house full of unclassified sensors is normal.
    //
    // What the slot is asking for comes from the slot, published by
    // `topology._SLOTS` beside the domains it sits in the same row as. The
    // card used to keep a second copy of that table keyed by slot id, which
    // no test touched and which would have gone quietly stale the first time
    // a slot was added.
    const want = slot.device_class || null;
    const classOf = (id) => {
      const st = states[id];
      return (st && st.attributes && st.attributes.device_class) || "";
    };
    const all = Object.keys(states).filter((id) =>
      domains.includes(id.split(".")[0])
    );
    const q = String(this.pickerFilter || "").trim().toLowerCase();
    // Filtering matches the FULL id and friendly name, never the
    // middle-ellipsised display label -- typing a substring that
    // `labelOf` would have elided must still find the entity.
    const searchTextOf = (id) => {
      if (!states[id]) return id;
      const friendly = nameOf(id);
      return friendly === id ? id : `${id} — ${friendly}`;
    };
    const matching = q
      ? all.filter((id) => searchTextOf(id).toLowerCase().includes(q))
      : all;
    matching.sort((a, b) => {
      if (want) {
        const ra = classOf(a) === want ? 0 : 1;
        const rb = classOf(b) === want ? 0 : 1;
        if (ra !== rb) return ra - rb;
      }
      return a < b ? -1 : a > b ? 1 : 0;
    });
    const shown = matching.slice(0, PICKER_MAX_OPTIONS);
    // What the select must come up on: the user's own pick this time round,
    // otherwise whatever the slot is configured with.
    const chosen =
      this.pickerChoice === null || this.pickerChoice === undefined
        ? slot.entity || ""
        : this.pickerChoice;
    const listed = new Set(shown);
    // Truncation is chosen once, across every id this render will actually
    // put on screen together (D4-s1-03): a fixed head/tail budget can
    // collapse two unrelated ids that share a long prefix AND a long
    // suffix (this project's own space/DHW plan sensors, which differ only
    // in the word between them) onto one displayed string, exactly the
    // failure mode the id-first fix was meant to prevent. `pickerLabelIds`
    // grows the kept head for an id only as far as its actual siblings
    // here require.
    const renderIds = chosen && !listed.has(chosen) ? [chosen, ...shown] : shown;
    const idLabels = pickerLabelIds(renderIds.filter((id) => states[id]));
    const labelOf = (id) => {
      if (!states[id]) return `${id} — ${L("setup.picker_missing")}`;
      const friendly = nameOf(id);
      const shortId = idLabels[id];
      return friendly === id ? shortId : `${shortId} — ${friendly}`;
    };
    const options = [
      `<option value=""${chosen ? "" : " selected"}>${esc(
        L("setup.picker_none")
      )}</option>`,
    ];
    // The current entity rides at the top of the list, outside the filter
    // and outside the cap: it is the one option whose absence would rewrite
    // the configuration.
    if (chosen && !listed.has(chosen)) {
      options.push(
        `<option value="${esc(chosen)}" selected>${esc(labelOf(chosen))}</option>`
      );
    }
    for (const id of shown) {
      options.push(
        `<option value="${esc(id)}"${id === chosen ? " selected" : ""}>${esc(
          labelOf(id)
        )}</option>`
      );
    }
    let note;
    if (matching.length > shown.length) {
      note = L("setup.picker_showing", {
        n: shown.length,
        total: matching.length,
      });
    } else if (q && !matching.length) {
      note = L("setup.picker_no_match", { q });
    } else {
      note = L("setup.picker_count", {
        n: matching.length,
        domains: domains.join("/"),
      });
    }
    return { options: options.join(""), note, total: matching.length,
      shown: shown.length };
  }

  /** Open the picker for one slot: the only writer of a visit's opening
   * state, for a click on the diagram and for every deep link
   * (`openSetupSlot`) alike. The caller renders. False, with nothing
   * opened, for a non-admin. */
  openPicker(key, viaKeyboard) {
    // A fresh visit: no filter, no half-made choice, no armed clear left
    // over from the row before this one.
    this.closePicker();
    // The picker's one action is `assign_entity`, an admin action. Refused
    // here, at the one writer, so no route opens it for a non-admin: the
    // diagram, the inbox, the Health checklist and the advisor ranking.
    if (!isAdmin(this.host.hass)) return false;
    this.pickerKey = key;
    // A slot with no reading is inside its box's folded block, so the row
    // the picker belongs to is not on the diagram yet -- and both a deep
    // link (openSetupSlot, from the Advisor ranking and the Health
    // checklist) and a click on the folded line can name one. Opening the
    // block first means the row is there to go back to when the picker
    // closes, which is what `restoreFocus` needs.
    this.unsetOpen.add(key);
    // Opened from the keyboard, focus must land in the picker: the hit
    // target that had it is rebuilt by the render that follows, so without
    // this the keyboard user is dropped back at the top of the dialog.
    this.pickerFocus = !!viaKeyboard;
    // ...and remembered for the way back out. Handing focus to a row a
    // MOUSE user is no longer looking at is what left a focus ring stuck
    // on the sensor field after Cancel (v5.1.4).
    this.pickerViaKeyboard = !!viaKeyboard;
    return true;
  }

  /** Close the picker, dropping everything that belonged to that visit. */
  closePicker() {
    this.pickerKey = null;
    this.pickerViaKeyboard = false;
    this.pickerFilter = "";
    this.pickerChoice = null;
    this.cancelPendingClear();
  }

  /** Disarm the "this would clear the slot" confirmation. */
  cancelPendingClear() {
    if (this.clearTimer) {
      clearTimeout(this.clearTimer);
      this.clearTimer = null;
    }
    this.pendingClear = false;
  }

  /** Disarm it and put the Assign button back the way it was. */
  disarmClear(picker) {
    this.cancelPendingClear();
    const root = picker || (this.host.shadowRoot && this.host.shadowRoot.querySelector(
      ".setup-picker"));
    const save = root && root.querySelector(".sp-save");
    if (save) {
      save.textContent = L("setup.assign");
      save.classList.remove("confirm");
    }
  }

  /** One live reading, formatted, or null for an empty slot. */
  slotLive(slot) {
    if (!slot.entity) return null;
    const st = this.host.hass && this.host.hass.states
      ? this.host.hass.states[slot.entity]
      : null;
    if (!st || st.state === "unavailable" || st.state === "unknown") {
      return L("setup.unavailable");
    }
    // HA's own formatter applies the user's unit system and any per-entity
    // display override, so a natively-°F probe reads in °C on a metric
    // install here exactly as it does everywhere else in the frontend.
    // Raw state + unit stays as the fallback for older frontends.
    const unit =
      (st.attributes && st.attributes.unit_of_measurement) || "";
    if (this.host.hass && typeof this.host.hass.formatEntityState === "function") {
      try {
        const formatted = this.host.hass.formatEntityState(st);
        if (formatted) return onePrecision(formatted, unit);
      } catch (e) {
        // fall through to the raw concatenation
      }
    }
    return onePrecision(`${st.state}${unit ? " " + unit : ""}`, unit);
  }

  /** The irradiance the plan actually runs on when no sensor is configured.
   *
   * The Outside box used to say "not configured" while the plan solved
   * against Open-Meteo or weather-derived irradiance every cycle — a value
   * in active use displayed as absent. The solar plan sensor carries both
   * the number and its source, so show them, tagged so nobody mistakes a
   * forecast for a roof sensor.
   */
  solarFallback() {
    const st = this.host.plan.stateOf(this.host.plan.resolveEntity("solar"));
    if (!st) return null;
    const v = Number(st.state);
    if (!Number.isFinite(v)) return null;
    const source = (st.attributes || {}).source;
    if (!source) return null;
    const label =
      source === "open_meteo" ? "Open-Meteo" : L("setup.source_weather");
    return `${Math.round(v)} W/m² · ${label}`;
  }

  /** The diagram, with live readings in place: the top-level
   * `setupSvgHtml` (#95) fed this page's readings. Returns `{html, boxes}`;
   * the laid-out boxes are the layout editor's to keep, and it is the
   * caller that hands them over. */
  svg(topo, { editing, edit }) {
    return setupSvgHtml(topo, {
      editing,
      edit,
      // Which folded blocks are open, and what the deep link a folded block
      // carries is for: the options page each place's inputs live on.
      unsetOpen: this.unsetOpen,
      picking: this.openSlot() !== null,
      // Recorded as it is read, so `_refitCharts` can compare what this
      // render assumed against what the browser then did (D4-01).
      setupWidth: () => {
        const w = setupWidthPx(this.host);
        this.host._setupWidthUsed = w;
        return w;
      },
      slotLive: (s) => this.slotLive(s),
      solarFallback: () => this.solarFallback(),
    });
  }

  /** Take focus off a setup row that no longer deserves it.
   *
   * The rows are focusable (`tabindex="0"`, `role="button"`) so the diagram
   * can be assigned from the keyboard. The cost is that a pointer gesture
   * can leave one focused with nothing on screen explaining why, and a
   * click on the diagram's empty space does not reliably move focus off an
   * SVG element -- which is how a ring survived a cancelled picker.
   */
  blurRow() {
    const root = this.host.shadowRoot;
    const active =
      (root && root.activeElement) ||
      (typeof document !== "undefined" ? document.activeElement : null);
    if (!active || !active.classList || !active.classList.contains("setup-hit")) {
      return;
    }
    if (typeof active.blur === "function") active.blur();
  }

  /** Focus the setup row the entity picker was opened from, once the picker
   * has closed and the render that removed it has finished. The row is
   * re-located by its data-key: the element that had focus was rebuilt. */
  restoreFocus(key) {
    if (!key || !this.host.shadowRoot) return;
    for (const hit of this.host.shadowRoot.querySelectorAll(".setup-hit")) {
      if ((hit.dataset || {}).key === key) {
        if (typeof hit.focus === "function") hit.focus();
        return;
      }
    }
  }

  tankBarHtml(topo) {
    // The toggles write the topology (`apply_topology`), an admin action.
    if (!isAdmin(this.host.hass)) return "";
    const dhw = !!(topo && topo.dhw);
    const wood = !!(topo && topo.wood && topo.wood.present);
    return `
      <div class="layout-bar tank-bar" role="group" aria-label="${esc(L("setup.tanks"))}">
        <button type="button" class="${dhw ? "layout-edit-toggle on" : ""}" data-tank="dhw"
          aria-pressed="${dhw}">${esc(L("setup.tank_dhw"))}</button>
        <button type="button" class="${wood ? "layout-edit-toggle on" : ""}" data-tank="wood"
          aria-pressed="${wood}">${esc(L("setup.tank_wood"))}</button>
      </div>`;
  }

  async persistTanks(dhw, wood) {
    const hass = this.host.hass;
    if (!hass || typeof hass.callService !== "function") return;
    const topo = this.host.plan.attrRaw("setup_topology", null) || {};
    try {
      await hass.callService("heatpump_optimizer", "apply_topology", {
        layout: topo.layout || "single_tank_valve",
        dhw,
        wood,
      });
      this.note = L("setup.saved_reloading", { label: L("setup.tanks") });
    } catch (err) {
      this.note = L("errors.could_not_save_layout", {
        err: serviceFailureText(hass, err),
      });
    }
    this.host.render();
    const note = this.host.shadowRoot && this.host.shadowRoot.querySelector(".setup-result");
    if (note) note.textContent = this.note || "";
  }

  /** Wire the page's clickable slots and its picker. `layoutEditing()` says
   * whether the layout editor is open, in which case a click on a box is the
   * start of a drag, not a request to assign a sensor. */
  attach(root, { layoutEditing }) {
    const openPicker = (key, viaKeyboard) => {
      // While the layout editor is open a click on a box is the start of a
      // drag, not a request to assign a sensor. Opening the picker over the
      // diagram being edited would put a dialog on top of the drag.
      if (layoutEditing()) return;
      if (!this.openPicker(key, viaKeyboard)) return;
      this.host.render();
    };
    // Any pointer gesture that is not on a row takes focus off whichever row
    // has it. Without this a ring can outlive the gesture that caused it --
    // the reported "thin blue line beside the sensor field" after cancelling
    // the picker and clicking away.
    root.addEventListener("pointerdown", (ev) => {
      const t = ev && ev.target;
      if (t && t.classList && t.classList.contains("setup-hit")) return;
      this.blurRow();
    });
    root.querySelectorAll("[data-tank]").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const topo = this.host.plan.attrRaw("setup_topology", null) || {};
        const dhw = !!topo.dhw;
        const wood = !!(topo.wood && topo.wood.present);
        if (btn.dataset.tank === "dhw") this.persistTanks(!dhw, wood);
        else this.persistTanks(dhw, !wood);
      });
    });
    // The diagram's own controls first: the folded unset-inputs block, whose
    // line opens that box's unset rows in place, and its Configure chip,
    // which is the ONE route out of the card to the options flow that owns
    // them (`openHaLink`, R10-DEEPLINK's builder), so the copy that points
    // at a step has to name it -- the chip's aria-label does.
    for (const fold of root.querySelectorAll(".setup-fold-hit")) {
      const toggle = (ev) => {
        stop(ev);
        const keys = String((ev.currentTarget.dataset || {}).fold || "")
          .split(",").filter(Boolean);
        const opening = !keys.every((k) => this.unsetOpen.has(k));
        for (const k of keys) {
          if (opening) this.unsetOpen.add(k);
          else this.unsetOpen.delete(k);
        }
        this.host.render();
      };
      fold.addEventListener("click", toggle);
      fold.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        if (ev.preventDefault) ev.preventDefault();
        toggle(ev);
      });
    }
    for (const btn of root.querySelectorAll(".setup-chip-hit[data-configure]")) {
      const follow = (ev) => {
        stop(ev);
        openHaLink(this.host, "options", null);
      };
      btn.addEventListener("click", follow);
      btn.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        if (ev.preventDefault) ev.preventDefault();
        follow(ev);
      });
    }
    for (const hit of root.querySelectorAll(".setup-hit")) {
      hit.addEventListener("click", (ev) => {
        ev.stopPropagation();
        openPicker(ev.currentTarget.dataset.key, false);
      });
      // The hits are focusable buttons (role="button"), so Enter and Space
      // must do what a click does.
      hit.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        if (ev.preventDefault) ev.preventDefault();
        stop(ev);
        openPicker(ev.currentTarget.dataset.key, true);
      });
    }
    const picker = root.querySelector(".setup-picker");
    if (!picker) return;
    // Every control stops propagation: the dialog closes on a click that
    // lands on its backdrop, and a click inside the picker is not that.
    picker.addEventListener("click", (ev) => ev.stopPropagation());
    // Escape backs out of the picker without assigning, from any of its
    // controls — the keyboard twin of the Cancel button. Closing re-renders,
    // which destroys whichever picker control held focus, so focus is
    // walked back to the setup row the picker was opened from.
    picker.addEventListener("keydown", (ev) => {
      if (ev.key !== "Escape") return;
      stop(ev);
      const key = this.pickerKey;
      this.closePicker();
      this.host.render();
      this.restoreFocus(key);
    });
    const select = picker.querySelector(".sp-select");
    if (select && this.pickerFocus) {
      this.pickerFocus = false;
      if (typeof select.focus === "function") select.focus();
    }
    // Typing narrows the list in place. A full `_render()` would rebuild the
    // input and take the caret with it, so only the options and the footnote
    // are replaced; the select keeps whatever the user had highlighted when
    // that entity is still on the list.
    const filterBox = picker.querySelector(".sp-filter");
    if (filterBox) {
      filterBox.addEventListener("input", (ev) => {
        const target = ev.currentTarget || ev.target;
        this.pickerFilter = (target && target.value) || "";
        const slot = this.openSlot();
        if (!slot) return;
        const model = this.pickerModel(slot);
        const list = picker.querySelector(".sp-select");
        if (list) list.innerHTML = model.options;
        const foot = picker.querySelector(".sp-note");
        if (foot) foot.textContent = model.note;
      });
    }
    // The chosen entity is remembered on the card, not only in the DOM: the
    // list is rebuilt on every keystroke, and a choice that lived only in
    // the `<select>` would be forgotten by the next one.
    if (select) {
      select.addEventListener("change", (ev) => {
        const target = ev.currentTarget || ev.target;
        this.pickerChoice = (target && target.value) || "";
        // Choosing again disarms a clear that was armed for a different
        // answer than the one now selected.
        if (this.pendingClear) this.disarmClear(picker);
      });
    }
    const cancel = picker.querySelector(".sp-cancel");
    if (cancel) {
      cancel.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const key = this.pickerKey;
        const viaKeyboard = this.pickerViaKeyboard;
        this.closePicker();
        this.host.render();
        // A keyboard user must land back on the row they came from, or they
        // are dropped at the top of the dialog. A mouse user must NOT: the
        // row would light up with a focus ring around a field they have
        // just backed out of, and clicking elsewhere does not always take
        // it off an SVG element again.
        if (viaKeyboard) this.restoreFocus(key);
        else this.blurRow();
      });
    }
    const save = picker.querySelector(".sp-save");
    if (save) {
      const assign = async (ev) => {
        ev.stopPropagation();
        const select = picker.querySelector(".sp-select");
        const key = this.pickerKey;
        const slot = this.openSlot();
        // What Assign will write is the choice the card remembered, not
        // whatever the `<select>` reports. That element is rebuilt on every
        // keystroke of the filter, and reading an answer back out of a
        // control that has just been replaced is the same class of mistake
        // as the one this whole item is about: a slot with a perfectly good
        // sensor in it must never be emptied by the UI's own bookkeeping.
        // `null` means "the user did not choose anything this visit", which
        // is a request to keep what the slot already has.
        const chose = this.pickerChoice;
        const picked = chose === null || chose === undefined ? null : chose;
        const fromDom =
          select && typeof select.value === "string" && select.value
            ? select.value
            : null;
        // An empty `<select>` that the user never touched is the control's
        // own default, not a decision -- and acting on it is precisely the
        // reported bug -- so it degrades to what the slot already holds.
        // Choosing "(not configured)" deliberately still clears, through
        // the confirmation below.
        const entityId =
          picked !== null ? picked
            : fromDom !== null ? fromDom
              : (slot && slot.entity) || "";
        const note = this.host.shadowRoot.querySelector(".setup-result");
        // Assigning nothing to a slot that HAS something is a deletion: it
        // writes the config entry and reloads the integration, and the user
        // usually got here believing they were fixing a slot rather than
        // emptying one. Same pattern as the what-if save -- the button
        // itself becomes the confirmation, since a nested browser prompt
        // inside this modal is easy to miss behind the backdrop.
        if (!entityId && slot && slot.entity && !this.pendingClear) {
          this.pendingClear = true;
          save.textContent = L("setup.confirm_clear");
          save.classList.add("confirm");
          this.note = L("setup.confirm_clear_hint", {
            entity: slot.entity,
            label: slot.label,
          });
          if (note) note.textContent = this.note;
          const foot = picker.querySelector(".sp-note");
          if (foot) foot.textContent = this.note;
          // Let the decision lapse rather than sit armed: a stray second
          // click minutes later must not empty a slot.
          clearTimeout(this.clearTimer);
          this.clearTimer = setTimeout(() => this.disarmClear(picker), 8000);
          return;
        }
        this.cancelPendingClear();
        try {
          const payload = { key, entity_id: entityId };
          if (key === "mixing_valve_target_entity") {
            const box = picker.querySelector(".sp-setpoint");
            const n = box ? Number(box.value) : NaN;
            if (Number.isFinite(n)) payload.manual_setpoint = n;
          }
          await this.host.hass.callService(
            "heatpump_optimizer",
            "assign_entity",
            payload
          );
          this.closePicker();
          // The write reloads the integration, so the topology the card is
          // drawn from is replaced a moment later. Say what happened rather
          // than leaving a diagram that has not caught up yet looking wrong.
          this.note = entityId
            ? L("setup.assigned_reloading", { entity: entityId })
            : payload.manual_setpoint !== undefined
              ? L("setup.setpoint_reloading", { n: payload.manual_setpoint })
              : L("setup.cleared_reloading");
        } catch (err) {
          this.note = L("errors.could_not_assign", {
            err: serviceFailureText(this.host.hass, err),
          });
        }
        this.host.render();
        if (note) note.textContent = this.note || "";
        // Success closed the picker (and the render destroyed the control
        // that had focus): return focus to the row that was assigned. A
        // failure keeps the picker open, and focus with it.
        if (this.pickerKey === null) this.restoreFocus(key);
      };
      save.addEventListener("click", assign);
      // Enter on the select assigns the chosen entity — the picker's one
      // "submit" action, without a Tab trip to the button.
      if (select) {
        select.addEventListener("keydown", (ev) => {
          if (ev.key !== "Enter") return;
          if (ev.preventDefault) ev.preventDefault();
          assign(ev);
        });
      }
    }
  }
}

// ---- LayoutEditor ---------------------------------------------------------
// The layout editor over the setup diagram (v3.16.0, issue #40): the working
// drawing and the baseline Undo returns to, the match against the catalog
// the coordinator publishes (only a key is ever saved, so a drawing cannot
// smuggle in physics the model does not run), the box and pipe gestures,
// the in-place redraw a drag needs, and `apply_topology`. Owns `edit` --
// null means "not editing", so an untouched setup page behaves exactly as
// it did before the editor existed -- and `boxes`, where the last drawing
// put each box. Uses `host.setup` (the diagram, the picker, the note),
// ---- Layout tidy-up (#403) -------------------------------------------------
//
// A recovery affordance: drag positions persist with no column reset. With
// column abscissae fixed the search is each column's internal permutations
// only -- at most 3!·3!·2! = 72 candidates -- so enumerate all of them and
// keep the lowest cost. Deterministic tie-break: enumeration index, never
// randomness or DOM measurement.
//
// cost = w_pipe · (pipe-pair crossings, endpoint-sharing pairs excluded)
//      + w_tank · (pipe-over-tank incidences, the pipe's endpoints excluded)
//      + w_other · (pipe-over-other-box incidences, same exclusion)
//      + w_len · (total pipe length)   [tie-break only]
//
// w_tank = 3 is the smallest integer with w_tank > 2·w_pipe (w_pipe = 1).
// w_other = 2 is a judgement call so tank ordering survives over boxes
// that are not tanks; change one constant if the owner prefers otherwise.
const LAYOUT_W_PIPE = 1;
const LAYOUT_W_TANK = 3;
const LAYOUT_W_OTHER_BOX = 2;
const LAYOUT_W_LENGTH = 1e-4;
const LAYOUT_TANKS = new Set(["buffer_tank", "wood_tank", "dhw_tank"]);
const LAYOUT_COL_X = [16, 260, 504];
const LAYOUT_COL_TOP = 16;
const LAYOUT_COL_GAP = 14;
const LAYOUT_PIPE_SAMPLES = 24;
// The distance one arrow-key press moves a box (viewBox units). Small
// enough that a run of presses still reads as nudging, large enough that
// crossing the diagram does not take dozens of them; the same order of
// magnitude as `layoutCost`'s own column gap.
const LAYOUT_KB_STEP = 8;
/** Every ordering of `items`; one item is a singleton, none is [[]]. */
function layoutPermutations(items) {
  if (!items.length) return [[]];
  if (items.length === 1) return [items];
  const out = [];
  for (let i = 0; i < items.length; i++) {
    const head = items[i];
    const tail = items.slice(0, i).concat(items.slice(i + 1));
    for (const rest of layoutPermutations(tail)) out.push([head, ...rest]);
  }
  return out;
}

/** Polyline for one edge, mirroring `setupSvgHtml`'s `line()`.
 *
 * The mirror is exact because the editor prices the drawing it is making: a
 * pipe that crosses a box or another pipe costs, and the cost is computed on
 * these points. Both the per-place shapes and their insets went with the
 * silhouette vocabulary (R10-UX-SETUP), so a pipe endpoint now sits on the
 * card's own border at `SETUP_INSET` from the bounding box, which is what the
 * renderer draws too.
 */
function layoutPipePolyline(a, b) {
  const colW = SETUP_COL_W;
  if (a.x === b.x) {
    const upper = a.y < b.y ? a : b;
    const lower = a.y < b.y ? b : a;
    const x = a.x + 24;
    return [
      { x, y: upper.y + upper.h - SETUP_INSET },
      { x, y: lower.y + SETUP_INSET },
    ];
  }
  const anchor = (bb) => ({ x: bb.x + colW - SETUP_INSET, y: bb.y + bb.h / 2 });
  const toPt = (bb) => ({ x: bb.x + SETUP_INSET, y: bb.y + bb.h / 2 });
  const f = anchor(a);
  const t = toPt(b);
  const p0 = f;
  const p1 = { x: f.x + 40, y: f.y };
  const p2 = { x: t.x - 40, y: t.y };
  const p3 = t;
  const pts = [];
  for (let i = 0; i <= LAYOUT_PIPE_SAMPLES; i++) {
    const u = i / LAYOUT_PIPE_SAMPLES;
    const omu = 1 - u;
    pts.push({
      x:
        omu * omu * omu * p0.x +
        3 * omu * omu * u * p1.x +
        3 * omu * u * u * p2.x +
        u * u * u * p3.x,
      y:
        omu * omu * omu * p0.y +
        3 * omu * omu * u * p1.y +
        3 * omu * u * u * p2.y +
        u * u * u * p3.y,
    });
  }
  return pts;
}

function layoutSegCross(ax, ay, bx, by, cx, cy, dx, dy) {
  const d1x = bx - ax;
  const d1y = by - ay;
  const d2x = dx - cx;
  const d2y = dy - cy;
  const den = d1x * d2y - d1y * d2x;
  if (Math.abs(den) < 1e-9) return false;
  const t = ((cx - ax) * d2y - (cy - ay) * d2x) / den;
  const u = ((cx - ax) * d1y - (cy - ay) * d1x) / den;
  return t > 1e-9 && t < 1 - 1e-9 && u > 1e-9 && u < 1 - 1e-9;
}

function layoutPolylinesCross(ptsA, ptsB) {
  for (let i = 1; i < ptsA.length; i++) {
    for (let j = 1; j < ptsB.length; j++) {
      const a0 = ptsA[i - 1];
      const a1 = ptsA[i];
      const b0 = ptsB[j - 1];
      const b1 = ptsB[j];
      if (
        layoutSegCross(a0.x, a0.y, a1.x, a1.y, b0.x, b0.y, b1.x, b1.y)
      ) {
        return true;
      }
    }
  }
  return false;
}

function layoutSegHitsRect(x1, y1, x2, y2, rx, ry, rw, rh) {
  const inside = (x, y) =>
    x > rx && x < rx + rw && y > ry && y < ry + rh;
  if (inside(x1, y1) || inside(x2, y2)) return true;
  const rx2 = rx + rw;
  const ry2 = ry + rh;
  const edges = [
    [rx, ry, rx2, ry],
    [rx2, ry, rx2, ry2],
    [rx2, ry2, rx, ry2],
    [rx, ry2, rx, ry],
  ];
  for (const [ex1, ey1, ex2, ey2] of edges) {
    if (layoutSegCross(x1, y1, x2, y2, ex1, ey1, ex2, ey2)) return true;
  }
  return false;
}

function layoutPolylineHitsRect(pts, box) {
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1];
    const b = pts[i];
    if (layoutSegHitsRect(a.x, a.y, b.x, b.y, box.x, box.y, box.w, box.h)) {
      return true;
    }
  }
  return false;
}

function layoutPolylineLength(pts) {
  let len = 0;
  for (let i = 1; i < pts.length; i++) {
    len += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
  }
  return len;
}

/** Weighted crossing cost for one box layout and edge list. */
function layoutCost(boxes, edges) {
  const byPlace = new Map(boxes.map((b) => [b.place, b]));
  const pipes = [];
  for (const e of edges) {
    const from = e[0];
    const to = e[1];
    const a = byPlace.get(from);
    const b = byPlace.get(to);
    if (!a || !b) continue;
    pipes.push({ from, to, pts: layoutPipePolyline(a, b) });
  }
  let cost = 0;
  for (let i = 0; i < pipes.length; i++) {
    for (let j = i + 1; j < pipes.length; j++) {
      const pi = pipes[i];
      const pj = pipes[j];
      if (
        pi.from === pj.from ||
        pi.from === pj.to ||
        pi.to === pj.from ||
        pi.to === pj.to
      ) {
        continue;
      }
      if (layoutPolylinesCross(pi.pts, pj.pts)) cost += LAYOUT_W_PIPE;
    }
  }
  for (const pipe of pipes) {
    for (const box of boxes) {
      if (box.place === pipe.from || box.place === pipe.to) continue;
      if (layoutPolylineHitsRect(pipe.pts, box)) {
        cost += LAYOUT_TANKS.has(box.place) ? LAYOUT_W_TANK : LAYOUT_W_OTHER_BOX;
      }
    }
  }
  for (const pipe of pipes) {
    cost += LAYOUT_W_LENGTH * layoutPolylineLength(pipe.pts);
  }
  return cost;
}

/** Best in-column ordering; returns `{ place: [x, y], … }`. */
function layoutArrange(boxes, edges) {
  const cols = [[], [], []];
  for (const b of boxes) {
    const c = b.col;
    if (c >= 0 && c < 3) cols[c].push(b);
  }
  const perms = cols.map((col) => layoutPermutations(col));
  let bestCost = Infinity;
  let bestIdx = Infinity;
  let bestPositions = null;
  let idx = 0;
  for (const col0 of perms[0]) {
    for (const col1 of perms[1]) {
      for (const col2 of perms[2]) {
        const ordered = [col0, col1, col2];
        const candidate = [];
        for (let col = 0; col < 3; col++) {
          let y = LAYOUT_COL_TOP;
          for (const b of ordered[col]) {
            candidate.push({
              place: b.place,
              col,
              w: b.w,
              h: b.h,
              x: LAYOUT_COL_X[col],
              y,
            });
            y += b.h + LAYOUT_COL_GAP;
          }
        }
        const cost = layoutCost(candidate, edges);
        if (cost < bestCost || (cost === bestCost && idx < bestIdx)) {
          bestCost = cost;
          bestIdx = idx;
          bestPositions = {};
          for (const b of candidate) bestPositions[b.place] = [b.x, b.y];
        }
        idx++;
      }
    }
  }
  return bestPositions || {};
}

// `host.plan`, `host.hass`, `host.shadowRoot` and `host.render()`.
// PR 7 of #136.
class LayoutEditor {
  constructor(host) {
    this.host = host;
    this.edit = null;
    // Where the last drawing put each box, in viewBox units, so a drop can be
    // tested against real geometry instead of guessing from the event target.
    this.boxes = [];
    this.onDown = this.onDown.bind(this);
    this.onMove = this.onMove.bind(this);
    this.onUp = this.onUp.bind(this);
    this.onClick = this.onClick.bind(this);
    this.onKeyDown = this.onKeyDown.bind(this);
  }

  /** True while the layout editor is open. */
  editing() {
    return !!(this.edit && this.edit.active);
  }

  /** True when there is an edit worth writing: a change, and a layout to
   * name it. Either alone is not something to offer to save. */
  saveable() {
    const ed = this.edit;
    return !!(ed && ed.active && ed.match && ed.dirty);
  }

  /** True when there is something to take back: a change made since the
   * editor opened. An untouched drawing already IS the layout in use, so
   * Undo would do nothing and must not pretend otherwise. */
  undoable() {
    const ed = this.edit;
    return !!(ed && ed.active && ed.dirty && ed.baseline);
  }

  /** A position map copied down to its coordinate pairs. */
  copyPositions(positions) {
    const out = {};
    for (const key of Object.keys(positions || {})) {
      const at = positions[key];
      out[key] = Array.isArray(at) ? at.slice() : at;
    }
    return out;
  }

  /** The editor's own controls: the toggle, Save, and the verdict line.
   *
   * Offered only when the coordinator publishes a catalog. Without one there
   * is nothing to validate a drawing against, and an editor that could not
   * tell a supported layout from an invented one is exactly the "diagram that
   * lies about the physics" this feature exists to end.
   */
  barHtml(topo) {
    // Saving a drawing is `apply_topology`, an admin action: a non-admin gets
    // no editor to open.
    if (!isAdmin(this.host.hass) && !this.editing()) return "";
    // An editor already open keeps its toggle even if the catalog goes away
    // under it (an integration downgrade mid-session); a bar that vanished
    // would leave the editor open with no way out of it.
    if (
      (!Array.isArray(topo.catalog) || !topo.catalog.length) &&
      !this.editing()
    ) {
      return "";
    }
    const ed = this.edit;
    const active = this.editing();
    const match = active && ed.match ? ed.match : null;
    return `
      <div class="layout-bar">
        <button type="button" class="layout-edit-toggle${active ? " on" : ""}"
          aria-pressed="${active}">${
            active ? esc(L("setup.done_editing")) : esc(L("setup.edit_layout"))
          }</button>
        ${
          active
            ? `<button type="button" class="layout-save"${
                this.saveable() ? "" : ` disabled="disabled"`
              }>${esc(L("setup.save_layout"))}</button>`
            : ""
        }
        ${
          active
            ? `<button type="button" class="layout-undo"${
                this.undoable() ? "" : ` disabled="disabled"`
              } title="${esc(L("setup.undo_layout_aria"))}"
              aria-label="${esc(L("setup.undo_layout_aria"))}">${
                esc(L("setup.undo_layout"))
              }</button>`
            : ""
        }
        ${
          active
            ? `<button type="button" class="layout-tidy"
              title="${esc(L("setup.tidy_layout_aria"))}"
              aria-label="${esc(L("setup.tidy_layout_aria"))}">${
                esc(L("setup.tidy_layout"))
              }</button>`
            : ""
        }
        ${
          active
            ? `<span class="layout-verdict${match ? " match" : ""}"
                 role="status">${esc((ed && ed.verdict) || "")}</span>`
            : ""
        }
      </div>`;
  }

  /** Wire the editor's controls and the diagram's pointer gestures.
   *
   * The buttons take listeners directly because `refresh()` never
   * rebuilds them; only the canvas's contents are replaced mid-edit, and its
   * listeners live on the wrapper, which survives.
   */
  attach(root) {
    const toggle = root.querySelector(".layout-edit-toggle");
    if (toggle) {
      toggle.addEventListener("click", (ev) => {
        stop(ev);
        this.toggle();
      });
    }
    const save = root.querySelector(".layout-save");
    if (save) {
      // Returns the promise so a caller (and the tests) can await the call.
      save.addEventListener("click", (ev) => {
        stop(ev);
        return this.save();
      });
    }
    const undo = root.querySelector(".layout-undo");
    if (undo) {
      // A plain <button>, so the browser already turns Enter and Space into
      // this same click; nothing keyboard-specific is needed here.
      undo.addEventListener("click", (ev) => {
        stop(ev);
        this.undo();
      });
    }
    const tidy = root.querySelector(".layout-tidy");
    if (tidy) {
      tidy.addEventListener("click", (ev) => {
        stop(ev);
        this.tidy();
      });
    }
    const canvas = root.querySelector(".setup-canvas");
    if (!canvas) return;
    canvas.addEventListener("pointerdown", this.onDown);
    canvas.addEventListener("pointermove", this.onMove);
    canvas.addEventListener("pointerup", this.onUp);
    canvas.addEventListener("pointerleave", this.onUp);
    canvas.addEventListener("click", this.onClick);
    // The keyboard twin of onDown/onMove/onUp/onClick above. It lives on the
    // wrapper for the same reason those do: `refresh()` replaces the
    // canvas's contents on every edit, and a listener on an element that
    // gets thrown away would go with it.
    canvas.addEventListener("keydown", this.onKeyDown);
  }

  /** Open the editor on the published layout, or close it, discarding. */
  toggle() {
    if (this.editing()) {
      // Cancel discards. Nothing was written, so keeping the working set on
      // screen would show a system that does not exist.
      this.edit = null;
    } else {
      const topo = this.host.plan.attrRaw("setup_topology", null) || {};
      const positions =
        topo.positions && typeof topo.positions === "object"
          ? topo.positions
          : {};
      // One reading of the published layout, copied out twice: the working
      // set the user draws on, and the baseline Undo goes back to. Both are
      // deep copies down to the individual edge and position pairs, so no
      // edit can reach through a shared array into the other copy.
      const snapshot = () => ({
        edges: (Array.isArray(topo.edges) ? topo.edges : []).map((e) => [
          e[0],
          e[1],
        ]),
        positions: this.copyPositions(positions),
      });
      const working = snapshot();
      this.edit = {
        active: true,
        edges: working.edges,
        positions: working.positions,
        // The layout Undo restores: the one in force when the editor opened,
        // taken now rather than re-read from `setup_topology` at undo time.
        // The integration republishes the topology on its own schedule, so a
        // late read could hand back a different layout than the one the user
        // started from -- and "back to where I was" is the whole promise of
        // the button. A snapshot cannot be swapped underneath them.
        baseline: snapshot(),
        drag: null,
        // The keyboard twin of `drag`: the place Enter armed while wiring a
        // connection with no pointer, or null when nothing is armed.
        kbConnectFrom: null,
        match: null,
        invalid: [],
        verdict: "",
        // Nothing has been drawn yet, so there is nothing to save. Without
        // this, Save is lit the moment the editor opens and offers to write
        // the layout the system already has.
        dirty: false,
      };
      this.evaluate();
    }
    // Editing suppresses click-to-assign, so a picker left open would be
    // unreachable behind the diagram.
    this.host.setup.closePicker();
    this.host.render();
  }

  /** Match the working edge set against the catalog, and say what it is.
   *
   * Sets `match` (the entry Save would store, or null), `invalid` (the drawn
   * edges no near layout has, drawn as rejected pipes) and `verdict` (one
   * line for the page). Matching is exact: a nearly-right graph is a graph
   * the model would nearly honour.
   */
  evaluate() {
    const ed = this.edit;
    if (!ed) return;
    const topo = this.host.plan.attrRaw("setup_topology", null) || {};
    const catalog = Array.isArray(topo.catalog) ? topo.catalog : [];
    const drawn = new Set(ed.edges.map(edgeKey));
    const equals = (set) =>
      set.size === drawn.size && [...drawn].every((k) => set.has(k));

    let match = null;
    let sameButUnusable = null;
    let nearest = null;
    let nearestSet = null;
    let nearestDiff = null;
    for (const entry of catalog) {
      const set = new Set((entry.edges || []).map(edgeKey));
      if (equals(set)) {
        if (entry.valid) match = match || entry;
        else sameButUnusable = sameButUnusable || entry;
      }
      let diff = 0;
      for (const k of set) if (!drawn.has(k)) diff++;
      for (const k of drawn) if (!set.has(k)) diff++;
      // Ties go to the earlier catalog entry, which is the order the
      // integration lists them in -- stable, so the same drawing always gets
      // the same explanation.
      if (nearestDiff === null || diff < nearestDiff) {
        nearest = entry;
        nearestSet = set;
        nearestDiff = diff;
      }
    }

    if (match) {
      ed.match = match;
      ed.invalid = [];
      ed.verdict = L("setup.verdict_match", { label: match.label });
      return;
    }
    ed.match = null;
    if (sameButUnusable) {
      // The drawing IS a known layout; what fails is the configuration, so
      // the requirement is the only useful thing to say. No pipe is at
      // fault, so none is marked. A catalog from before the field existed
      // ships no requirement, and interpolating undefined here is exactly
      // the "needs: undefined" bug from the user's #40 report — degrade to
      // a sentence that at least says which side is at fault.
      ed.invalid = [];
      const req = sameButUnusable.requirement;
      const label = sameButUnusable.label;
      ed.verdict =
        sameButUnusable.selectable === false
          ? req
            ? L("setup.verdict_req", { label, requirement: req })
            : L("setup.verdict_not_modelled", { label })
          : req
            ? L("setup.verdict_needs", { label, requirement: req })
            : L("setup.verdict_cannot_store", { label });
      return;
    }
    if (!nearest) {
      ed.invalid = [];
      ed.verdict = L("setup.no_catalog");
      return;
    }
    const extra = [...drawn].filter((k) => !nearestSet.has(k));
    const missing = [...nearestSet].filter((k) => !drawn.has(k));
    ed.invalid = extra;
    const parts = [L("setup.verdict_no_match", { label: nearest.label })];
    if (extra.length) {
      parts.push(
        L("setup.verdict_extra_edges", {
          edges: extra.map(edgeLabel).join("; "),
        })
      );
    }
    if (missing.length) {
      parts.push(
        L("setup.verdict_missing_edges", {
          edges: missing.map(edgeLabel).join("; "),
        })
      );
    }
    ed.verdict = parts.join(" ");
  }

  /** Redraw only what an edit changes.
   *
   * A full `_render` per pointer move would rebuild the shadow root dozens of
   * times a second and take the drag's own listeners with it -- the same
   * reason the plan lanes refresh in place.
   */
  refresh() {
    const root = this.host.shadowRoot;
    if (!root) return;
    const topo = this.host.plan.attrRaw("setup_topology", null);
    const canvas = root.querySelector(".setup-canvas");
    if (canvas && topo && Array.isArray(topo.slots)) {
      // A keyboard move or connect redraws the canvas the same way a drag's
      // pointermove does, and `canvas.innerHTML =` below throws away
      // whichever element the focus ring was on -- silently dropping the
      // keyboard user back at the top of the page after every arrow key.
      // Re-find the same box or pipe by its data attribute (its element is
      // gone, but the place or edge name it stood for is not) and refocus
      // it once the new markup is in.
      const active = root.activeElement;
      const focusedPlace =
        active && canvas.contains(active) ? (active.dataset || {}).place : null;
      const focusedEdge =
        active && canvas.contains(active) ? (active.dataset || {}).edge : null;
      const drawn = this.host.setup.svg(topo, { editing: this.editing(), edit: this.edit });
      this.boxes = drawn.boxes;
      canvas.innerHTML = drawn.html;
      if (focusedPlace || focusedEdge) {
        const selector = focusedPlace
          ? `.setup-box[data-place="${focusedPlace}"]`
          : `.setup-pipe[data-edge="${focusedEdge}"]`;
        const again = canvas.querySelector(selector);
        if (again && typeof again.focus === "function") again.focus();
      }
    }
    const ed = this.edit;
    const verdict = root.querySelector(".layout-verdict");
    if (verdict) {
      verdict.textContent = (ed && ed.verdict) || "";
      if (verdict.classList) {
        verdict.classList.toggle("match", !!(ed && ed.match));
      }
    }
    const save = root.querySelector(".layout-save");
    if (save) save.disabled = !this.saveable();
    const undo = root.querySelector(".layout-undo");
    if (undo) undo.disabled = !this.undoable();
  }

  /** Pointer client coordinates as viewBox units on the setup diagram. */
  point(ev) {
    const root = this.host.shadowRoot;
    const svg = root && root.querySelector(".setup-svg");
    if (!svg || !svg.getBoundingClientRect || !ev) return null;
    const rect = svg.getBoundingClientRect();
    if (!rect || !rect.width) return null;
    // The diagram keeps its aspect ratio (`width: 100%; height: auto`), so a
    // single scale relates both axes; measuring y against the measured height
    // would skew every drop test further down the page.
    const scale = SETUP_W / rect.width;
    return {
      x: (ev.clientX - rect.left) * scale,
      y: (ev.clientY - rect.top) * scale,
    };
  }

  /** The box under a point, in viewBox units, or null. */
  boxAt(x, y) {
    const boxes = this.boxes || [];
    for (let i = boxes.length - 1; i >= 0; i--) {
      const b = boxes[i];
      if (x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) return b;
    }
    return null;
  }

  onDown(ev) {
    const ed = this.edit;
    if (!ed || !ed.active) return;
    const pt = this.point(ev);
    if (!pt) return;
    // A new gesture cancels any click still owed from the last one. The click
    // after a drag that ended on a slot row is stopped by the row's own
    // handler, so the flag would otherwise survive and eat the next real
    // click -- the one asking for a pipe to be removed.
    ed.suppressClick = false;
    let data = (ev.target && ev.target.dataset) || {};
    if (!data.port && this.host.shadowRoot.elementFromPoint) {
      // Browser input routing can hit-test a pointerdown against a
      // frame-old layout (observed with synthesized input; touch rides the
      // same compositor path), so a down that claims the bare svg at a
      // port's coordinates would silently become a box drag. Re-test
      // against the live DOM before deciding what the gesture is.
      const live = this.host.shadowRoot.elementFromPoint(ev.clientX, ev.clientY);
      if (live && live.dataset && live.dataset.port) data = live.dataset;
    }
    if (data.port && data.place) {
      // A connection in the making. It is only a proposal until it lands on
      // another box, so nothing is added here.
      ed.drag = { kind: "edge", from: data.place, x: pt.x, y: pt.y };
    } else {
      const box = this.boxAt(pt.x, pt.y);
      if (!box) return;
      ed.drag = {
        kind: "box",
        place: box.place,
        dx: pt.x - box.x,
        dy: pt.y - box.y,
      };
    }
    stop(ev);
    if (ev.preventDefault) ev.preventDefault();
  }

  onMove(ev) {
    const ed = this.edit;
    if (!ed || !ed.active || !ed.drag) return;
    const pt = this.point(ev);
    if (!pt) return;
    ed.drag.moved = true;
    if (ed.drag.kind === "box") {
      // Cosmetic only: a position never changes an edge, and therefore never
      // changes which layout the drawing matches.
      ed.positions[ed.drag.place] = [
        Math.round(pt.x - ed.drag.dx),
        Math.round(pt.y - ed.drag.dy),
      ];
      ed.dirty = true;
    } else {
      ed.drag.x = pt.x;
      ed.drag.y = pt.y;
    }
    this.refresh();
  }

  onUp(ev) {
    const ed = this.edit;
    if (!ed || !ed.active || !ed.drag) return;
    const drag = ed.drag;
    ed.drag = null;
    if (drag.kind === "edge") {
      const pt = this.point(ev) || { x: drag.x, y: drag.y };
      const box = this.boxAt(pt.x, pt.y);
      // A pipe from a box to itself is not a pipe; a release over nothing
      // abandons the proposal, which is how a drag is cancelled.
      if (box && box.place !== drag.from) {
        this.addEdge(drag.from, box.place);
      }
    }
    // The browser synthesises a click after pointerup, and on the diagram
    // that click would land on whatever the drag ended over -- removing the
    // pipe the user just drew.
    if (drag.moved) ed.suppressClick = true;
    this.evaluate();
    this.refresh();
  }

  onClick(ev) {
    const ed = this.edit;
    if (!ed || !ed.active) return;
    if (ed.suppressClick) {
      ed.suppressClick = false;
      stop(ev);
      return;
    }
    const data = (ev.target && ev.target.dataset) || {};
    const edge = data.edge || data.hitEdge;
    if (!edge) return;
    stop(ev);
    this.removeEdge(edge);
  }

  /** The keyboard route onto onDown/onMove/onUp/onClick above (D4-s1-04):
   * a focused pipe is removed the same way a click removes it, and a
   * focused box is moved with the arrow keys and connected with Enter --
   * the two gestures a pointer drag does in one motion, split into two
   * keystrokes because a keyboard has no drag.
   *
   * A connection is: focus the source box, press Enter (arms it, `pending`
   * true below), Tab to another box, press Enter again (connects the two).
   * Enter on the armed box a second time, or Escape, disarms it without
   * connecting anything.
   */
  onKeyDown(ev) {
    const ed = this.edit;
    if (!ed || !ed.active) return;
    const target = ev.target;
    const data = (target && target.dataset) || {};
    if (data.edge) {
      if (ev.key !== "Enter" && ev.key !== " " &&
          ev.key !== "Delete" && ev.key !== "Backspace") {
        return;
      }
      if (ev.preventDefault) ev.preventDefault();
      stop(ev);
      this.removeEdge(data.edge);
      return;
    }
    if (!data.place || !target.classList ||
        !target.classList.contains("setup-box")) {
      return;
    }
    const place = data.place;
    if (ev.key === "Escape") {
      if (!ed.kbConnectFrom) return;
      if (ev.preventDefault) ev.preventDefault();
      stop(ev);
      ed.kbConnectFrom = null;
      this.refresh();
      return;
    }
    if (ev.key === "Enter" || ev.key === " ") {
      if (ev.preventDefault) ev.preventDefault();
      stop(ev);
      const pending = ed.kbConnectFrom;
      if (!pending) {
        ed.kbConnectFrom = place;
      } else if (pending === place) {
        // Arming the same box again is how a keyboard user cancels: there
        // is no second gesture, unlike a drag, that a release over empty
        // space already gives for free.
        ed.kbConnectFrom = null;
      } else {
        ed.kbConnectFrom = null;
        this.addEdge(pending, place);
        this.evaluate();
      }
      this.refresh();
      return;
    }
    const dx = ev.key === "ArrowLeft" ? -LAYOUT_KB_STEP
      : ev.key === "ArrowRight" ? LAYOUT_KB_STEP : 0;
    const dy = ev.key === "ArrowUp" ? -LAYOUT_KB_STEP
      : ev.key === "ArrowDown" ? LAYOUT_KB_STEP : 0;
    if (!dx && !dy) return;
    const box = (this.boxes || []).find((b) => b.place === place);
    if (!box) return;
    if (ev.preventDefault) ev.preventDefault();
    stop(ev);
    // Cosmetic only, same as a drag's onMove: an arrow key never changes
    // which edges are drawn, so it can't change which layout the drawing
    // matches (`evaluate()` reads edges, not positions).
    ed.positions[place] = [box.x + dx, box.y + dy];
    ed.dirty = true;
    this.refresh();
  }

  addEdge(from, to) {
    const ed = this.edit;
    if (!ed) return;
    if (ed.edges.some((e) => e[0] === from && e[1] === to)) return;
    // The same pipe drawn backwards is the same pipe. Keeping both would
    // match no catalog entry and read as a bug in the editor rather than a
    // second connection.
    ed.edges = ed.edges.filter((e) => !(e[0] === to && e[1] === from));
    ed.edges.push([from, to]);
    ed.dirty = true;
  }

  removeEdge(name) {
    const ed = this.edit;
    if (!ed) return;
    const before = ed.edges.length;
    ed.edges = ed.edges.filter((e) => edgeKey(e) !== name);
    if (ed.edges.length !== before) ed.dirty = true;
    this.evaluate();
    this.refresh();
  }

  /** Take the drawing back to the layout the editor opened on.
   *
   * The way out of a half-finished rearrangement that is not worth saving.
   * Cancel already discards, but it also closes the editor, so starting
   * over meant reopening it; this restores the same starting point and
   * leaves the user where they are, still editing.
   *
   * Restoring is a revert to the baseline, not a step backwards through a
   * history: what was asked for is the layout in force, and one button that
   * always lands there is worth more here than a stack that has to be
   * unwound to reach it.
   */
  undo() {
    const ed = this.edit;
    if (!this.undoable()) return;
    // Copied out of the baseline rather than handed over: a later drag
    // writes into these, and the baseline has to survive to serve a second
    // Undo.
    ed.edges = ed.baseline.edges.map((e) => [e[0], e[1]]);
    ed.positions = this.copyPositions(ed.baseline.positions);
    // A gesture still in flight belongs to the drawing that just went away:
    // its pointerup would land an edge nobody asked for, or drop a box at a
    // position the restore had already taken back.
    ed.drag = null;
    ed.suppressClick = false;
    ed.kbConnectFrom = null;
    ed.dirty = false;
    this.evaluate();
    // The in-place redraw, not `_render`: a full rebuild would replace the
    // bar and take the focus off the Undo button the keyboard just pressed.
    this.refresh();
  }

  /** Re-stack every box in its column at the lowest crossing cost.
   *
   * Positions only: edges and the matched layout key are untouched, so
   * Save stays available whenever it was before. The search is exhaustive
   * over in-column permutations (at most 72), not a heuristic.
   */
  tidy() {
    const ed = this.edit;
    if (!ed || !ed.active) return;
    const arranged = layoutArrange(this.boxes, ed.edges);
    ed.positions = arranged;
    ed.dirty = true;
    this.refresh();
  }

  /** Store the matched layout key and the box positions.
   *
   * Only the key travels: the service re-derives the edges from it, so a
   * drawing can never smuggle in physics the model does not implement. A
   * rejection is reported on the page and leaves the editor open, because
   * the drawing is the user's work and losing it is not a way to say no.
   */
  async save() {
    const ed = this.edit;
    if (!this.saveable()) return;
    if (!this.host.hass || typeof this.host.hass.callService !== "function") return;
    const note = this.host.shadowRoot.querySelector(".setup-result");
    const label = ed.match.label;
    try {
      await this.host.hass.callService("heatpump_optimizer", "apply_topology", {
        layout: ed.match.key,
        positions: ed.positions,
      });
      // The write reloads the integration, so the topology the card draws
      // from is replaced a moment later; say so rather than leaving a
      // diagram that has not caught up looking wrong.
      this.host.setup.note = L("setup.saved_reloading", { label });
      this.edit = null;
    } catch (err) {
      this.host.setup.note = L("errors.could_not_save_layout", {
        err: serviceFailureText(this.host.hass, err),
      });
    }
    this.host.render();
    if (note) note.textContent = this.host.setup.note || "";
  }
}

// ---- The card config ------------------------------------------------------
// What `setConfig` accepts, validated the way Lovelace expects: a descriptive,
// localized error for anything malformed, and every default filled in.
function parseConfig(config) {
  if (config === null || typeof config !== "object") {
    throw new Error(L("errors.cfg_not_object"));
  }
  const cfg = { ...DEFAULTS, ...config };

  if (typeof cfg.space_entity !== "string" || !cfg.space_entity.includes(".")) {
    throw new Error(L("errors.cfg_space_entity"));
  }
  if (typeof cfg.dhw_entity !== "string" || !cfg.dhw_entity.includes(".")) {
    throw new Error(L("errors.cfg_dhw_entity"));
  }
  if (typeof cfg.solar_entity !== "string" || !cfg.solar_entity.includes(".")) {
    throw new Error(L("errors.cfg_solar_entity"));
  }
  if (typeof cfg.what_if !== "boolean") {
    throw new Error(L("errors.cfg_what_if"));
  }
  if (typeof cfg.show_stats !== "boolean") {
    throw new Error(L("errors.cfg_show_stats"));
  }
  if (typeof cfg.show_boost !== "boolean") {
    throw new Error(L("errors.cfg_show_boost"));
  }
  const hours = Number(cfg.hours);
  // The bound the message states and the editor's number selector pins
  // (`min: 1` in `_schema`). R7-D5-02 (#1458): `hours <= 0` admitted 0.5,
  // which `errors.cfg_hours` called invalid and the editor could neither
  // produce nor correct.
  if (!Number.isFinite(hours) || hours < 1 || hours > 168) {
    throw new Error(L("errors.cfg_hours"));
  }
  cfg.hours = hours;
  if (cfg.title !== undefined && typeof cfg.title !== "string") {
    throw new Error(L("errors.cfg_title"));
  }
  if (cfg.series !== undefined) {
    if (typeof cfg.series !== "object" || cfg.series === null) {
      throw new Error(L("errors.cfg_series"));
    }
    for (const k of Object.keys(cfg.series)) {
      if (!SERIES_DEFS.some((s) => s.key === k)) {
        throw new Error(L("errors.cfg_series_unknown", { k }));
      }
      if (typeof cfg.series[k] !== "boolean") {
        throw new Error(L("errors.cfg_series_visibility", { k }));
      }
    }
  }
  return cfg;
}

// ===========================================================================
// The card element, and the contract its collaborators get.
//
// This class is being taken apart (dev/archive/plans/plan-card-decomposition.md): each
// feature -- the plan source, the chart, the zoom window, the slot lanes,
// the what-if panel, the setup page, the dialog -- leaves as a collaborator
// that is handed THIS object and may use only what is listed here:
//
//   host.hass, host.config     the Lovelace inputs
//   host.shadowRoot            the DOM it renders into
//   host.plan                  PlanSource: the plan sensors, what they publish
//   host.view                  ViewWindow: the pan/zoom window over the plan
//   host.legend                Legend: the series chips and which are hidden
//   host.dialog                ExpandedDialog: the enlarged view and its pages
//   host.manual                ManualPlan: today's slot draft, its bounds and cost
//   host.lanes                 LaneEditor: the lanes, the drag, the slot menu
//   host.whatIf                WhatIfPanel: the schedule editor and simulator
//   host.setup                 SetupPage: the diagram, the picker, the note
//   host.layoutEditor          LayoutEditor: the drawing, its match, its gestures
//   host.histSource            HistorySource: the recorded past behind the pan-back
//
// Every name above is an OWN PROPERTY of a custom element that Lovelace also
// writes to. `hui-card` assigns `hass`, `config`, `preview`, `editMode` and
// `layout` straight onto the card, so a collaborator called `layout` was
// silently replaced by Lovelace's value the moment the card was placed on a
// dashboard -- and only the expanded view read it, so the card looked
// perfect until it was expanded (v6.2.13 to v6.3.3). Hence `layoutEditor`.
// A new collaborator needs a name Lovelace will never assign; when in doubt,
// suffix it.
//   host.geomAt(i)             one chart copy's lane geometry; the last one without i
//   host.render()              rebuild, keeping the render signature
//   host.renderForced()        rebuild and forget it (the next hass redraws)
//   host.suppressNextClick()   the next card click is the tail of a gesture
//
// A collaborator never reaches into a sibling except through the ones
// named in its own header comment, and the graph is acyclic: plan → view →
// legend → dialog → manual → lanes → whatIf → setup → layout, each using
// only earlier ones. What is left on the element is the Lovelace contract,
// the render cycle and its composition; the test suite drives the
// collaborators directly, and a ratchet in tests/card.mjs keeps it so.
// ===========================================================================
class HeatpumpOptimizerCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    // The collaborators (dev/archive/plans/plan-card-decomposition.md), in dependency
    // order. Each is handed this element and uses only the host contract.
    this.plan = new PlanSource(this);
    this.view = new ViewWindow(this);
    this.legend = new Legend(this);
    this.dialog = new ExpandedDialog(this);
    this.manual = new ManualPlan(this);
    this.lanes = new LaneEditor(this);
    this.whatIf = new WhatIfPanel(this);
    this.setup = new SetupPage(this);
    this.layoutEditor = new LayoutEditor(this);
    // The recorded past behind the plan chart (the pan-back request). It
    // depends only on the plan source's entity resolution and the host's
    // hass/renderForced, and the host mediates between it and the view: no
    // arrow between it and view, so the graph stays a chain.
    this.histSource = new HistorySource(this);
    // The boost row (R11-OWNER-BOOST-DURATION): reads the plan source only.
    this.boostStrip = new BoostStrip(this);
    this._config = null;
    this._hass = null;
    this._sig = null;
    // Whether the score breakdown panel is open (#2). Instance state, not
    // DOM state, so it survives the shadow-root rebuild every refresh does.
    this._scoreOpen = false;
    // Which headline folds are open (R10-CARD-COLLAPSE): closed by default,
    // instance state for the same reason as `_scoreOpen`.
    this._folds = { narrative: false, whynow: false };
    // Away tick the user just made, until hass confirms the switch entity.
    // Undefined means follow the entity. Without this the picker waits on
    // a plan-sensor hass update that may be half an hour away.
    this._awayOptimisticActive = undefined;
    // The last build's series, and the chart's hover geometry.
    this._series = [];
    this._plot = null;
    // The shared-band <pattern> ids handed out during one render (#141).
    this._patternSeq = 0;
    this._resizeObserver = null;
    this._suppressClick = false;
    // The lane geometry the pan gesture and the slot lanes hit-test against,
    // published by `_chartBlock` from what `renderChart` returns while the
    // lanes are on; null otherwise. One per chart copy, in the order
    // `chartSvgs` finds them (inline, then expanded), because the compact
    // chart's font floor and its margins differ from the dialog's (#138);
    // `_geom` is the last one drawn, for the readers that need only the
    // window, which every copy shares.
    this._geoms = [];
    this._geom = null;
    // The width each chart copy's markup was built for, in the same order,
    // so a render that guessed can be told from one that measured (D4-01).
    this._chartWidthUsed = [];
    // And the width the setup diagram was built for; undefined until a
    // render actually draws it, so the refit stays off its page (D4-01).
    this._setupWidthUsed = undefined;
    this._refitting = false;
    // The chart's last measured rectangle, a hover fallback.
    this._svgRect = null;
    this._onPointerMove = this._onPointerMove.bind(this);
    this._onPointerLeave = this._onPointerLeave.bind(this);
    this._onCardClick = this._onCardClick.bind(this);
    this._onExpandClick = this._onExpandClick.bind(this);
  }

  // ---- Lovelace contract -------------------------------------------------

  setConfig(config) {
    const cfg = parseConfig(config);
    this._config = cfg;
    this.legend.hidden = this.legend.load(cfg);
    this._sig = null; // force re-render on next hass
    if (this._hass) this._maybeRender(true);
  }

  set hass(hass) {
    this._hass = hass;
    // The frontend's language rides on the hass object; keep the dictionary
    // in step before anything renders. `_signature` includes the language,
    // so a switch re-renders even when the data has not changed.
    setLanguage(hass && hass.language);
    // The frontend loads an integration's `exceptions` translations only
    // when asked, and `serviceFailureText` reads them through
    // `hass.localize`: ask once per language, before any service can fail.
    if (hass && typeof hass.loadBackendTranslation === "function" &&
        this._exceptionsLang !== hass.language) {
      this._exceptionsLang = hass.language;
      Promise.resolve(hass.loadBackendTranslation("exceptions", "heatpump_optimizer"))
        .catch(() => {});
    }
    this._maybeRender(false);
  }

  get hass() {
    return this._hass;
  }

  /** The validated config, read-only: what `setConfig` accepted. */
  get config() {
    return this._config;
  }

  /** The lane geometry of the chart copy at `index` (inline 0, expanded 1),
   * or, with no index or none for that copy, the last one drawn -- whose
   * window is every copy's window, which is all the edit bounds read. Null
   * while the lanes are off. */
  geomAt(index) {
    return (index === undefined ? null : this._geoms[index]) || this._geom;
  }

  getCardSize() {
    return 8;
  }

  static getStubConfig() {
    return {
      type: `custom:${CARD_TAG}`,
      space_entity: DEFAULTS.space_entity,
      dhw_entity: DEFAULTS.dhw_entity,
    };
  }

  /** The visual editor, defined in this same file (no build step, no lazy
   * chunk to fetch). Home Assistant awaits the return value, so returning
   * the element directly is part of the contract. */
  static getConfigElement() {
    return document.createElement(EDITOR_TAG);
  }

  connectedCallback() {
    if (typeof ResizeObserver !== "undefined" && !this._resizeObserver) {
      this._resizeObserver = new ResizeObserver(() => {
        this._cacheRect();
        // D4-01 (#256): a width change is a RE-RENDER, not just a cache
        // refresh. The rendered font is a function of the width the chart is
        // drawn at, and this callback used to refresh the rect and stop --
        // so a card whose first paint happened at width 0 kept that paint's
        // 3.70 px axis text until the plan sensor next updated, which is
        // half an hour by default.
        this._refitCharts();
      });
      try {
        this._resizeObserver.observe(this);
      } catch (e) {
        /* ignore */
      }
    }
    // Lovelace hands a card its config and its data BEFORE placing it
    // (`setConfig`, `hass`, append), so the first paint happens with no
    // width to floor against. Being attached is itself the width change
    // that fixes it -- and on hosts without a ResizeObserver this is the
    // only chance to notice.
    this._refitCharts();
  }

  /** Re-render when a chart, or the setup diagram, is not drawn at the
   * width its last render assumed (D4-01, #256).
   *
   * The font floor, the margin scale and the lane band are all functions of
   * the rendered width, and the rendered width is only knowable after the
   * chart has been laid out -- so one corrective pass follows every render
   * and every resize. The setup diagram's row-target floor is the same
   * shape: its markup is built before its canvas is in the document, and
   * the pass that had no width to convert with (0) is corrected here. The
   * setup check runs only when a render actually drew the diagram
   * (`_setupWidthUsed` a number), so a closed dialog costs nothing.
   * `_refitting` bounds this to exactly one: the corrective render cannot
   * ask for another, so this can never loop however the host responds to
   * the new markup.
   */
  _refitCharts() {
    if (this._refitting) return;
    if (!this._config || !this._hass || !this.shadowRoot) return;
    // A drag owns the DOM until it lets go; rebuilding under it would drop
    // the gesture. The lanes' own commit re-renders when it ends, and the
    // layout editor's commit redraws its diagram in place -- the redraw
    // re-measures, so a floor left stale by a mid-drag width change is
    // corrected there rather than under the pointer.
    if (this.lanes && (this.lanes.drag || this.lanes.gesture)) return;
    if (this.layoutEditor && this.layoutEditor.edit && this.layoutEditor.edit.drag) {
      return;
    }
    let drifted = false;
    for (let i = 0; i < this._chartWidthUsed.length && !drifted; i++) {
      const assumed = this._chartWidthUsed[i];
      if (assumed === undefined) continue;
      const actual = chartWidthPx(this, i === 1);
      if (!actual) continue;
      drifted = Math.abs(actual - assumed) > CHART_WIDTH_EPS_PX;
    }
    if (!drifted && this._setupWidthUsed !== undefined) {
      const actual = setupWidthPx(this);
      drifted = !!actual && Math.abs(actual - this._setupWidthUsed) > CHART_WIDTH_EPS_PX;
    }
    if (!drifted) return;
    this._refitting = true;
    try {
      this._render();
    } finally {
      this._refitting = false;
    }
  }

  /** Everything attached OUTSIDE this card's own shadow root.
   *
   * `_render` replaces the shadow root wholesale, so anything inside it dies
   * with the rebuild and needs no help. The slot menu's Escape handler does
   * not: it is parked on the DOCUMENT, because a mouse-opened menu leaves
   * focus on the chart and the menu element never sees the key. Two paths
   * used to drop the menu without dropping the handler -- a plan refresh,
   * which happens on the coordinator's schedule rather than the user's, and
   * the card being removed from the dashboard, which leaked one listener per
   * card visit for the lifetime of the page.
   *
   * One method, called from both, rather than two lists that agree today.
   */
  _teardown() {
    this.lanes.teardown();
  }

  disconnectedCallback() {
    // Nothing of this card may outlive it on the document.
    this._teardown();
    // A slot drag or a pan in flight parked handlers on `window`, and the
    // edge auto-pan and a pending redraw would keep rendering into a
    // detached shadow root (#137).
    this.lanes.disconnect();
    this.view.disconnect();
    // A history fetch in flight belongs to this card; landing it after the
    // disconnect would render into the same detached root.
    this.histSource.disconnect();
    // Nor the boost row's countdown tick or a tap waiting for its switch.
    this.boostStrip.disconnect();
    // A modal dialog left open would outlive the card in the top layer.
    if (this.dialog.expanded) this.dialog.closeQuietly();
    // A pending what-if solve, or an armed save confirmation, must not
    // survive the card (see WhatIfPanel.disconnect).
    this.whatIf.disconnect();
    // Nor an armed "clear this slot" confirmation in the entity picker.
    this.setup.cancelPendingClear();
    if (this._resizeObserver) {
      try {
        this._resizeObserver.disconnect();
      } catch (e) {
        /* ignore */
      }
      this._resizeObserver = null;
    }
  }

  // ---- persistence -------------------------------------------------------

  // ---- data extraction ---------------------------------------------------

  _signature() {
    const cfg = this._config;
    const spId = this.plan.resolveEntity("space");
    const dhwId = this.plan.resolveEntity("dhw");
    const solarId = this.plan.resolveEntity("solar");
    const space = this.plan.stateOf(spId);
    const dhw = this.plan.stateOf(dhwId);
    const solar = this.plan.stateOf(solarId);
    const spFc = this.plan.forecast(spId);
    const dhwFc = this.plan.forecast(dhwId);
    const solarFc = this.plan.forecast(solarId);
    return [
      spId,
      dhwId,
      solarId,
      cfg.hours,
      cfg.title,
      space ? space.last_updated : "-",
      space ? space.state : "-",
      dhw ? dhw.last_updated : "-",
      dhw ? dhw.state : "-",
      solar ? solar.last_updated : "-",
      spFc ? spFc.length : -1,
      dhwFc ? dhwFc.length : -1,
      solarFc ? solarFc.length : -1,
      this.legend.signature(),
      // A language switch or a currency change redraws text without any
      // plan data changing, so both belong in the signature.
      ACTIVE_LANG,
      this.plan.currency(),
      // The headline reads its own sensors; leaving them out would freeze
      // the row at whatever the first render saw. The tile row reads the
      // indoor sensor and the clock, and the pill the clock (R9-UI-3).
      headlineSignature(this.plan, this._config, indoorState(this), Date.now()),
      statusSignature(this.plan, Date.now()),
      // The advisor inbox reads its own sensors (R9-UX-2).
      advisorSignature(this.plan),
      // The Health page reads its own sensors, and its "ago" figures move
      // with the clock while it is open (R9-UX-3).
      healthSignature(this.plan, this.dialog.expanded && this.dialog.activePage() === "health" ? Date.now() : 0),
      JSON.stringify([this._debug || null, !!this._debugArmed]),
      JSON.stringify(this.plan.attrRaw("wood_fuel", null)),
      this.plan.awaySignature(),
      this.boostStrip.signature(),
      // A dark-mode toggle redraws the whatif result colours (D4-s1-01)
      // without any plan data changing.
      !!(this._hass && this._hass.themes && this._hass.themes.darkMode),
    ].join("|");
  }

  _maybeRender(force) {
    if (!this._config || !this._hass) return;
    const sig = this._signature();
    if (!force && sig === this._sig) return;
    // A newly published plan replaces the slot draft unless the user is part
    // way through rearranging it (see ManualPlan.onPlanRefresh).
    this.manual.onPlanRefresh();
    this._sig = sig;
    this._render();
  }

  // ---- render idioms -----------------------------------------------------

  /** Rebuild the shadow root, keeping the render signature.
   *
   * The unforced form. A redraw the user caused -- a zoom, a pan, a slot
   * edit -- leaves `_sig` alone, so the next `hass` still compares against
   * the last plan it saw and `_maybeRender` does not throw away a clean
   * draft for a refresh that brought no new plan. */
  render() {
    this._render();
  }

  /** Rebuild and forget the signature, so the next `hass` re-renders too:
   * something outside the plan data changed what the card shows (a
   * toggled series, an edited draft, the dialog opening or closing). */
  renderForced() {
    this._sig = null;
    this._render();
  }

  /** The next click on the card is the tail of a gesture -- a pan or a slot
   * drag ends with a click on the chart -- and must not open the expanded
   * view. One-shot; `_onCardClick` consumes it. */
  suppressNextClick() {
    this._suppressClick = true;
  }

  // ---- rendering ---------------------------------------------------------

  /** The card's display title: the configured one, or the localized default. */
  _title() {
    const t = this._config && this._config.title;
    return t !== undefined ? t : L("header.default_title");
  }

  // ---- headline stats ----------------------------------------------------

  _render() {
    // Before anything else: the rebuild below destroys the slot menu's
    // element but not the Escape listener it parked on the document.
    this._teardown();
    // The dialog body scrolls now, and `_render` replaces the whole shadow root
    // on every plan refresh -- which happens on the coordinator's schedule, not
    // the user's. Without carrying the offset across the rebuild the panel would
    // jump back to the top by itself every few minutes, mid-edit.
    this.dialog.saveScroll(this.shadowRoot);
    const built = this._buildSeries();
    this._series = built.series;
    this._geoms = [];
    // Pattern ids start over every render, so the markup a render produces
    // depends on nothing that happened before it (#141).
    this._patternSeq = 0;

    const anyData = this._series.some((s) => s.hasData);

    // D4-s1-01: HA's dark mode is `hass.themes.darkMode`, a profile setting
    // the user can flip independently of the OS's own light/dark preference
    // -- so this is read here in JS rather than left to a CSS
    // `prefers-color-scheme` media query, which would answer the OS
    // question instead and disagree with the card's actual (light or dark)
    // background on either mismatch.
    const darkMode = !!(this._hass && this._hass.themes && this._hass.themes.darkMode);
    const style = cardStyleBlock(darkMode);

    // Which page an expanded dialog opens on. Decided here, where `anyData`
    // is known, and only while the dialog is actually open, so a tab the user
    // chose themselves is never overridden by a later refresh.
    this.dialog.pickDefaultPage(anyData);
    const savingsTile =
      this.dialog.expanded && this.dialog.activePage() === "savings";
    // The series chips and their dashed-line notes are the expanded view's
    // alone (R10-CARD-COLLAPSE, owner 2026-11-09): the folded card shows the
    // chart as the saved toggles leave it, and the dialog's Plan page is
    // where they change.

    // The setup page is drawn from configuration alone: `sensor.py` publishes
    // `setup_topology` with no plan at all, saying so in as many words --
    // "the card's setup page should not need a solve to draw". Gating the
    // only way in on plan data made the one page that can say WHICH sensor is
    // missing reachable only after a solve the missing sensor was preventing.
    const topo = this.plan.attrRaw("setup_topology", null);
    const anySetup = !!(topo && Array.isArray(topo.slots) && topo.slots.length);
    // An install with genuinely nothing published stays as it was: no plan
    // and no topology is nothing to expand to, and the diagnostics below are
    // the whole answer.
    const expandable = anyData || anySetup;

    // Each render re-records which width each copy was built for; a closed
    // dialog must not leave last time's number behind (D4-01). The setup
    // diagram's canvas lives on its dialog page, so a closed dialog leaves
    // its width undefined there too, and the refit stays off that page.
    this._chartWidthUsed = [];
    this._setupWidthUsed = undefined;

    let body;
    if (savingsTile) {
      body = "";
      this._plot = null;
      this._geom = null;
      this._geoms = [];
    } else if (!anyData) {
      body = this.plan.noPlanHtml();
      this._plot = null;
      // And the lane geometry with it (#142): a stale one would let the edit
      // floor and a pointer hit-test answer against a chart that is not there.
      this._geom = null;
      this._geoms = [];
    } else {
      body = this._chartBlock(built, false);
    }

    // The tile and headline rows: on the card, and again on top of the
    // dialog's plan page, which otherwise showed the chart without them.
    const stats =
      tilesHtml(this.plan, this._config, indoorState(this), Date.now()) +
      headlineHtml(this.plan, this._config, { score: this._scoreOpen, ...this._folds });
    // The boost row sits between the tiles and the chart, and on the dialog's
    // plan page after the away strip; "" with no boost switch.
    const boost = this.boostStrip.html(Date.now());

    // The dialog is a sibling of ha-card, not a child, so a click inside it
    // never bubbles into the card's own open-on-click handler. Rendered
    // whenever the card believes it is expanded: a flag that draws nothing is
    // the state the Setup tab was unreachable behind.
    let dialog = "";
    if (this.dialog.expanded) {
      const page = this.dialog.activePage();
      // The hidden page is genuinely unrendered, not `display: none`:
      // `getBoundingClientRect()` returns zeroes for a hidden element, so
      // `timeAtClientX` would compute garbage drag times rather than fail.
      const body =
        page === "setup"
          ? this._setupPageHtml()
          : page === "savings"
            ? this._savingsPageHtml()
            : page === "advisor"
              ? advisorPageHtml(this)
              : page === "health"
              ? healthPageHtml(this)
              : anyData
                ? `${stats}${this.plan.awayStripHtml()}${this.boostStrip.html(Date.now(), "dlg-")}${this._chartBlock(built, true)}${this.whatIf.html()}`
                : this.plan.noPlanHtml();
      dialog = this.dialog.html({
        title: this._title(),
        pill: healthPillHtml(this.plan),
        legend: page === "plan" && anyData ? this.legend.html(this._series, "dlg-") : "",
        body,
      });
    }

    // The rebuild below replaces the <dialog> element wholesale (see
    // ExpandedDialog.resetFontMemo).
    this.dialog.resetFontMemo();

    this.shadowRoot.innerHTML = `
      <ha-card class="${expandable ? "clickable" : ""}">
        ${style}
        <div class="header">
          <div class="head-main">
            ${DUSK_MARK}
            <span class="title">${esc(this._title())}</span>
            ${statusPillHtml(statusPill(this.plan, Date.now()))}
          </div>
          ${
            expandable
              ? `<button type="button" class="expand" title="${esc(
                  L("header.enlarge")
                )}"
                   aria-label="${esc(L("header.enlarge_chart"))}">${EXPAND_ICON}</button>`
              : ""
          }
        </div>
        ${stats}${boost}
        ${body}
      </ha-card>
      ${dialog}
    `;

    this._attachChartEvents(this.shadowRoot);

    const expandBtn = this.shadowRoot.querySelector(".expand");
    if (expandBtn) expandBtn.addEventListener("click", this._onExpandClick);

    // The score stat's click toggles the breakdown panel (#2). stopPropagation
    // matters: the card's own open-on-click handler sits on ha-card and would
    // otherwise swallow the toggle into "open the expanded dialog", which is
    // exactly the wrong response to a click that asks "what does 5/100 mean".
    // The card's score and the plan page's copy toggle the same panel.
    for (const scoreStat of this.shadowRoot.querySelectorAll('[data-stat="score"]')) {
      scoreStat.setAttribute("role", "button");
      scoreStat.setAttribute("tabindex", "0");
      scoreStat.setAttribute(
        "aria-label", `${L("headline.score")} — ${L("headline.score_click_hint")}`
      );
      scoreStat.addEventListener("click", (ev) => {
        ev.stopPropagation();
        this._scoreOpen = !this._scoreOpen;
        this._render();
      });
      scoreStat.addEventListener("keydown", (ev) => {
        if (ev.key !== "Enter" && ev.key !== " ") return;
        ev.preventDefault();
        ev.stopPropagation();
        this._scoreOpen = !this._scoreOpen;
        this._render();
      });
    }

    // The headline folds (R10-CARD-COLLAPSE): native buttons, so Enter and
    // Space arrive as this click. stopPropagation for the same reason as the
    // score's; focus goes back to the rebuilt copy of the header pressed.
    const heads = [...this.shadowRoot.querySelectorAll("[data-fold]")];
    heads.forEach((foldHead, i) => {
      foldHead.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const key = foldHead.getAttribute("data-fold");
        this._folds = { ...this._folds, [key]: !this._folds[key] };
        this._render();
        const again = [...this.shadowRoot.querySelectorAll("[data-fold]")][i];
        if (again && typeof again.focus === "function") again.focus();
      });
    });

    const card = this.shadowRoot.querySelector("ha-card");
    if (card && expandable) card.addEventListener("click", this._onCardClick);
    if (card) this.boostStrip.bind(card);

    this.dialog.sync(this.shadowRoot, {
      // The page inside is the host's: the setup page's own wiring, and its
      // status line re-applied after the rebuild.
      attachBody: (dlg) => {
        this.plan.bindAwayStrip(dlg);
        this.boostStrip.bind(dlg);
        this.layoutEditor.attach(dlg);
        this.setup.attach(dlg, { layoutEditing: () => this.layoutEditor.editing() });
        this.setup.applyNote(dlg);
        attachAdvisorPage(this, dlg);
        attachSetupAssistant(this, dlg);
      },
      // Leaving the setup page abandons a half-made assignment rather than
      // keeping a picker open behind the chart.
      onPageChange: () => {
        this.setup.closePicker();
        this._render();
      },
    });
    this._cacheRect();
    // The width this render assumed is only checkable now that the markup
    // is in the document (D4-01). One corrective pass, no loop.
    this._refitCharts();
  }
  /** Chart markup plus the tooltip that belongs to it.
   *
   * The tooltip lives inside the wrapper rather than beside it so that the two
   * copies of the chart, inline and expanded, each own theirs. Positioning it
   * against the wrapper also removes a dependency on `ha-card` happening to be
   * a positioned ancestor.
   */
  _chartBlock(built, expanded) {
    // #1495: read once and passed in, so both the dimmed traces and the label
    // agree on the same value rather than each re-reading the plan sensor.
    const spaceBlocked = !!this.plan.attrRaw("space_blocked", false);
    // The measured indoor temperature for the corner "now" reading, or null
    // while the sensor has no live value. The indoor sensor is the upper floor
    // in two-zone mode and the room otherwise (both written from one read), so
    // a single reading is the measured counterpart to the house/upper traces.
    const nowTemp = indoorValue(indoorState(this));
    const { svg, plot, geom, viewH } = renderChart(built, {
      expanded,
      spaceBlocked,
      nowTemp,
      // Recorded as it is read, so `_refitCharts` can compare what
      // this render assumed against what the browser then did (D4-01).
      measuredWidth: () => {
        const w = chartWidthPx(this, expanded);
        this._chartWidthUsed[expanded ? 1 : 0] = w;
        return w;
      },
      laneCount: () =>
        this.manual.laneSpecs().length + (this.plan.showWoodLane() ? 1 : 0),
      priceUnit: this.plan.priceUnit(),
      estimatedFrom: this.plan.estimatedPricesFrom(),
      actionRuns: () => this.histSource.actionRuns(),
      quietRuns: () => {
        const fc = this.plan.forecast(this.plan.resolveEntity("space")) || [];
        return quietRunsFromActions(fc, this.plan.attrRaw("quiet_actions", null));
      },
      editing: this.manual.enabled(),
      title: this._title(),
      now: Date.now(),
      // The lanes hit-test against the geometry they are drawn into, so
      // it is published before the overlay draws, not after the chart
      // returns -- and per copy, so the inline chart's lanes are drawn and
      // redrawn with the inline chart's font and margins (#138).
      overlay: (g) => {
        this._geom = g;
        this._geoms[expanded ? 1 : 0] = g;
        return this.lanes.laneGroupInner(g);
      },
      // The labels' own layer, above the series (#935) -- same recorded
      // geometry, same ordering contract as `overlay`.
      overlayLabels: (g) => this.lanes.laneLabelGroupInner(g),
      // Unique per chart within this render: with the dialog open two charts
      // render into one shadow root, and ids resolve within the shadow tree,
      // so a per-card, per-render sequence is all that is needed (#141).
      nextPatternId: () => `hpoShared${++this._patternSeq}`,
    });
    this._plot = plot;
    this._geom = geom;
    this._geoms[expanded ? 1 : 0] = geom;
    // The controls overlay the chart rather than sitting under it: the expanded
    // dialog budgets its height from a fixed guess at how tall the chrome is
    // (item 26), and a new row of buttons would eat straight into that budget.
    // They come BEFORE the svg in the markup although they paint over its top
    // edge: the svg ends in the lane strip's focusable slot targets, and Tab
    // follows the markup, so controls after it sent focus from the bottom of
    // the chart back up to its top (#1522).
    const chart = `${this.view.controlsHtml()}${svg}`;
    const pannable = this.view.adjustable() ? " pannable" : "";
    // `.chartwrap.big` sizes the chart from a fixed aspect ratio, so the
    // expanded editor's added lane band (D4-02) has to travel with it or the
    // svg would be squeezed back into the plot's shape.
    const ratio =
      expanded && viewH && viewH !== VIEW_H
        ? ` style="aspect-ratio:${VIEW_W} / ${Number(viewH.toFixed(2))}"`
        : "";
    // The space-blocked banner sits beside the wood alert, above the chart,
    // so the dimmed traces carry their reason without crowding the plot.
    const spaceBlockedHtml = spaceBlocked
      ? `<div class="space-blocked-alert" role="status">${esc(
          L("plan.space_blocked")
        )}</div>`
      : "";
    return `${this.plan.woodAlertHtml()}${spaceBlockedHtml}${this.histSource.noteHtml()}<div class="chartwrap${expanded ? " big" : ""}${pannable}"${ratio}>${chart}
      <div class="tooltip" hidden></div></div>`;
  }

  /** Item 33: the configured system as a picture, with live values in place.
   *
   * Drawn from the `setup_topology` attribute the plan sensors publish --
   * the same description the options flow's overview renders, emitted by the
   * coordinator so the two can never disagree. Live readings come straight
   * from `hass.states`, which is fresher than anything routed through the
   * coordinator and free.
   *
   * Static inline SVG, hand-written like the rest of the card: no build
   * step, no dependencies. Composed here from `setup` (the diagram, the
   * picker) and `layout` (the editor's bar and its working drawing).
   */
  _savingsPageHtml() {
    const st = this.plan.statEntity("_plan_monthly_savings");
    const rows = st && st.attributes && Array.isArray(st.attributes.savings_months)
      ? st.attributes.savings_months
      : [];
    if (!rows.length) {
      // The one empty-state shape the no-plan, setup and advisor pages
      // use (H3c).
      return `<div class="empty">${esc(L("savings.empty"))}</div>`;
    }
    // The rows come from the monthly savings sensor, so the unit they are
    // denominated in is that sensor's own declaration -- the rule the
    // headline reads through, and the one a card-config `currency:` must not
    // override (R7-D4-03, #1456).
    const cur = savingsUnit(this.plan, "_plan_monthly_savings");
    // R9-UX-6: the closed month's receipt and yesterday's replay come first;
    // the table of every month below them is unchanged.
    // The reference has no wood: on a house with wood configured every saving
    // the page states, the receipt's and the table's, says how firewood's cost
    // counts, by its own month row's saving_wood_cost (owner ruling, 2026-12-02).
    const drawn = `${receiptHtml(st, rows, cur)}${replayHtml(st, cur)}`;
    const top = drawn ? `<style>${RECEIPT_CSS}</style>${drawn}` : "";
    const money = (n) => (finiteNum(n) ? n.toFixed(2) : "—");
    const pct = (n) => (finiteNum(n) ? `${n.toFixed(0)}%` : "—");
    const amount = (n) => (finiteNum(n) ? Math.abs(n) : 0);
    // Scaled to the biggest month in the table, so the bar answers "compared
    // with the others" rather than against a figure the reader cannot see. A
    // table where nothing was saved has no biggest and draws no bar, which is
    // also what keeps this off a division by zero.
    const biggest = rows.reduce((n, r) => Math.max(n, amount(r.savings_sek)), 0);
    const mag = (n) => {
      const w = biggest > 0 ? (amount(n) / biggest) * 100 : 0;
      const neg = finiteNum(n) && n < 0;
      return `<span class="sv-mag${neg ? " neg" : ""}" style="width:${w.toFixed(1)}%"></span>`;
    };
    const tr = (row) => {
      const est = row.estimated
        ? ` <span class="savings-est">${esc(L("savings.estimated"))}</span>`
        : "";
      const old = row.old_basis
        ? ` <span class="savings-est savings-old">${esc(L("savings.old_basis"))}</span>`
        : "";
      const floor = row.below_meter_floor
        ? ` <span class="savings-est savings-floor">${esc(L("savings.below_meter_floor"))}</span>`
        : "";
      const fuelBadges = [["wood", "savings-wood"], ["hybrid", "savings-hybrid"]]
        .map(([s, cls]) => row[`saving_${s}_cost`] === "not_counted"
          ? ` <span class="savings-est ${cls}">${esc(L(`savings.${s}_not_counted`))}</span>`
          : "")
        .join("");
      return `<tr class="${row.estimated ? "estimated" : ""}">
        <td>${esc(String(row.month || ""))}${est}${old}${floor}${fuelBadges}</td>
        <td class="num">${money(row.baseline_sek)}</td>
        <td class="num">${money(row.actual_sek)}</td>
        <td class="num">${mag(row.savings_sek)}<span class="sv-val">${money(row.savings_sek)}</span></td>
        <td class="num">${pct(row.savings_pct)}</td>
      </tr>`;
    };
    // The currency is named once per column rather than once per cell: it is
    // the same unit down the whole column, and repeating it is what pushed
    // the decimal points out of line.
    const head = (key) => `${esc(L(key))} (${esc(cur)})`;
    // One note per label the rows carry, each month badged by its own.
    const fuelNotes = [["wood", "savings-wood-note"], ["hybrid", "savings-floor-note savings-hybrid-note"]]
      .flatMap(([s, cls]) => ["estimated", "not_counted"]
        .filter((cost) => rows.some((r) => r && r[`saving_${s}_cost`] === cost))
        .map((cost) => `<div class="${cls}">${esc(L(sourceNoteKey({ [`saving_${s}_cost`]: cost }, s)))}</div>`))
      .join("");
    // R10-SAV-METER-FLOOR: a month withheld under the meter floor says why.
    const floorNote = rows.some((r) => r && r.below_meter_floor)
      ? `<div class="savings-floor-note">${esc(L("savings.meter_floor_note"))}</div>`
      : "";
    return `${top}<table class="savings-table">
      <thead><tr>
        <th>${esc(L("savings.col_month"))}</th>
        <th class="num">${head("savings.col_baseline")}</th>
        <th class="num">${head("savings.col_actual")}</th>
        <th class="num">${head("savings.col_savings")}</th>
        <th class="num">${esc(L("savings.col_pct"))}</th>
      </tr></thead>
      <tbody>${rows.map(tr).join("")}</tbody>
    </table>${fuelNotes}${floorNote}`;
  }

  // The sensor advisor page's renderer and wiring live at module level
  // (advisorPageHtml / attachAdvisorPage): the host's own-member ratchet
  // exists to push exactly this kind of page renderer out to a
  // collaborator shape.

  _setupPageHtml() {
    const topo = this.plan.attrRaw("setup_topology", null);
    if (!topo || !Array.isArray(topo.slots)) {
      return `<div class="setup-page"><div class="empty">
        ${L("setup.not_published")}</div></div>`;
    }
    const editing = this.layoutEditor.editing();
    const drawn = this.setup.svg(topo, { editing, edit: this.layoutEditor.edit });
    this.layoutEditor.boxes = drawn.boxes;
    // The svg lives in a wrapper of its own so an edit can redraw the diagram
    // without rebuilding the page around it: the pointer handlers are attached
    // to the wrapper, and a drag that replaced its own listeners mid-gesture
    // would drop the pointer.
    return `<div class="setup-page${editing ? " editing" : ""}">
      ${this.layoutEditor.barHtml(topo)}
      ${this.setup.tankBarHtml(topo)}
      <p class="setup-dest">${esc(L("setup.configure_dest",
        { find: L("setup.page_find_setting") }))}</p>
      <div class="setup-canvas">${drawn.html}</div>
      ${this.setup.pickerHtml(topo)}
      <div class="setup-hint">${
        editing ? L("setup.editing_hint") : L("setup.assign_hint")
      }</div>
      <div class="setup-result" role="status"></div>
      ${setupAssistantHtml(this)}</div>`;
  }

  // ---- The layout editor (v3.16.0, issue #40) ----------------------------
  //
  // Free-form graphs are never stored. The editor is a drawing surface whose
  // only output is a catalog KEY: after every change the working edge set is
  // matched against the catalog the coordinator published for THIS
  // configuration, and Save is enabled only when it equals an entry the
  // configuration could actually run. Anything else is drawn as a rejection
  // with the reason on the page, which is the whole point -- a diagram that
  // cannot be wrong about the physics.


  /** Wire hover and legend handling for every chart in a root. */
  _attachChartEvents(root) {
    this.legend.attach(root);

    chartSvgs(root).forEach((svg) => {
      svg.addEventListener("mousemove", this._onPointerMove);
      svg.addEventListener("mouseleave", this._onPointerLeave);
      svg.addEventListener("touchmove", this._onPointerMove, { passive: true });
      svg.addEventListener("touchend", this._onPointerLeave);
    });

    this.view.attach(root);
    this.whatIf.attach(root);
    this.manual.attach(root);
    this.lanes.attach(root);
  }



  // ---- interaction -------------------------------------------------------

  _onCardClick(ev) {
    // Ignore clicks that a control has already handled, and text selection.
    if (ev && ev.defaultPrevented) return;
    // A pan ends with a click on the chart. Without this, dragging the plan
    // sideways would open the expanded view every time the drag finished.
    if (this._suppressClick) {
      this._suppressClick = false;
      return;
    }
    const sel = this.shadowRoot && this.shadowRoot.getSelection
      ? this.shadowRoot.getSelection()
      : null;
    if (sel && String(sel).length) return;
    this.dialog.open();
  }

  _onExpandClick(ev) {
    if (ev && typeof ev.stopPropagation === "function") ev.stopPropagation();
    this.dialog.open();
  }

  _cacheRect() {
    const svg = chartSvgs(this.shadowRoot)[0];
    if (svg && typeof svg.getBoundingClientRect === "function") {
      this._svgRect = svg.getBoundingClientRect();
    }
    this.dialog.scaleFont();
  }

  _onPointerLeave(ev) {
    const wrap = ev && ev.currentTarget ? wrapOf(ev.currentTarget, this.shadowRoot) : null;
    const roots = wrap ? [wrap] : [this.shadowRoot];
    for (const root of roots) {
      if (!root) continue;
      const cross = root.querySelector(".crosshair");
      if (cross) cross.setAttribute("visibility", "hidden");
      const tt = root.querySelector(".tooltip");
      if (tt) tt.hidden = true;
    }
  }

  _onPointerMove(ev) {
    if (!this._plot) return;
    const isLowerModelled = () => this.plan.lowerFloorModelled();
    const svg = ev && ev.currentTarget;
    if (!svg || typeof svg.getBoundingClientRect !== "function") return;
    const wrap = wrapOf(svg, this.shadowRoot);
    const rect = svg.getBoundingClientRect() || this._svgRect;
    if (!rect || !rect.width) return;

    let clientX;
    if (ev.touches && ev.touches.length) clientX = ev.touches[0].clientX;
    else clientX = ev.clientX;
    if (clientX === undefined) return;

    const vbX = ((clientX - rect.left) / rect.width) * VIEW_W;
    const { plotL, plotR, plotT, plotB, windowStart, windowEnd, scaleX } =
      this._plot;
    if (vbX < plotL || vbX > plotR) {
      this._onPointerLeave();
      return;
    }
    const span = windowEnd - windowStart || 1;
    const t = windowStart + ((vbX - plotL) / (plotR - plotL)) * span;

    const { rows, snapT } = tooltipRows(this._series, t, {
      seriesUnit: (s) => this.plan.seriesUnit(s),
      isLowerModelled,
      actionMode: (tt) => this.histSource.modeAt(tt),
    });
    const snapX = snapT === null ? vbX : scaleX(snapT);
    if (!rows.length) {
      this._onPointerLeave();
      return;
    }

    const scope = wrap || this.shadowRoot;
    const cross = scope.querySelector(".crosshair");
    if (cross) {
      cross.setAttribute("x1", snapX);
      cross.setAttribute("x2", snapX);
      cross.setAttribute("y1", plotT);
      cross.setAttribute("y2", plotB);
      cross.setAttribute("visibility", "visible");
    }

    const tt = scope.querySelector(".tooltip");
    if (tt) {
      const plan = this.plan;
      tt.innerHTML = tooltipHtml(rows, idleWhyHtml(rows, {
        space: plan.forecastOf("space"),
        dhw: plan.forecastOf("dhw"),
        dhwMin: plan.attr("dhw_min_temperature", null),
        priceUnit: plan.priceUnit(),
      }));
      tt.hidden = false;
      fitWhy(tt, rect.height - 16);
      const leftPx = clientX - rect.left;
      // Clamped to the chart, both edges. Flipping to the left of the pointer
      // past 60 % of the width assumed a 160 px box; a wider one (a long
      // reason line, a shared-step sentence, a chart in the expanded dialog)
      // still ran off the right-hand side and over the card beside it. Measure
      // the box that actually exists, and keep its right edge inside the plot.
      // `offsetWidth` is 0 before layout and absent in the test DOM, hence the
      // fallback to the width this placement was originally written for.
      //
      // R9-UX-1: it flips past mid-width by its own measured width, so the
      // box never covers the crosshair it describes; `fitWhy` above keeps it
      // inside the chart vertically.
      const ttWidth = tt.offsetWidth || 160;
      const place =
        leftPx > rect.width * 0.5 ? leftPx - ttWidth - 14 : leftPx + 14;
      const rightLimit = Math.max(0, rect.width - ttWidth - 4);
      tt.style.left = `${Math.min(Math.max(0, place), rightLimit)}px`;
      // The tooltip is positioned against its own chart wrapper, so a
      // small inset keeps it clear of the plot frame in both views.
      tt.style.top = `8px`;
    }
  }

  /** The series for the current forecasts and window. The one step the
   * host does between two pure functions: `view.apply` narrows the default
   * window to whatever the user has panned or zoomed to (a no-op until they
   * touch a control) and records its limits, and the series are cut to what
   * is actually on screen. */
  _buildSeries() {
    const cfg = this._config;
    const plan = this.plan;
    const spFc = plan.forecast(plan.resolveEntity("space")) || [];
    const rawDhw = plan.forecast(plan.resolveEntity("dhw")) || [];
    // The irradiance sensor publishes its own horizon. Its timestamps are
    // already interval *starts* — `_solar_forecast_view` converts Open-Meteo's
    // end-of-interval stamps on the way out — so they must not be shifted again.
    const solarFc = plan.forecast(plan.resolveEntity("solar")) || [];
    // Window from the published series, then overlay. Prepending at wall-clock
    // now before this would drop a historical fixture out of [now, now+hours].
    const dw = defaultWindow(spFc, rawDhw, cfg.hours, Date.now());
    const dhwSt = plan.stateOf(plan.resolveEntity("dhw"));
    const dhwAttrs = (dhwSt && dhwSt.attributes) || {};
    // Display order (#1260): the resolved per-day schedule the plan was
    // actually made against when per-day overrides are in force, else the
    // configured spec, else the plan's flat reading. The resolved spec is
    // day-aware like the configured one, so the band keeps following each
    // timestamp's own weekday across midnight; the what-if editor still
    // reads `dhw_windows_spec` alone, because it saves what it shows.
    const windowsSpec =
      typeof dhwAttrs.dhw_windows_resolved === "string" &&
      dhwAttrs.dhw_windows_resolved.trim()
        ? dhwAttrs.dhw_windows_resolved
        : typeof dhwAttrs.dhw_windows_spec === "string" &&
            dhwAttrs.dhw_windows_spec.trim()
          ? dhwAttrs.dhw_windows_spec
          : dhwAttrs.dhw_windows;
    const dhwFc = overlayDhwDisplay(rawDhw, {
      probe: plan.statNumber("_dhw_temperature"),
      now: Date.now(),
      windowMin: plan.attr("dhw_min_temperature", DHW_MIN_FALLBACK),
      windowsSpec,
    });
    // `view.apply()` narrows the default window to whatever the user has
    // panned or zoomed to, and is a no-op until they touch a control -- so
    // the untouched card renders exactly as before. Filtering then happens
    // against the visible window, which is what keeps the value axis scaled
    // to what is actually on screen. Still a host seam because the tests
    // call `_buildSeries()` for exactly this side effect.
    //
    // The history bound rides along: the recorded past extends the floor
    // the view may be panned left to, and the chunks the entered window
    // needs are fetched on THIS build -- the pan itself caused the render,
    // so nothing fetches until a pan actually enters the past.
    const view = this.view.apply(
      dw.start,
      dw.end,
      dw.dataEnd,
      this.histSource.leftBound()
    );
    this.histSource.ensure(view.start, dw.start);
    // The overlays: measured samples riding the plan's own series. While
    // any are loaded, the forecasts are cut at the live edge -- the plan's
    // own first steps can predate now (the payload a solve publishes
    // starts at the solve), and a forecast sample left of the seam would
    // collide with the measured one at the same instant.
    const hist = this.histSource.overlays();
    const cut = (fc) => {
      if (!hist) return fc;
      return fc.filter((p) => {
        const t = parseStamp(p);
        return t === null || t >= dw.start - 1;
      });
    };
    const built = buildSeries({
      spFc: hist ? [...pastOfPlan(hist.space, spFc), ...cut(spFc)] : spFc,
      dhwFc: hist ? [...pastOfPlan(hist.dhw, rawDhw), ...cut(dhwFc)] : dhwFc,
      solarFc: hist ? [...pastOfPlan(hist.solar, solarFc), ...cut(solarFc)] : solarFc,
      windowStart: view.start,
      windowEnd: view.end,
      hidden: this.legend.hidden,
      zoomed: this.view.zoomed,
    });
    // Panned into the recorded past, the axes also span the live window's
    // plan (renderChart): one scale across the pan, so the past reads on
    // the scales the plan beside it uses (tvofi, 2026-09-26).
    if (hist && view.start < dw.start) {
      built.scaleWith = buildSeries({
        spFc: cut(spFc), dhwFc: cut(dhwFc), solarFc: cut(solarFc),
        windowStart: dw.start, windowEnd: dw.end,
        hidden: this.legend.hidden, zoomed: this.view.zoomed,
      }).series;
    }
    if (displayWindows(windowsSpec).length) {
      const s = built.series.find((x) => x.key === "dhw_temp");
      if (s) s.dhwBandFloored = true;
    }
    // The actioned chip must not read "no data" while the mode band draws
    // under it: on an install without the power attribute the band IS the
    // series, so it is the band that decides the chip.
    if (hist && this.histSource.actionRuns().length) {
      const s = built.series.find((x) => x.key === "actioned");
      if (s) s.hasData = true;
    }
    const quietRuns = quietRunsFromActions(
      spFc,
      plan.attrRaw("quiet_actions", null)
    );
    for (const run of quietRuns) {
      if (run.end <= view.start || run.start >= view.end) continue;
      const key = run.action === "off" ? "quiet_off" : "quiet_silent";
      const s = built.series.find((x) => x.key === key);
      if (s) s.hasData = true;
    }
    return built;
  }

}

// A custom element name can only be claimed once per page. If an older copy of
// this card is still registered as a Lovelace resource -- typically a manual
// install left behind under /local/, or a browser holding a cached file -- it
// claims the name first and this file is then loaded but ignored. That failure
// is completely silent, and looks exactly like an upgrade that did nothing, so
// say so loudly and record which version actually won.
// Exposed so the editing model can be exercised without a browser.
HeatpumpOptimizerCard.slots = SlotModel;

// ---- The visual config editor ---------------------------------------------
//
// Returned by `getConfigElement`. Built on Home Assistant's own `ha-form`,
// which supplies the selectors (entity pickers, toggles, number boxes) and the
// theming for free; this element only owns the schema, the current values and
// the `config-changed` contract. Same file as the card on purpose: one
// resource, no build step, no lazy chunk that can 404 independently.

// Currencies offered by the dropdown; `custom_value` keeps any other ISO code
// typeable, so the list only needs to cover the likely ones.
const EDITOR_CURRENCIES = [
  "SEK", "EUR", "NOK", "DKK", "GBP", "USD", "PLN", "CZK", "CHF",
];

class HeatpumpOptimizerCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...(config || {}) };
    this._upgrade();
  }

  set hass(hass) {
    this._hass = hass;
    // The editor can receive hass before setConfig (Lovelace sets both in
    // either order), so it must render from whichever arrives last.
    setLanguage(hass && hass.language);
    this._upgrade();
  }

  get hass() {
    return this._hass;
  }

  /** The form's schema: every documented config key, as selectors. */
  _schema() {
    // The three data sources are sensors of this integration, so the picker
    // is filtered to exactly those rather than every sensor in the house.
    const planEntity = {
      entity: { integration: "heatpump_optimizer", domain: "sensor" },
    };
    return [
      { name: "title", selector: { text: {} } },
      { name: "space_entity", selector: planEntity },
      { name: "dhw_entity", selector: planEntity },
      { name: "solar_entity", selector: planEntity },
      {
        name: "hours",
        selector: {
          number: {
            min: 1, max: 168, step: 1, mode: "box",
            unit_of_measurement: "h",
          },
        },
      },
      { name: "what_if", selector: { boolean: {} } },
      { name: "show_stats", selector: { boolean: {} } },
      { name: "show_boost", selector: { boolean: {} } },
      {
        name: "currency",
        selector: {
          select: {
            mode: "dropdown",
            custom_value: true,
            options: EDITOR_CURRENCIES,
          },
        },
      },
      {
        name: "series",
        type: "expandable",
        schema: SERIES_DEFS.map((d) => ({
          name: d.key,
          selector: { boolean: {} },
        })),
      },
    ];
  }

  /** What the form shows: the config with every default filled in, so a
   * toggle reads as its effective value rather than as blank. */
  _data() {
    const cfg = this._config || {};
    const series = {};
    for (const d of SERIES_DEFS) {
      series[d.key] = d.hiddenByDefault
        ? !!(cfg.series && cfg.series[d.key] === true)
        : !(cfg.series && cfg.series[d.key] === false);
    }
    return { ...DEFAULTS, ...cfg, series };
  }

  /** Create the form once, then keep its inputs current. */
  _upgrade() {
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) =>
        this._onValueChanged(ev)
      );
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._data();
    this._form.schema = this._schema();
    this._form.computeLabel = (s) => {
      // The series toggles reuse the legend's own labels; everything else
      // has an editor.* key.
      const def = SERIES_DEFS.find((d) => d.key === s.name);
      return def ? L(def.labelKey) : L(`editor.${s.name}`);
    };
  }

  /** Turn the form's value back into the leanest equivalent config.
   *
   * The form pre-fills every default (`_data`), so the value it emits
   * carries space_entity/hours/what_if/… even when the user never touched
   * them. Storing those verbatim would bake the defaults into the YAML on
   * the first GUI edit; instead any key whose value merely restates its
   * default is dropped, alongside emptied fields.
   */
  _onValueChanged(ev) {
    stop(ev);
    const v = (ev.detail && ev.detail.value) || {};
    const prior = this._config || {};
    const config = { ...prior };
    config.type = config.type || `custom:${CARD_TAG}`;
    for (const key of [
      "title", "space_entity", "dhw_entity", "solar_entity",
      "hours", "what_if", "show_stats", "show_boost", "currency",
    ]) {
      // `title` is the one key where "" is a legitimate stored value (it
      // renders no header text), so an explicitly configured empty title
      // survives unrelated edits. Only a title that was absent before and
      // comes back empty is treated as "no title configured".
      if (key === "title") {
        const had = Object.prototype.hasOwnProperty.call(prior, "title");
        if (v.title === undefined || (v.title === "" && !had)) {
          delete config.title;
        } else {
          config.title = v.title;
        }
        continue;
      }
      // An emptied or default-restating field means "back to the default",
      // and the stored config stays free of keys that merely restate it.
      if (
        v[key] === undefined ||
        v[key] === "" ||
        (key in DEFAULTS && v[key] === DEFAULTS[key])
      ) {
        delete config[key];
      } else {
        config[key] = v[key];
      }
    }
    // Series: only a choice that differs from the series' default is stored.
    const series = {};
    for (const d of SERIES_DEFS) {
      const shown = v.series ? v.series[d.key] : undefined;
      if (shown === !!d.hiddenByDefault) series[d.key] = shown;
    }
    if (Object.keys(series).length) config.series = series;
    else delete config.series;
    this._config = config;
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config },
        bubbles: true,
        composed: true,
      })
    );
  }
}

const previous = customElements.get(CARD_TAG);
if (previous) {
  if (previous.cardVersion !== CARD_VERSION) {
    // eslint-disable-next-line no-console
    console.error(
      `[${CARD_TAG}] v${CARD_VERSION} was loaded but v${
        previous.cardVersion || "unknown"
      } is already registered and stays in use. A duplicate copy of this card ` +
        "is installed. Remove the extra resource under Settings > Dashboards > " +
        "Resources (keep only the /heatpump_optimizer_static/ one), then reload."
    );
  }
} else {
  HeatpumpOptimizerCard.cardVersion = CARD_VERSION;
  customElements.define(CARD_TAG, HeatpumpOptimizerCard);
}
// The editor rides the same guard logic but its own registration: a stale
// duplicate card may predate the editor entirely, and defining ours anyway
// gives that card's getConfigElement something to create.
if (!customElements.get(EDITOR_TAG)) {
  customElements.define(EDITOR_TAG, HeatpumpOptimizerCardEditor);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: CARD_TAG,
  name: "Heat Pump Optimizer Card",
  description:
    "Plots heat-pump price, power and temperature plans on one shared time axis with per-series toggles.",
  // The preview renders from getStubConfig; with no plan sensors in the
  // dashboard picker's context it shows the card's own diagnostic empty
  // state, which is honest and harmless.
  preview: true,
});

// eslint-disable-next-line no-console
console.info(
  `%c ${CARD_TAG} %c v${CARD_VERSION} `,
  "color:#fff;background:#2fae7a;border-radius:3px 0 0 3px;padding:2px 4px;",
  "color:#2fae7a;background:#222;border-radius:0 3px 3px 0;padding:2px 4px;"
);
