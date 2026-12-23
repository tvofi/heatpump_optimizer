"""GROUP E2: rest of docs/dashboard-card.md and the card's English strings."""
import asyncio, functools, json, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from lib import claim, ROOT

DOC = "docs/dashboard-card.md"
JS = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
PROBE = Path(__file__).with_name("_card2_probe.mjs")


@functools.lru_cache(maxsize=1)
def card():
    out = subprocess.run(["node", str(PROBE)], cwd=ROOT, capture_output=True, text=True, timeout=50, check=True).stdout
    return json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])


def t(key, expect, doc=(), js=(), symbol="card:probe"):
    """One probe value against what the listed sentences and card strings state."""
    def f():
        return card()[key]
    f.__name__ = "c2_" + key
    for file, quotes in ((DOC, doc), (JS, js)):
        if quotes:
            claim(file, list(quotes), expect, symbol)(f)


# ---------------------------------------------------------------- advisor
t("adv_order", ["Add a Lower floor sensor", "Keeping the house a degree cooler is cheaper",
                "Hot-water setpoint 55 → 50 °C", "Valve target 24 °C"],
  ["ranked by what each change is worth per month", "carries no money figure and so follows the priced rows"],
  ["Keeping the house a degree cooler is cheaper", "Hot-water setpoint {from} → {to} °C",
   "Valve target {to} °C"], "card:advisorRows")
t("adv_acts", ["assign", "try_degree", "apply_dhw", "apply_valve", "open_options", "open_options", "open_options"],
  ["**Assign sensor** opens the Setup page's assign picker"], ["Assign sensor"], "card:advisorRowHtml")
t("adv_valve_smart", False, ["appears only when the"], [], "card:advisorRows")
t("adv_tiles_off", True, ["with it off the row is offered", "offers the price of a degree (while its tiles are off)"],
  ["More advice, once turned on", "Price of a degree"], "card:advisorInboxHtml")
t("adv_tiles_on", False, ["The tiles exist only while"], [], "card:advisorInboxHtml")
t("adv_unsettled", True, ["A pair that fails is shown without money"],
  ["a degree cooler and a degree warmer did not price in the order heating does"], "card:degreeRow")
t("adv_nosave", True, ["that saves nothing (no heating) is no row"], [], "card:degreeRow")
t("adv_empty", True, ["When there is nothing to do, the page says"],
  ["Nothing to do: the plan is already as cheap as your settings allow."], "card:advisorInboxHtml")
t("adv_unavail", True, ["and one that is unavailable says"], ["This advice is unavailable right now"], "card:advisorRow")
t("adv_waiting", True, ["an advisor still learning says what it is waiting"], [], "card:advisorRow")
t("adv_every", True, ["When every optional temperature sensor is already configured"],
  ["Every optional temperature sensor on this system is already configured."], "card:advisorPageHtml")
t("fb_row", [["open_options", "dismiss_feedback"], True],
  ["The row names the four classes and the config key each"], ["Add a heat pump power, energy, frequency or flow sensor",
  "Any one is enough: {list}."], "card:feedbackRowHtml")
t("fb_dismissed", False, ["hides the row in this browser"], [], "card:dismissFeedback")
t("rank", [True, True, True, True],
  ["Each ranked row carries its spread and an", "A sensor the estimate cannot price is listed below the ranked rows"],
  ["Not priced by this estimate", "configured defaults — no measured power draw yet"], "card:advisorPageHtml")
t("rank_click", ["setup", "a"], ["The row opens the Setup page's assign picker for"],
  ["Choose a sensor to assign it on the Setup page."], "card:openSetupSlot")

# ---------------------------------------------------------------- health
t("h_inputs", True, ["failing input says what is wrong", "One row per input the integration has read"],
  [], "card:healthInputsHtml")
t("h_fresh", True, ["A healthy input says how long ago it reported."], [], "card:healthInputsHtml")
t("h_pill", "1 input problem", ["It counts every input the", "The pill appears once that sensor has a state."],
  [], "card:healthPillHtml")
t("h_pill_none", "", ["The pill appears once that sensor has a state."], [], "card:healthPillHtml")
t("h_plan", [True, True, True, True], ["The plan row says when the plan was"], [], "card:healthPlanHtml")
t("h_stale", True, ["once the plan is past the limit the header's own status pill uses"], [], "card:healthPlanHtml")
t("h_check", ["price:true", "weather:true", "indoor:false", "control:false", "power:false", "insight:false"],
  ["Price source connected, weather forecast"], ["Price source connected", "Weather forecast available"],
  "card:healthChecklistHtml")
t("h_learning", ["Savings this month", "Heat pump COP", "Prediction accuracy", "Optimization score"],
  ["lists the sensors that are enabled by default and wait"], [], "card:healthLearningHtml")
t("h_nolearning", False, ["A sensor that has a value is not listed"], [], "card:healthLearningHtml")
t("h_model", [True] * 6, ["**House heat loss** in W/K and how much faster", "Without a power meter on the heat pump",
  "**Hot-water tank cooling** in °C per hour", "**Internal gains by hour**"],
  ["Not observable without a power meter.", "{what} loses heat {pct} % faster than the settings estimated.",
   "People, cooking and appliances add up to {kw} kW around {hh}:00."], "card:healthModelHtml")
t("h_nomodel", False, ["The block is absent while the sensor is unavailable."], [], "card:healthModelHtml")
t("h_assign", [True, False], ["on the power meter opens the Setup page's picker"], [], "card:healthChecklistHtml")
t("debug_words", [True, True, True], ["records and the days left", "only warns that starting again discards"],
  ["Finished with {rows} records. Download diagnostics to keep them.",
   "Starting again discards the finished collection.", "Collecting: {rows} records so far"], "card:healthDebugHtml")

# ---------------------------------------------------------------- savings
t("sv_receipt", [True] * 6, ["tab opens on the last closed month's", "compressor wear in starts.",
  "Wear reads \"not priced\" until you set a", "splits the", "note under it says which lines it covers"],
  ["Covers {lines}."], "card:receiptHtml")
t("sv_unit", True, ["The savings figure is labelled with the unit the", "does not relabel a savings figure"], [],
  "card:savingsUnit")
t("sv_empty", True, [], ["No settled savings months yet."], "card:_savingsPageHtml")
t("sv_badges", [True] * 4, ["month is an estimate until it closes", "badged *old basis*"],
  [], "card:_savingsPageHtml")
t("sv_scen", [True] * 6, ["chip appears", "carries a *partial* coverage badge", "a month under 50% coverage shows a dash",
  "naming the scenario source"], ["Scenario figures are hypothetical and counterfactual comparisons against {label}."],
  "card:_savingsPageHtml")
t("sv_noscen", False, ["When optional **Scenario savings** is configured"], [], "card:_savingsPageHtml")
t("sv_banner", [True, True], ["Entity or currency-conversion problems render a"],
  ["Scenario price entity is currently unavailable.", "set a currency conversion factor"], "card:scenarioBannerHtml")
t("sv_replay", [True] * 4, ["page draws that promise dashed and the measurement solid",
  "Without a power meter the cost is not measured"],
  ["No power meter, so the cost was not measured.", "Indoor was {dev}"], "card:replayHtml")

# ---------------------------------------------------------------- setup, assistant
t("su_rows", [True, True], ["with a spoken label, and a picker opened from the"], [], "card:SetupPage")
t("picker", [True, True, True], ["Adding the sensor is still your choice; the picker can be closed empty."], [],
  "card:pickerHtml")
t("ai", [["ai_task.a"], True, True, False], ["shown when an AI Task entity can generate data",
  "while a call runs every button is disabled"], [], "card:setupAssistantHtml")
t("asst_text", ["Suggestions: 2, refused: 1 — review them below, then press Apply.",
                "No usable suggestion: all 1 were refused (listed below).", "No changes to apply.",
                "The answer proposed no settings."], [],
  ["Suggestions: {n}, refused: {m}", "No usable suggestion: all {m} were refused", "The answer proposed no settings."],
  "card:assistantOutcomeText")

# ---------------------------------------------------------------- slots and schedule editor
t("apply", ["apply_manual_plan", ["dhw_slots", "space_slots"], 1], ["sends the arrangement to `apply_manual_plan`"], [],
  "card:ManualPlan.apply")
t("undo", [0, 1], ["throws the draft away"], ["Undo my changes"], "card:ManualPlan.reset")
t("override", [True, True, True], ["once an override is in force a banner reports when it"],
  ["Your slots are pinned{until}.", "{n} plan step was released", "{n} plan steps were released"],
  "card:ManualPlan.overrideHtml")
t("section", [True, ["Apply this plan", "Undo my changes"]], [], ["remove slots. Applying pins them for the next {hours} hours."],
  "card:ManualPlan.sectionHtml")
t("floor", True, ["The past is shaded and locked"], [], "card:ManualPlan.editFloor")
t("cost0", True, ["a running total prices the arrangement against the plan currently in"], [], "card:ManualPlan.costDelta")
t("wi_hidden", "", ["It is shown by default and hidden with"], [], "card:WhatIfPanel.html")
t("wi_nodhw", [False], ["the hot-water lane, the hot-water windows and the hot-water minimum are"], [],
  "card:WhatIfPanel.html")


@claim(DOC, ["a saved value above it is lowered with a visible note", "The hot water minimum is capped a few degrees below your"],
       [True, 49], "card:WhatIfPanel.html")
@claim(JS, "Your saved minimum of {a}", [True, 49], "card:WhatIfPanel.html")
def dhw_clamp():
    return [True if card()["wi_clamp"][1] == 49 else False, card()["wi_clamp"][1]]


@claim(JS, ["Capped at {t}&nbsp;°C: a {band}&nbsp;°C band below the", "not enforced"], True, "card:WhatIfPanel.html")
@claim(DOC, "A Silent row the backend cannot enforce", True, "card:quietGroupHtml")
def cap_words():
    w = card()["wi"]
    return bool(w[0] and w[1] and w[4] and w[5])


@claim(DOC, ["so the line shows a range", "A simulation whose steady estimate could not be worked out shows"], True,
       "card:WhatIfPanel.summary")
@claim(JS, ["<b>About the same cost</b> as the current plan", "previous estimate; simulations are rate-limited",
            "an estimate at the day's average weather and price that leaves out"], True, "card:WhatIfPanel.summary")
def money_lines():
    m = card()["money"]
    return (m[0].startswith("10–30 less per month") and "load shifting" in m[0] and "About the same cost" in m[1]
            and "12 more" in m[2] and "per month" not in m[3] and m[4])


# ---------------------------------------------------------------- Python side
def const():
    from heatpump_optimizer import const as c
    return c


@claim(JS, ["from a heat meter over a power meter, neither an estimate", "metered heat reading there is no grade at all."],
       None, "thermal_model:probe_install + coordinator:machine_score")
@claim(JS, "it needs a heat energy meter or a thermal power meter covering the heating circuit and a power meter", None,
       "thermal_model:probe_install + coordinator:machine_score")
def grade_without_heat_meter():
    """Heat pump grade on an install with a COP sensor and a power meter, no heat reading."""
    from heatpump_optimizer import coordinator as co, thermal_model as tm
    cap = tm.probe_install({const().CONF_COP_ENTITY: "sensor.cop", const().CONF_POWER_ENTITY: "sensor.p"})
    assert not cap.measured_heat and cap.measured_power
    return co.machine_score({(2, "space"): (3.0, 25)}, 0.0, cap.cop_measured(False))[0]


def _field_pages():
    from heatpump_optimizer import config_flow
    page = {}

    def walk(v):
        if type(v).__name__ == "_F":
            page.setdefault(v.key, set()).add(v.step)
        elif isinstance(v, (list, tuple)):
            [walk(x) for x in v]
        elif isinstance(v, dict):
            [walk(x) for x in v.values()]
    for n in dir(config_flow):
        if n.startswith("_") or n.isupper():
            walk(getattr(config_flow, n))
    return page


_BOX = {"outdoor": "entities", "upper_zone": "entities", "lower_zone": "entities", "heat_pump": "entities_pump",
        "buffer_tank": "building", "mixing_valve": "building", "wood_tank": "building", "dhw_tank": "hot_water_tank"}


@claim(DOC, "button naming the options page that", 0, "setup_slots + config_flow field table + card:SETUP_CONFIGURE_PAGE")
@claim(JS, "→ the page named on the button.", 0, "setup_slots + config_flow field table + card:SETUP_CONFIGURE_PAGE")
def configure_button_page():
    """Sensor slots whose box's Configure button names a page that does not hold that field."""
    from heatpump_optimizer import setup_slots
    steps = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())["options"]["step"]
    names = {"entities": "setup.page_entities", "entities_pump": "setup.page_entities_pump",
             "building": "setup.page_building", "hot_water_tank": "setup.page_hot_water_tank"}
    # The probe's rendered page proves the heat pump box carries this button.
    assert steps["entities_pump"]["title"] in card()["su_pages"], card()["su_pages"]
    pages = _field_pages()
    slots = getattr(setup_slots, "SLOTS", None) or setup_slots._SLOTS
    return sum(1 for s in slots if s[1] in _BOX and _BOX[s[1]] not in pages.get(s[0], set()))


@claim(JS, "Click any sensor to assign it, or to clear it.", True, "card:SetupPage.openPicker (non-admin)")
@claim(DOC, "assignment slot: click a row", True, "card:SetupPage.openPicker (non-admin)")
def assign_for_whoever_reads_it():
    """Is the hint shown to a non-admin also something a non-admin's click does?"""
    opened, _asst, _edit, hint = card()["su_user"]
    assert hint
    return opened


@claim(DOC, ["Administrators also see an **AI setup assistant** section"], [False, True], "card:setupAssistantHtml")
def assistant_admin():
    return [card()["su_user"][1], card()["su_admin_asst"]]


@claim(DOC, "comfort and hot-water temperatures are never proposed", 0, "services:handle_suggest_settings")
@claim(JS, "comfort and hot-water temperatures are never proposed.", 0, "services:handle_suggest_settings")
def assistant_temps():
    import r12_d6_coordinator_claims as cc
    from heatpump_optimizer import services, assistant
    hass, entry, _c = cc._seed_coordinator("minimal", {})
    items = [{"key": k, "value": 20, "reason": "x"} for k in
             ("target_temperature", "comfort_temp_day", "dhw_setpoint", "dhw_min_temperature", "min_temperature")]
    r = asyncio.run(services.handle_suggest_settings(hass, SimpleNamespace(data={
        "entry_id": entry.entry_id, "stage": False,
        "answer": json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": items})}, context=None)))
    assert len(r["refused"]) == 5
    return len(r["accepted"])


@claim(DOC, "stages accepted changes for five minutes", [True, False], "assistant_flow:_pop_staged_proposal")
@claim(JS, ["Apply stages the proposal for 5 minutes", "Proposal staged for 5 minutes."], [True, False],
       "assistant_flow:_pop_staged_proposal")
def staging_ttl():
    from heatpump_optimizer import assistant_flow as af
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    out = []
    for secs in (299, 301):
        hass = SimpleNamespace(data={})
        af.stage_proposal(hass, "e", [], [], now=now)
        out.append(af._pop_staged_proposal(hass, "e", now=now + timedelta(seconds=secs)) is not None)
    return out


@claim(DOC, ["rate-limited in the integration"], [True, False], "whatif:limited_answer")
def rate_limited():
    from heatpump_optimizer import whatif
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    held = whatif.WhatIfState()
    held.last_at = now
    return [whatif.limited_answer(held, now + timedelta(seconds=1)) is not None,
            whatif.limited_answer(held, now + timedelta(hours=1)) is not None]


@claim(DOC, ["The 20 hours run from the moment you apply", "It is deliberately 20 rather than 24.",
             "past it the pin has no effect"], 20.0, "manual_plan:build_override")
def override_clamp():
    from heatpump_optimizer import manual_plan as mp
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    o = mp.build_override(dhw_slots=None, space_slots=[], expires_at=now + timedelta(hours=40), now=now)
    return (o.expires_at - now).total_seconds() / 3600


@claim(DOC, "Shown only when the install has no heat pump power", [True, False, False, False, False, False],
       "thermal_model:feedback_gaps")
def feedback_condition():
    from heatpump_optimizer import thermal_model as tm
    keys = ("heat_pump_power_entity", "heat_pump_energy_entity", "compressor_freq_entity", "compressor_freq_sensor",
            "flow_meter_entity")
    return [bool(tm.feedback_gaps({}))] + [bool(tm.feedback_gaps({k: "sensor.x"})) for k in keys]


@claim(DOC, "the planner cannot see what the", ["power", "energy", "frequency", "flow"],
       "thermal_model:feedback_gaps")
@claim(JS, "Add a heat pump power, energy, frequency or flow sensor", ["power", "energy", "frequency", "flow"],
       "thermal_model:feedback_gaps")
def feedback_classes():
    from heatpump_optimizer import thermal_model as tm
    return [g["class"] for g in tm.feedback_gaps({})]


@claim(DOC, ["the outdoor probe whose job the weather entity already does"],
       {"outdoor_temp_entity": "weather_backed", "floor_return_temp_entity": "state_estimate",
        "dhw_temp_entity": "no_clamped_parameter"}, "topology:rank_sensor_advisor")
@claim(JS, ["Outdoor temperature already arrives from the weather entity",
            "Feeds a state estimate, not a learned model parameter.",
            "Its learners fit quantities this estimate has no measurement band for."],
       {"outdoor_temp_entity": "weather_backed", "floor_return_temp_entity": "state_estimate",
        "dhw_temp_entity": "no_clamped_parameter"}, "topology:rank_sensor_advisor")
def unpriced():
    from heatpump_optimizer import topology
    r = topology.rank_sensor_advisor({"dhw_tank_volume": 200, "dhw_enabled": True})
    return {x["key"]: x["reason"] for x in r["candidates"] if not x["priced"]}


@claim(DOC, "half its configured maximum otherwise", [True, "config", "history"], "topology:rank_sensor_advisor")
@claim(JS, ["Estimate from a replay driven by this install's measured power draw.",
            "Estimate from a replay driven by configured defaults"], [True, "config", "history"],
       "topology:rank_sensor_advisor")
def replay_power():
    from heatpump_optimizer import topology, thermal_model as tm
    cfg = {}
    half = tm.ThermalParameters.from_config(cfg).max_electrical_power * 0.5
    a = topology.rank_sensor_advisor(cfg)
    b = topology.rank_sensor_advisor(cfg, [half])
    return [a["candidates"] == b["candidates"], a["basis"], b["basis"]]


@claim(DOC, "These advisors are off by default, so the card never", [False, False, False], "sensor:enabled_default")
@claim(JS, "then turn on its sensor in the entity settings: it is off by default", [False, False, False],
       "sensor:enabled_default")
def optin_disabled():
    from heatpump_optimizer import sensor as s
    return [c._attr_entity_registry_enabled_default for c in
            (s.WoodBurnAdvisorSensor, s.MonthlyPeakSensor, s.FrequencyAdvisorSensor)]


@claim(JS, "No saving is stated for a month whose baseline used under half the energy", 0.5, "ledger:METER_FLOOR")
def floor_half():
    from heatpump_optimizer import ledger
    return ledger.METER_FLOOR


@claim(DOC, ["a month under 50% coverage shows a dash"], 0.5, "scenario_savings:MIN_SCENARIO_COVERAGE")
def scen_cov():
    from heatpump_optimizer import scenario_savings
    return scenario_savings.MIN_SCENARIO_COVERAGE



# ---------------------------------------------------------------- card strings, word for word against the card's logic
_PRE = "heatpump-optimizer-card: "
_CFG = ["configuration must be an object", "'space_entity' must be an entity id string",
        "'dhw_entity' must be an entity id string", "'solar_entity' must be an entity id string",
        "'what_if' must be true or false", "'hours' must be a number between 1 and 168", "'title' must be a string",
        "'series' must be a map", "unknown series", "series '", "'show_stats' must be true or false",
        "'show_boost' must be true or false", "'show_scenario_savings' must be true or false",
        "'currency' must be a 3-letter currency code"]
for _i, _q in enumerate(_CFG):
    def _f(i=_i, q=_q):
        return q in (card()["cfg_msgs"][i] or "")
    claim(JS, _PRE + _q, True, "card:parseConfig")(_f)

t("diag", ["is unavailable.",
           "has no forecast attribute yet. It appears after the first optimization run.",
           "published an empty forecast.", "has 1 points, but none fall in the selected window."], [],
  ["has no forecast attribute yet. It", "published an empty forecast.", "points, but none fall in the"],
  "card:PlanSource.diagnose")
t("boost_notes", [True] * 6, ["The row says so when that duty is blocked", "once the end has passed the row reads"],
  ["Cooling continues: no supply switch is configured", "Hot water is blocked; a boost lifts the block",
   "Space heating is blocked; a boost lifts the block", "Boost mode is on for the whole plan"], "card:BoostStrip._rowHtml")
t("pumpmode", [True, True], [], ["No hot water: the pump's operating mode", "No heating: the pump's operating mode"],
  "card:reasonHtml")
t("why_lines", [True] * 7, ["the step's price, when it is among the more expensive half", "the last run before it, which the",
  "the next run of that channel, with its time and price", "on a hot-water step, the planned tank temperature",
  "a solar surplus expected later in the horizon."],
  ["{price} {unit} is among the most expensive {pct} % of the plan", "the house is coasting on heat stored",
   "the tank was heated {from}", "the next heating run is at {time}", "the next hot-water run is at {time}",
   "above the {min} \\u00b0C hot-water minimum", "a solar surplus of up to {kw} kW is expected"], "card:idleWhyHtml")
t("save", ["Confirm: overwrite my schedule", True, 0, ["apply_schedule"], True],
  ["writes it into the configuration through `apply_schedule`"],
  ["temperatures, and reloads the integration. Press again to confirm.", "Saved. The optimizer is reloading"],
  "card:WhatIfPanel.onSaveSchedule")
t("save_eq", True, [], ["The heating day starts and ends at the same hour"], "card:WhatIfPanel.onSaveSchedule")


@claim(DOC, "Two buttons act on it", [True, False], "card:WhatIfPanel.html (admin, non-admin)")
def two_buttons():
    return [card()["wi"][1], card()["wi_user"]]


@claim(JS, ["pump alternates circuits — hot water first.", "Combined {kw} kW stays under the pump"], True,
       "card:sharedTooltipHtml")
def shared_line():
    return "hot water first" in card()["shared"] and "Combined 3" in card()["shared"]


@claim(DOC, ["Only a drawing that matches a supported", "The layout editor works unchanged"], [True, 4],
       "card:LayoutEditor.barHtml")
@claim(JS, "Only a drawing that matches a supported", [True, 4], "card:LayoutEditor.barHtml")
def layout_bar():
    return card()["layout"][:2]


@claim(JS, ["In auto and economy mode", "No new plan for more than {minutes} min."], (True, False),
       "coordinator:_plan_let_go")
def stale_modes():
    """Which modes let go of a stale plan: (auto and economy, comfort/boost)."""
    import r12_d6_coordinator_claims as cc
    from heatpump_optimizer import coordinator as co
    _h, _e, coord = cc._seed_coordinator("minimal", {})
    coord._plan_is_stale = lambda: True
    out = {}
    for m in ("auto", "economy", "comfort", "boost"):
        coord._mode = m
        out[m] = bool(co._plan_let_go(coord))
    return (out["auto"] and out["economy"], out["comfort"] or out["boost"])


@claim(JS, "Cheapest setpoint that still covers your heaviest draw.", True, "coordinator:_dhw_setpoint_sweep")
@claim(DOC, "The cheapest setpoint that still covers your", True, "coordinator:_dhw_setpoint_sweep")
def cheapest_covering():
    """Does the recommended setpoint cover the heaviest window? A 100 L tank drawing 500 L a day."""
    import r12_d6_coordinator_claims as cc
    _h, _e, coord = cc._seed_coordinator("minimal", {"dhw_tank_volume": 100, "dhw_enabled": True,
                                                    "dhw_daily_consumption": 500, "dhw_setpoint": 55})
    adv = coord._dhw_setpoint_sweep(1.0)
    rec = adv["recommended_setpoint"]
    assert rec != adv["current_setpoint"] and "covers_heaviest_window" not in card()["S"]["advisor.dhw_detail"]
    return next(c["meets_heaviest_window"] for c in adv["candidates"] if c["setpoint"] == rec)
