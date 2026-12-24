"""GROUP E: docs/dashboard-card.md and the card's English strings."""
import asyncio, functools, json, math, subprocess
from datetime import timezone
from pathlib import Path

import numpy as np

from lib import claim, ROOT

DOC = "docs/dashboard-card.md"
JS = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
PROBE = Path(__file__).with_name("_card_probe.mjs")


@functools.lru_cache(maxsize=1)
def card():
    out = subprocess.run(["node", str(PROBE)], cwd=ROOT, capture_output=True, text=True, timeout=50, check=True).stdout
    return json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])


def t(key, expect, file, quote, symbol="card:probe"):
    """One probe key against the stated value."""
    def f():
        return card()[key]
    f.__name__ = "card_" + key
    claim(file, quote, expect, symbol)(f)


# ---------------------------------------------------------------- status pill
t("pill_manual", True, DOC, "You applied a plan by hand; it holds until the time shown.", "card:statusPill")
t("pill_planning", "Planning…", DOC, "Setup has finished and the first plan is still being calculated", "card:statusPill")
t("pill_planning_after", "Fallback: pump's own curve", DOC, "Without that wait the pill would read Fallback", "card:statusPill")
t("stale", ["Idle", "Plan stale", "Idle", "Plan stale"], DOC, "No new plan for longer than three solve intervals", "card:statusPill")
t("pill_ext", "External heat detected", DOC, "The External Heat Source sensor is on", "card:statusPill")
t("pill_heat", ["Heating space", "Heating DHW", "Heating space+DHW", "Idle"], DOC,
  ["is heating right now.", "The plan is current and nothing is heating at this moment."], "card:statusPill")
t("pill_noplan_sensor", None, DOC, "plan sensor at all the pill is left out", "card:statusPill")


@claim(DOC, ["Neither plan sensor has a plan, so the optimizer actuates nothing"], 0,
       "coordinator:_async_update_data (comfort mode, no plan)")
@claim(JS, "The integration has no plan yet, so the pump runs on its own curve.", 0,
       "coordinator:_async_update_data (comfort mode, no plan)")
def writes_without_plan():
    """Switch writes made while both plan views are empty (the card then reads Fallback)."""
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, _entry, coord = cc._seed_coordinator("minimal", {"heat_pump_switch_entity": "switch.hp"},
                                                  {"switch.hp": {"state": "off"}})
        coord._mode = "comfort"
        data = asyncio.run(coord._async_update_data())
        assert not data["space_plan"] and not data["dhw_plan"]
        return len([c for c in hass.services.calls if c[0] == "switch"])
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


# ---------------------------------------------------------------- boost row
t("boost_pills", [2, 4, 6, 8], DOC, "While a boost is off the row offers four lengths", "card:BoostStrip.html")
t("boost_labels", ["Hot water boost", "Heating boost", "Block"], DOC,
  ["a row per boost switch this card's heat pump has", "A third panel under the two boosts"], "card:BoostStrip.html")
t("boost_extend_disabled", True, DOC, "adds an hour to the running boost, its start kept", "card:BoostStrip._rowHtml")
t("calls", [["set_boost", "all", True, 120, "E1"], ["set_boost", "dhw", None, 240, "E1"]], DOC,
  ["calls `set_boost` with `channel: all` and `block: true`", "the `set_boost` service for this card's heat pump only"],
  "card:BoostStrip.press")
t("boost_none", True, DOC, "With no boost switch the row is not drawn", "card:BoostStrip.html")


# ---------------------------------------------------------------- config
t("hours", [False, True, True, False], DOC, "Must be from `1` to `168`", "card:parseConfig")
t("hours", [False, True, True, False], JS, "'hours' must be a number between 1 and 168", "card:parseConfig")
t("cur", ["EUR", True], DOC, "Three-letter ISO-4217 currency code", "card:parseConfig")
t("defaults", [24, True, True, True, "sensor.heat_pump_optimizer_plan_space_heating",
               "sensor.heat_pump_optimizer_plan_dhw_heating", "sensor.heat_pump_optimizer_solar_irradiance"], DOC,
  ["| `hours`        | number  | `24`", "| `what_if`      | boolean | `true`", "| `show_boost`   | boolean | `true`",
   "| `show_stats`   | boolean | `true`", "| `space_entity` | string", "| `dhw_entity`   | string", "| `solar_entity` | string"], "card:parseConfig")
t("invalid", [True] * 8, DOC, "Invalid configuration", "card:parseConfig")
t("series_keys", ["price", "dhw_slots", "space_slots", "actioned", "quiet_silent", "quiet_off", "outdoor",
                  "dhw_temp", "house_temp", "solar", "heat_space", "heat_dhw", "heat_source"], DOC,
  "Initial visibility per series key.", "card:SERIES_DEFS")
t("series_hidden", ["heat_space", "heat_dhw", "heat_source"], DOC,
  ["The three heat price series start hidden.", "Two series start hidden, plus a third"], "card:SERIES_DEFS")
t("title", ["Heat pump plan", "Värmepumpsplan", "Wärmepumpenplan"], DOC,
  ["The default title is localized too", "Left out, it is the built-in default"], "card:L")
t("lang", ["sv", "de", "nb", "en"], DOC, "language follows `hass.language`", "card:setLanguage")
t("langs", ["en", "sv", "de", "fi", "nb", "da"], DOC, "Every string the card draws lives in one table", "card:STRINGS")
t("missing", 0, DOC, "the same keys in every language", "card:STRINGS")
t("title_empty", "", DOC, "An explicit empty string renders no header text.", "card:_title")
t("ed_leanest", {"type": "custom:heatpump-optimizer-card"}, DOC,
  "any key whose value merely restates its default is dropped", "card:editor._onValueChanged")
t("ed_series", {"price": False, "heat_dhw": True}, DOC, "only series choices that differ from the default are stored",
  "card:editor._onValueChanged")
t("ed_title", True, DOC, "explicitly configured empty title survives edits", "card:editor._onValueChanged")
t("ed_fields", ["title", "space_entity", "dhw_entity", "solar_entity", "hours", "what_if", "show_stats",
                "show_boost", "currency", "series"], DOC,
  ["The form offers every documented option", "offered only when scenario savings is active"], "card:editor._schema")
t("ed_hours", [1, 168, 1], DOC, "number box stepping whole hours from 1 to 168", "card:editor._schema")
t("ed_hours", [1, 168, 1], JS, "Horizon shown on the chart, from 1 to 168 h.", "card:editor._schema")
t("ed_currency_custom", True, DOC, "still accepts any other ISO code typed in", "card:editor._schema")
t("skey", "heatpump-optimizer-card:sensor.heat_pump_optimizer_plan_space_heating:sensor.heat_pump_optimizer_plan_dhw_heating:T:48",
  DOC, "The key is the space and hot-water entity ids the config carries", "card:Legend.storageKey")
t("disc", ["sensor.a", "sensor.b", "sensor.x_space_heating_plan", "sensor.x_plan_space_heating"], DOC,
  ["The id you configured, if that entity exists.", "Any `sensor` whose `plan_kind` attribute is",
   "Any `sensor` whose id ends in `plan_space_heating`"], "card:PlanSource.resolveEntity")
t("currency", ["GBP", "EUR", "NOK", "DKK", "SEK"], DOC,
  ["A figure's own declared unit", "The `currency` attribute the plan sensors publish.",
   "used only where the plan sensors publish none.", "Home Assistant's own configured currency.", "`SEK`, as a last resort."],
  "card:PlanSource.currency")
t("ceil", 20, DOC, "20 hours from now", "card:ManualPlan.editCeiling")
t("ceil2", 7, DOC, "attribute the plan sensors publish rather than hard-coded in the card", "card:ManualPlan.editCeiling")
t("diag_missing", "Space heating: no entity found. Looked for <code>sensor.heat_pump_optimizer_plan_space_heating</code>. "
  "Check the entity id in Developer Tools &gt; States and set <code>space_entity</code> in the card config.", DOC,
  "If nothing is found the card names the id it looked for", "card:PlanSource.diagnose")
t("msg_missing", True, DOC, "the card shows a friendly message instead of throwing", "card:render")
t("nodata_chip", True, DOC, "rendered as disabled (greyed-out) legend chips", "card:Legend.html")
t("quiet_chip_absent", True, DOC, "The chips appear only while those steps exist.", "card:Legend.html")
t("wheel", [[None, False], ["zoom", True], ["pan", True], ["pan", True]], DOC,
  ["A plain vertical scroll is deliberately left alone.", "hold Shift and scroll"], "card:ViewWindow.onWheel")
t("ctl", [True, ["out", "in", "reset"], ["Zoom out", "Zoom in", "Show the whole plan"]], DOC,
  ["There is no pan button", "zoom controls announce themselves"], "card:ViewWindow.controlsHtml")
t("hl_derived", True, DOC, "takes that entity id's prefix and appends", "card:PlanSource.statEntity")
t("hl_legacy", True, DOC, "the card tries that form after the", "card:PlanSource.statEntity")
t("hl_scan", True, DOC, "falls back to scanning for any `sensor`", "card:PlanSource.statEntity")
t("folds", [False, False, False], DOC, "Both start folded when the page loads.", "card:_folds")
t("tiles_off", False, DOC, "leave out both rows", "card:render")

# ---------------------------------------------------------------- tooltip why
t("why_small", True, DOC, "Hovering a step where a channel is not heating says why", "card:idleWhyHtml")
t("why_likely", True, DOC, "Otherwise the heading says *Likely because*", "card:idleWhyHtml")


@claim(DOC, "a smaller planned draw is idle, not a slow run", (True, True),
       "optimizer:classify_space_steps + card:idleWhyHtml")
def why_between_thresholds():
    """A 0.07 kW space step, no hot water: (backend calls it idle, card explains it)."""
    from heatpump_optimizer import optimizer as opt, payload
    n = 30
    power = np.array([2.0] * 8 + [0.07] * (n - 8))
    reasons = opt.classify_space_steps(power, np.ones(n), np.full(n, 21.0), np.full(n, 19.0), np.ones(n),
                                       None, n, other=np.zeros(n))
    return (reasons[20] in payload.IDLE_REASONS, card()["why_mid"])


SUBS = ("idle_other_channel", "idle_fuse", "idle_silent_mode", "idle_capacity", "idle_solar", "idle_dearer",
        "idle_coasting")


@claim(DOC, "When the plan publishes an exact reason for that step the heading says", 5,
       "payload:IDLE_REASONS + card:idleWhyHtml")
def exact_reasons():
    """Distinct exact idle sentences the card can print under Because (the text lists five)."""
    from heatpump_optimizer import payload
    return len({card()["why_head"][r] for r in SUBS if r in payload.IDLE_REASONS and card()["why_head"][r]})


# ---------------------------------------------------------------- heat price
@claim(JS, "Electricity price ÷ planned COP at the start of the step, before part-load losses.", 0.25,
       "heat_price:space_heat_cops/heat_prices")
def heat_price_partload():
    """Published space heat price at full power: price 1.0, bare COP 4, part-load loss 0.2 configured."""
    from types import SimpleNamespace
    from heatpump_optimizer import heat_price, thermal_model as tm
    params = tm.ThermalParameters()
    params.cop_partload_derate = 0.2
    res = SimpleNamespace(space_cop=[4.0], power_schedule=[params.max_electrical_power])
    assert "before part-load losses" in card()["heat_title"]
    return heat_price.heat_prices([1.0], heat_price.space_heat_cops(res, params, tm.partload_factor), 1, False)[0]


@claim(DOC, "the COP carries that part-load loss at the step's own draw", (0.312, 0.25),
       "heat_price:space_heat_cops")
def heat_price_doc():
    from types import SimpleNamespace
    from heatpump_optimizer import heat_price, thermal_model as tm
    p = tm.ThermalParameters()
    p.cop_partload_derate = 0.2
    res = SimpleNamespace(space_cop=[4.0, 4.0], power_schedule=[p.max_electrical_power] * 2)
    loss = heat_price.heat_prices([1.0], heat_price.space_heat_cops(res, p, tm.partload_factor), 1, False)[0]
    p.cop_partload_derate = 0.0
    bare = heat_price.heat_prices([1.0], heat_price.space_heat_cops(res, p, tm.partload_factor), 1, False)[0]
    return (loss, bare)


# ---------------------------------------------------------------- advisor
@claim(DOC, "reads the advisors that are on by default", True, "const:DEFAULT_PRICE_TILES_ENABLED")
def degree_default_on():
    """The price-of-a-degree row is listed under this heading; is its advisor on by default?"""
    from heatpump_optimizer import const
    return const.DEFAULT_PRICE_TILES_ENABLED


@claim(DOC, "row names the step that turns it on", "Configure → Savings vs comfort",
       "card:advisor.step_tuning + translations/en.json menu")
def degree_path():
    return card()["S"]["advisor.step_tuning"]


@claim(JS, ["Configure → Savings, grid & solar → Savings vs comfort",
            "Configure → Heating system & building → Heating system and heat storage",
            "Configure → Sensors & heat pump → Power and solar sensors"], True, "translations/en.json menu_options")
def menu_paths():
    steps = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())["options"]["step"]
    def walk(path):
        node = "init"
        for label in path:
            node = next((k for k, v in steps[node]["menu_options"].items() if v == label), None)
            if node is None:
                return False
        return True
    paths = [card()["S"][k] for k in ("advisor.step_tuning", "advisor.step_building", "advisor.step_metering")]
    return all(walk(p.split(" → ")[1:]) for p in paths)


@claim(DOC, "setpoints two degrees apart", 2, "coordinator:_dhw_setpoint_sweep")
def setpoint_step():
    import r12_d6_coordinator_claims as cc
    _h, _e, coord = cc._seed_coordinator("minimal", {"dhw_tank_volume": 200, "dhw_enabled": True})
    adv = coord._dhw_setpoint_sweep(1.0)
    rows = adv.get("candidates", []) if isinstance(adv, dict) else adv.candidates
    pts = [r["setpoint"] if isinstance(r, dict) else r.setpoint for r in rows]
    return int(pts[1] - pts[0])


@claim(DOC, "averaged over the last 30", 30, "price_tiles:HORIZON_DAYS")
def tile_days():
    from heatpump_optimizer import price_tiles
    return price_tiles.HORIZON_DAYS


# ---------------------------------------------------------------- savings, health, limits
@claim(DOC, "Every receipt the integration keeps (24 months)", 24, "ledger:KEEP_MONTHS")
def keep_months():
    from heatpump_optimizer import ledger
    return ledger.KEEP_MONTHS


@claim(DOC, "half the energy the meter recorded", 0.5, "ledger:METER_FLOOR")
def meter_floor():
    from heatpump_optimizer import ledger
    return ledger.METER_FLOOR


@claim(DOC, "records a week of cycles and minute readings", (7, 60.0), "debugger:COLLECT_SPAN/TRACE_EVERY")
@claim(JS, "Start records a week of cycles into the diagnostics file.", (7, 60.0), "debugger:COLLECT_SPAN/TRACE_EVERY")
def debug_week():
    from heatpump_optimizer import debugger as d
    return (d.COLLECT_SPAN.days, d.TRACE_EVERY.total_seconds())


@claim(DOC, "12 hours after a two-hour boost", (12, 20), "const:BOOST_SPACE_SETTLE_TAIL_*")
def settle_tail():
    from heatpump_optimizer import const
    return (round(const.BOOST_SPACE_SETTLE_TAIL_HOURS), round(const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS))


@claim(DOC, ["within an hour of the eight-hour maximum"], 8, "const:BOOST_MAX_HOURS")
def boost_max():
    from heatpump_optimizer import const
    return const.BOOST_MAX_HOURS


@claim(JS, "20% below flat scores 100, at or above flat scores 0", 0.2, "driving_grade:FULL_SAVING")
def full_saving():
    from heatpump_optimizer import driving_grade
    return driving_grade.FULL_SAVING


@claim(JS, "against what is typical for the configured house type and building", 50.0, "presets:house_grade")
def house_typical():
    from heatpump_optimizer import presets, thermal_model as tm
    cfg = {}
    p = tm.ThermalParameters.from_config(presets.derive(presets.preset_from_config(cfg, cfg)))
    return round(presets.house_grade(p, 1.0, cfg)[0], 3)


@claim(JS, "3 °C outdoor band, against the pump's own history in that band.", (3, 100.0),
       "coordinator:machine_evidence/machine_score")
def machine_band():
    from heatpump_optimizer import coordinator as c
    band = c.machine_evidence({(2, "space"): (3.0, 25)}, 0)["bands"][0]["outdoor_c"] / 2
    return (int(band), c.machine_score({(2, "space"): (3.0, 25)}, 0.0, True)[0])


@claim(JS, "A band is watched once it holds 20", 20, "const:COP_BASELINE_MIN_SAMPLES")
def cop_min():
    from heatpump_optimizer import const
    return const.COP_BASELINE_MIN_SAMPLES


@claim(JS, "The average of the heat pump and driving scores", (60.0, 80.0), "coordinator:compose_scores")
def overall_score():
    from heatpump_optimizer import coordinator as c
    a = c.compose_scores((10.0, None, []), (80.0, None, []), (40.0, None, []))["overall"]
    b = c.compose_scores((10.0, None, []), (80.0, None, []), (None, "no_scored_day", []))["overall"]
    return (a, b)


@claim(JS, "moved more than 30 % away from its recent average", 0.3, "const:COP_TRACKING_ERROR_GATE")
def tracking_gate():
    from heatpump_optimizer import const
    return const.COP_TRACKING_ERROR_GATE


@claim(JS, "This slot's weather against the next 8 hours", 8.0, "slot_drivers:FORECAST_LOOKAHEAD_H")
def lookahead():
    from heatpump_optimizer import slot_drivers
    return slot_drivers.FORECAST_LOOKAHEAD_H


@claim(JS, "the cheapest slot pushes fully toward running, the most expensive toward idle", [1.0, -1.0],
       "slot_drivers:_price_push")
def price_push():
    from heatpump_optimizer import slot_drivers
    v = slot_drivers._price_push(np.array([1.0, 2.0, 3.0]))
    return [float(v[0]), float(v[-1])]



# ---------------------------------------------------------------- drawing, dialog, editor strings
t("consts", [900, 380, 10, 0.6, [1, 2, 3, 4, 6, 8, 12, 24], 48, 12], DOC,
  ["drawn in a fixed 900x380 coordinate system", "1, 2, 3, 4, 6, 8, 12 or 24 hours", "up to 48 hours",
   "one 12-hour window"], "card:constants")
t("panels", ["price", "power", "temps"], DOC, "in three panels stacked on one shared time axis", "card:CHART_PANELS")


def _series(keys):
    return lambda: [card()["panel_of"][k][:2] for k in keys]


for _key, _quote, _want in (
        ("price", "**Electricity price** (stepped filled area)", ["price", "stepArea"]),
        ("solar", "**Solar irradiance** (dashed stepped area)", ["price", "stepArea"]),
        ("dhw_slots", "**DHW heating** power (stepped filled band)", ["power", "stepBars"]),
        ("space_slots", "**Space heating** power (stepped filled band)", ["power", "stepBars"]),
        ("outdoor", "**Outdoor temperature** (smooth blue line)", ["temps", "smooth"]),
        ("dhw_temp", "**DHW tank temperature** (smooth line", ["temps", "smooth"]),
        ("house_temp", "**House temperature** (smooth line", ["temps", "smooth"])):
    claim(DOC, _quote, [_want], "card:SERIES_DEFS")(_series((_key,)))

t("health_words", ["Stale", "Unavailable", "Entity not found", "Not a number", "Out of range", "Unrecognised state",
                   "Not a yes/no flag"], DOC, "failing input says what is wrong in words", "card:health strings")
t("pills", ["All inputs fresh", "1 input problem", "3 input problems"], DOC, "and the dialog's header carries a pill",
  "card:health.pill_*")
t("tabs", ["Plan", "Setup", "Savings", "Advisor", "Health"], DOC, "the overlay's close button and its **Plan**",
  "card:header.tab_*")
t("dlg_showmodal", [True, True, True], DOC, "`role=\"tablist\"` whose current tab carries", "card:ExpandedDialog.html")
t("quiet_slider", [0.6, 1.0], DOC, "0.6 to 1.0", "card:WhatIfPanel.quietGroupHtml")
t("quiet_slider_off", False, DOC, "slider that appears under the list whenever any row is Silent", "card:quietGroupHtml")
t("clash", [True, False, True], DOC, ["An Off row may", "may not overlap each other"], "card:quietOverlapProblem")
t("spec_roundtrip", "Tu-Fr 06:00-08:00", DOC, "is saved back unchanged", "card:parseWindows/formatWindows")
t("reason_sched", True, DOC, "simply keeping the house at target", "card:reasonHtml")
t("heatunit", "SEK/kWh heat", DOC, "reads in your currency per kWh of heat", "card:seriesUnit")
t("cardtag", "heatpump-optimizer-card", DOC, "Must be `custom:heatpump-optimizer-card`.", "card:CARD_TAG")


@claim(DOC, "which pins it", 20, "const:MANUAL_PLAN_WINDOW_HOURS")
def pin_hours():
    from heatpump_optimizer import const
    return const.MANUAL_PLAN_WINDOW_HOURS


@claim(DOC, "The integration exposes the JS at", "/heatpump_optimizer_static/heatpump-optimizer-card.js", "frontend:URL")
def static_url():
    from heatpump_optimizer import frontend as f
    return f"{f.URL_BASE}/{f.CARD_FILENAME}"


@claim(DOC, "keep their `forecast` attribute out of the", True, "sensor:_unrecorded_attributes")
def forecast_unrecorded():
    from heatpump_optimizer import sensor
    cls = [v for v in vars(sensor).values() if isinstance(v, type) and "_plan_key" in vars(v)
           or isinstance(v, type) and v.__name__.endswith("PlanSensor")]
    return bool(cls) and all("forecast" in c._unrecorded_attributes for c in cls)


t("startmsg", [True, True, True], DOC, ["While Home Assistant is still starting", "first plan is being calculated, it says",
  "Home Assistant is already running with the sensor missing"], "card:noPlanHtml")
t("cfg_sv", True, DOC, "localized like the rest of the card", "card:parseConfig")
t("legacy_read", True, DOC, "are read once as a fallback", "card:Legend.load")
t("full_write", True, DOC, "Writes always go to the full key.", "card:Legend.save")
t("store_wins", True, DOC, "only sets the *initial* visibility", "card:Legend.load")
t("nodhw", [True, 0, ["space"]], DOC, "On an install whose setup says it has no hot", "card:hotWaterAbsent")
t("lanes", ["dhw", "space"], DOC, "as two editable lanes, hot", "card:ManualPlan.laneSpecs")
t("whatif_off", False, DOC, "which hides the slot lanes too", "card:ManualPlan.enabled")


@claim(DOC, "where `<version>` is the card's own version.", True, "card:CARD_VERSION + VERSION")
def card_version():
    js = (ROOT / JS).read_text()
    return f'const CARD_VERSION = "{(ROOT / "VERSION").read_text().strip()}";' in js
