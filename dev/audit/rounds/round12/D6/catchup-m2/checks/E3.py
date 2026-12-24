"""GROUP E3: card geometry and gestures (Chromium), remaining doc facts and card strings."""
import asyncio, functools, json, os, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from lib import claim, ROOT

DOC = "docs/dashboard-card.md"
JS = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
HERE = Path(__file__).parent


def _node(name):
    env = dict(os.environ)
    env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, check=True).stdout.strip()
    env["TZ"] = "UTC"
    out = subprocess.run(["node", str(HERE / name)], cwd=ROOT, capture_output=True, text=True, timeout=50, check=True, env=env).stdout
    return json.loads(next(l for l in out.splitlines() if l.startswith("@@"))[2:])


@functools.lru_cache(maxsize=1)
def web():
    return _node("_card3_probe.mjs")


@functools.lru_cache(maxsize=1)
def rig():
    return _node("_card4_probe.mjs")


def table(src, symbol, rows, file=DOC):
    """rows: (function name, getter, expected, quotes)."""
    for name, get, expect, quotes in rows:
        def f(get=get, src=src):
            return get(src())
        f.__name__ = name
        claim(file, quotes, expect, symbol)(f)


K = lambda key: (lambda d: d[key])

table(web, "chromium:card", [
    ("tile_no_chips", K("tile_chips"), 0, ["The chips and the footnote appear only in the enlarged view", "The chips live in the overlay"]),
    ("click_opens", K("click_opens"), True, ["Clicking anywhere on the card, or the expand button in its header"]),
    ("close_ways", K("close"), [True] * 4, ["Close it with the X, the Escape key, or by clicking outside it."]),
    ("viewbox", K("svg"), ["0 0 900", "none"], ["it is drawn with `preserveAspectRatio=\"none\"`"]),
    ("tabs", K("tabs"), ["Plan", "Setup", "Savings", "Advisor", "Health"], ["and its five pages — Plan, Setup, Savings, Advisor, Health"]),
    ("labelled", K("labelled"), "Heat pump plan", ["it is labelled with the card's title"]),
    ("chip_toggle", K("chip"), [True, True, True], ["Clicking a legend chip only toggles that series.", "chip hides/shows the series and rescales its panel"]),
    ("chart_role", K("role"), "group", ["The chart itself is `role=\"img\"` while it is only a picture"]),
    ("lane_buttons", K("lane_attrs"), ["button", "Heating lane. Press Enter to add a slot.", "button", "0", True],
     ["The lanes, and the editable slots on them, are real focus stops", "Press Enter to add a slot\", or a slot's own start and end times."]),
    ("lane_order", K("lane_order"), ["dhw", "space"], ["two editable lanes, hot water above heating"]),
    ("drag_move", K("move"), [True, True], ["Drag a block to move it, drag either edge to stretch it."]),
    ("drag_resize", K("resize"), [True, True], ["drag either edge to stretch it."]),
    ("drag_ceiling", K("ceiling"), [True, True], ["which is the earliest of three limits", "That is why the chart stops you dragging a slot beyond the window"]),
    ("drag_past", K("past"), True, ["because it cannot be rescheduled"]),
    ("tap_menu", K("tap"), "Add a heating slot here", ["Tap or click a lane without moving — or right-click it"]),
    ("right_menu", K("right"), "Remove this heating slot", ["offers to add a slot at that time, or to remove the one already there"]),
    ("enter_menu", lambda d: [d["kenter"], d["kspace"]], ["Remove this heating slot"] * 2, ["**Enter** or **Space** opens the same add/remove menu"]),
    ("delete_key", lambda d: [d["kdel"][0], d["kback"]], [1, 1], ["**Delete** or **Backspace** removes the focused slot outright."]),
    ("focus_to_lane", lambda d: d["kdel"][1], ["lane", "space"], ["so focus is deliberately moved to the lane the edit happened in"]),
    ("escape_menu", lambda d: [d["tap_esc"], d["right_esc"], d["kesc_focus"][2]], [[True, True], [True, True], True],
     ["**Escape** dismisses the menu, however it was opened, and returns focus", "Escape puts it back on the slot the menu was"]),
    ("draft_local", K("edit_local"), 0, ["Editing only builds a draft inside the card.", "Editing is local to the card; only the Simulate"]),
    ("zoom_reset", K("zoom"), [True, False, False], ["the reset button stays disabled until the view has", "A plain vertical scroll is deliberately left alone."]),
    ("zoom_hint", K("zoom_hint"), [True, "show the whole plan", True], ["cutting editing short, a `»` appears"]),
    ("zoom_back", K("zoom_back"), True, ["The reset button returns to the window the card was configured for."]),
    ("phone_legend", lambda d: d["phone_legend"][0], 1, ["on a phone it is a single row you scroll sideways"]),
    ("touch_controls", K("touch_ctl"), "1", ["is permanently visible on touch devices"]),
    ("tiles_two", K("tiles"), [4, 2, 4, 2], ["The tiles sit two across at every width", "Four tiles sit under the header"]),
    ("controls_fade", lambda d: [d["ctl"][0], d["ctl_focus"]], ["0", "1"], ["The row fades in when you hover the chart or focus one"]),
    ("reduced_motion", lambda d: d["rm_ctl"][1], "0s", ["is dropped entirely when the browser reports"]),
    ("short_no_controls", K("short_ctl"), False, ["all only when the plan is long enough to be worth zooming into"]),
    ("tooltip_side", K("tt"), ["right", "left", True, True], ["past the middle of the chart it opens to the left of the crosshair"]),
    ("setup_default", K("default_setup"), [True, 2], ["switch sits at the top of the Setup tab; Setup is the default"]),
    ("pv_beta", K("pv_beta"), True, ["schematic view is currently **BETA**"]),
    ("pv_unassigned", K("pv_unassigned"), [True, True], ["A sensor you have not assigned shows"]),
    ("pv_typical", K("pv_typical"), True, ["typical plumbing (not configured)"]),
    ("pv_tiles_bare", K("pv_tiles_bare"), ["Outdoor", "Heat output", "Hot water", "Indoor"], ["the stored-heat tile is left out without a house return sensor"]),
    ("pv_tiles_full", K("pv_tiles_full"), ["Outdoor", "Heat output", "COP now", "Stored", "Hot water", "Indoor"], ["A strip of figures above the plant shows outdoor temperature"]),
    ("pv_words", K("pv_prov"), [True, True], ["show the flow provenance"]),
    ("pv_narrow", lambda d: [d["pv_scroll_desktop"], d["pv_phone"]], ["none", [True, True]], ["on tablet and phone viewports it keeps a legible minimum width"]),
    ("pv_nobuffer", K("pv_nobuffer"), True, ["a missing buffer is drawn as one dashed header captioned"]),
])

table(web, "chromium:card process view", [
    ("js_legend", K("pv_legend"), True, ["color: temperature · tee dot: junction · bridge: crossing · arrows & dashes move with flow"]),
    ("js_typical", K("pv_typical"), True, ["typical plumbing (not configured)"]),
    ("js_nobuffer", K("pv_nobuffer"), True, ["no buffer configured"]),
    ("js_hint", lambda d: d["pv_phone"][1], True, ["Scroll sideways to inspect the full diagram."]),
], JS)


# setup captions, each against a describe_setup topology of the matching configuration
def _cap(variant, words):
    return lambda d: words in d["setup"][variant].replace(" | ", " ")


table(web, "topology:describe_setup + card:setupSvgHtml", [
    ("s_store", _cap("store", "stores up to 70 °C"), True, ["stores up to {t} °C"]),
    ("s_small", _cap("small", "too small to store"), True, ["too small to store"]),
    ("s_system", _cap("small", "System water (40 L)"), True, ["System water"]),
    ("s_novalve", _cap("novalve", "no mixing valve: delivery is not throttled"), True, ["no mixing valve: delivery is not throttled"]),
    ("s_woodcap", _cap("wood1", "modelled as heat into the heat-pump tank"), True, ["modelled as heat into the heat-pump tank"]),
    ("s_woodbox", _cap("wood1", "Wood furnace tank (500 L)"), True, ["Wood furnace tank ({v} L)"]),
    ("s_coil", _cap("coil", "refilled through a wood tank coil preheats the mains water"), True, ["refilled through a wood tank coil", "preheats the mains water"]),
    ("s_coiloff", _cap("coiloff", "coil configured, not modelled needs the two-tank layout"), True, ["coil configured, not modelled", "needs the two-tank layout"]),
    ("s_coilnone", _cap("wood1", "no hot-water coil wood heat only"), True, ["no hot-water coil", "wood heat only"]),
    ("s_4way", _cap("two", "4-way mixing valve (manual)"), True, ["4-way mixing valve"]),
    ("s_hptank", _cap("two", "Heat pump tank (300 L)"), True, ["Heat pump tank"]),
    ("s_rad", _cap("rad", "Lower floor (radiators)"), True, ["Lower floor (radiators)"]),
    ("s_slab", _cap("slab", "Lower floor (slab)"), True, ["Lower floor (slab)"]),
], JS)
table(web, "topology:describe_setup + card:setupSvgHtml", [
    ("d_coil_words", lambda d: [_cap("coil", "refilled through a wood tank coil")(d), _cap("coiloff", "coil configured, not modelled")(d),
                                _cap("wood1", "no hot-water coil")(d)], [True] * 3, ["the hot water tank says in words which of three"]),
])

table(rig, "card:rig", [
    ("overlay_live", lambda d: d["overlay"][:2], [48.5, None], ["the first visible sample is"]),
    ("overlay_floor", lambda d: d["overlay"][2:], [45, 40, 40], ["inside a configured demand window the lower dashed", "Outside the windows the published lower edge", "without rewriting the plan"]),
    ("band_once", K("band_title"), [True, True], ["That hover text also carries the sentence explaining what the", "They are named once"]),
    ("band_zero", K("zero_band"), False, ["with no width at all is not drawn"]),
    ("modelled", K("modelled"), [True, False], ["reads *Lower floor (modelled)* when no sensor measures it."]),
    ("wrong_entity", lambda d: "using sensor.heat_pump_optimizer_plan_space_heating" in d["wrong"] and "space_entity" in d["wrong"], True,
     ["the card warns naming `space_entity`", "the card warns naming `dhw_entity`", "the card warns naming `solar_entity`"]),
    ("narrative", lambda d: d["narr"][0], "4.0 kWh · 3.00 SEK in total", ["Folded, its header shows the total kWh and cost"]),
    ("why_lead", lambda d: d["why"][0], "Price rank ↓ −60%", ["Folded, its header shows the reason pushing hardest."]),
    ("why_arrows", lambda d: all(w in d["why"][1] for w in ("↑ +20%", "↓ −60%", "· 0%")), True, ["with an arrow"]),
    ("score_evidence", lambda d: "samples per outdoor band, 20 needed" in d["score_parts"][1][3] and "2 refused" in d["score_parts"][1][3], True,
     ["shows its evidence", "one row per part of the score"]),
    ("tiles_sum", K("tiles"), [True, True], ["the electricity the plan expects the heat pump to draw"]),
    ("dup_error", K("dup"), [1, True], ["The card itself logs an", "Only one copy of the card can be active"]),
    ("no_deps", K("no_deps"), True, ["there is **no** dependency on"]),
    ("hist_no_api", K("hist_none"), None, ["keeps the forward-only pan."]),
    ("hist_48", K("hist_left"), 48, ["the card does scroll back into it"]),
    ("hist_12", lambda d: d["hist_chunk"][1], 12, ["history is fetched from Home Assistant's recorder lazily"]),
    ("hist_empty", K("hist_empty"), [True, True, None], ["If the recorder answers nothing"]),
    ("hist_split", K("hist_split"), [[2, 0], [0, 3]], ["on the hot-water series while the pump was in hot-water mode"]),
])
table(rig, "card:HistorySource", [
    ("js_no_history", lambda d: d["hist_empty"][1], True, ["No recorded history for these sensors"]),
    ("js_why_none", K("why_none"), "No data", ["No data"]),
], JS)

# ---------------------------------------------------------------- health input names against the options form
_EN = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())["options"]


import text_ledger
_UNITS = [" ".join(t.split()) for _u, _l, _k, t in text_ledger.enumerate_units(str(ROOT), [JS], "D6")]


def _is_unit(q):
    return any(q in u for u in _UNITS)


def _labels():
    out = {}

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k == "data" and isinstance(v, dict):
                    for kk, vv in v.items():
                        out.setdefault(kk, set()).add(re.sub(r"\s*\(optional\)", "", vv))
                walk(v)
    walk(_EN)
    return out


_LAB = _labels()
for _m in re.finditer(r'^    "health\.input_(\w+?_entity|compressor_freq_sensor)": ("(?:[^"\\]|\\.)*"),$',
                      (ROOT / JS).read_text().split("\n  sv: {")[0], re.M):
    _key, _text = _m.group(1), json.loads(_m.group(2))
    if not _is_unit(_text):
        continue

    def _f(key=_key, text=_text):
        return text if text in _LAB.get(key, set()) else sorted(_LAB.get(key, ()))
    _f.__name__ = "label_" + _key
    claim(JS, _text, _text, "translations/en.json options field label")(_f)


# ---------------------------------------------------------------- input problem words
@claim(DOC, "failing input says what is wrong in words",
       ["implausible", "missing_entity", "not_boolean", "not_numeric", "stale", "unavailable", "unknown_value"],
       "inputs:InputReader problem codes")
def problem_codes():
    """Every problem code the reader can publish, against the seven the sentence lists."""
    from heatpump_optimizer import inputs
    text = next(v for v in vars(inputs).values() if isinstance(v, dict) and "implausible" in v and "no_flow" in v)
    return sorted(text)


# ---------------------------------------------------------------- COP refusals, driven
def _fold(reference, heat=None, cop=None, config=None, commanded=2.0):
    import r12_d6_coordinator_claims as cc
    _h, _e, coord = cc._seed_coordinator("minimal", config or {})
    return coord._fold_cop_evidence(commanded, 2.0, heat, reference, observed_cop=cop)


@claim(JS, "Space heating and hot water shared the interval, so neither can be judged.", "blended_duty", "coordinator:_fold_cop_evidence")
def cop_blended():
    return _fold((None, False, None))


@claim(JS, "(0.1 or lower), so there was nothing to compare against.", ["modelled_cop", False], "coordinator:_fold_cop_evidence")
def cop_modelled():
    return [_fold((0.1, False, None)), _fold((0.2, False, None)) == "modelled_cop"]


@claim(JS, "The measured efficiency was outside the plausible range.", "observed_cop", "coordinator:_fold_cop_evidence")
def cop_observed():
    return _fold((3.0, False, None), cop=0.05, config={"heat_pump_cop_entity": "sensor.cop"})


@claim(JS, "The COP sensor gave no usable reading in the interval.", "no_cop_reading", "coordinator:_fold_cop_evidence")
def cop_nocop():
    return _fold((3.0, False, None), config={"heat_pump_cop_entity": "sensor.cop"})


@claim(JS, "The heat meter gave no usable reading in the interval.", "no_heat_reading", "coordinator:_fold_cop_evidence")
def cop_noheat():
    return _fold((3.0, False, None), config={"heat_pump_thermal_power_entity": "sensor.th"})


@claim(JS, "The heat pump ran too little in the interval to judge.", ["duty_floor", None], "accuracy:MeasuredCop.judge_floor")
def cop_floor():
    from heatpump_optimizer import accuracy, thermal_model as tm
    p = tm.ThermalParameters()
    return [accuracy.MeasuredCop.judge_floor(0.01, 0.01, p), accuracy.MeasuredCop.judge_floor(2.0, 2.0, p)]


@claim(JS, "The power draw departed from what the plan asked for.", "draw_off_ask", "accuracy:MeasuredCop.judge_floor")
def cop_offask():
    from heatpump_optimizer import accuracy, thermal_model as tm
    return accuracy.MeasuredCop.judge_floor(2.0, 2.0, tm.ThermalParameters(), experiment=True)


# ---------------------------------------------------------------- score reasons and drivers
@claim(JS, "No house model: thermal mass or heat loss is not configured.", "no_house_model", "coordinator:envelope_score")
def sc_nomodel():
    from heatpump_optimizer import coordinator as co, thermal_model as tm
    p = tm.ThermalParameters()
    p.two_zone_enabled = False
    p.heat_loss_coefficient = 0.0
    return co.envelope_score(p, 10000, {}, {})[1]


@claim(JS, "Still learning the house's heat loss.", "heat_loss_learning", "coordinator:envelope_score")
def sc_learning():
    from heatpump_optimizer import coordinator as co, thermal_model as tm
    return co.envelope_score(tm.ThermalParameters(), 0, {}, {})[1]


@claim(JS, "Not enough COP data yet to watch the heat pump.", "cop_watch_learning", "coordinator:machine_score")
def sc_cop():
    from heatpump_optimizer import coordinator as co
    return co.machine_score({}, 0.0, True)[1]


@claim(JS, "Reset after a run of free-price days; waiting for a priced day.", ["free_price_reset", "no_scored_day"], "coordinator:operation_reason")
def sc_free():
    from heatpump_optimizer import coordinator as co
    return [co.operation_reason({"free_streak": 1e9}), co.operation_reason({})]


# ---------------------------------------------------------------- why-now directions
def _pushes():
    from heatpump_optimizer import slot_drivers
    n = 40
    h = SimpleNamespace(n_steps=n, dt=0.25, temp_max_bounds=np.full(n, 24.0), comfort_floors=None, temp_min_bounds=np.full(n, 20.0),
                        mold_floors=np.full(n, 21.0), away_floor_drops=np.full(n, 1.0), room_lifts=np.full(n, 0.5), prices=np.arange(n, dtype=float),
                        outdoor_temps=np.linspace(5, -5, n), heat_loss_factors=np.ones(n), solar_gains=np.zeros(n))
    return slot_drivers.space_pushes(h, np.full(n, 20.5), 4.0)


for _q, _code, _sign in (("in this slot; it only ever pushes toward running.", "mold_guard", [True, False]),
                         ("How far a room below its target lifts the comfort floor in this slot; it only ever pushes toward running.", "room_lift", [True, False]),
                         ("How far away mode or the holiday schedule lowers the lowest allowed temperature; it only ever pushes toward idle.", "away", [False, True])):
    def _w(code=_code):
        v = _pushes()[code]
        return [bool((v > 0).any()), bool((v < 0).any())]
    _w.__name__ = "why_" + _code
    claim(JS, _q, _sign, "slot_drivers:space_pushes")(_w)


@claim(JS, "below the middle pushes toward running, above it toward idle.", [True, False], "slot_drivers:space_pushes")
def why_comfort():
    from heatpump_optimizer import slot_drivers
    n = 4
    def push(room):
        h = SimpleNamespace(n_steps=n, dt=0.25, temp_max_bounds=np.full(n, 24.0), comfort_floors=None, temp_min_bounds=np.full(n, 20.0),
                            mold_floors=None, away_floor_drops=None, room_lifts=None, prices=np.arange(n, dtype=float),
                            outdoor_temps=np.zeros(n), heat_loss_factors=np.ones(n), solar_gains=np.zeros(n))
        return slot_drivers.space_pushes(h, np.full(n, room), 4.0)["comfort_floor"][0]
    return [bool(push(21.0) > 0), bool(push(23.0) > 0)]


# ---------------------------------------------------------------- savings waits
for _q, _code, _rows in (
        ("Waiting for a day of this month to settle", "open_month_coverage", [{"savings_sek": 1}]),
        ("This month began on an earlier saving reference; next month states its saving", "old_basis", [{"estimated": True, "old_basis": True}]),
        ("This month's reference is under half the metered energy, so no saving is stated", "below_meter_floor", [{"estimated": True, "below_meter_floor": True}]),
        ("A heat source's fuel has no price this month, so no saving is stated", "fuel_unpriced", [{"estimated": True}])):
    def _s(rows=_rows):
        from heatpump_optimizer import ledger
        return ledger.savings_wait_reason(rows)
    _s.__name__ = "wait_" + _code
    claim(JS, _q, _code, "ledger:savings_wait_reason")(_s)


# ---------------------------------------------------------------- heat price, frontend, diagnostics
@claim(DOC, "these heat-price series have no", [None, 0.25], "heat_price:heat_prices(cooling)")
def cooling_price():
    from heatpump_optimizer import heat_price as hp
    return [hp.heat_prices([1.0], [4.0], 1, True)[0], hp.heat_prices([1.0], [4.0], 1, False)[0]]


@claim(DOC, "combi store, whose hot water is priced with the space heating.", [], "heat_price:dhw_cops(combi)")
def combi_price():
    from heatpump_optimizer import heat_price as hp
    return hp.dhw_cops(None, np.zeros(4), None, np.zeros(4), 0.3)


class _Res:
    def __init__(self, items):
        self.items, self.created, self.loaded = items, [], True

    def async_items(self):
        return self.items

    async def async_create_item(self, data):
        self.created.append(data)

    async def async_update_item(self, _id, data):
        self.created.append(data)


def _register(items, mode="storage"):
    import logging
    from heatpump_optimizer import frontend as f
    res = _Res(items)
    msgs = []
    h = logging.Handler()
    h.emit = lambda r: msgs.append(r.levelname)
    log = logging.getLogger(f.__name__)
    log.addHandler(h)
    try:
        asyncio.run(f._register_lovelace_resource(SimpleNamespace(data={"lovelace": SimpleNamespace(mode=mode, resources=res)}),
                                                  f"{f.URL_BASE}/{f.CARD_FILENAME}?v=1"))
    finally:
        log.removeHandler(h)
    return res, msgs


@claim(DOC, "the Lovelace resource is registered for you on setup.", [1, "module", 0], "frontend:_register_lovelace_resource")
def resource_registered():
    a, _ = _register([])
    b, _ = _register([], "yaml")
    return [len(a.created), a.created[0].get("res_type"), len(b.created)]


@claim(DOC, "integration writes a warning to the Home Assistant log when it finds a second", True, "frontend:_register_lovelace_resource")
def resource_warns():
    _r, msgs = _register([{"url": "/local/heatpump-optimizer-card.js", "id": "a", "type": "module"}])
    return "WARNING" in msgs


@claim(DOC, "the token, the entry name, every", [False] * 5, "diagnostics:async_get_config_entry_diagnostics")
@claim(JS, "with tokens, names, people, calendars and locations removed.", [False] * 5, "diagnostics:async_get_config_entry_diagnostics")
def diag_redacted():
    import r12_d6_coordinator_claims as cc
    from heatpump_optimizer import diagnostics
    hass, entry, coord = cc._seed_coordinator("minimal", {
        "away_presence_entity": "person.zed", "holiday_calendar_entity": "calendar.fam",
        "tibber_token": "SECRET456", "latitude": 59.1234, "longitude": 18.4321})
    coord.data = coord._build_data_dict()
    t = json.dumps(asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry)), default=str)
    return [w in t for w in ("person.zed", "calendar.fam", "SECRET456", "59.1234", "18.4321")]


# ---------------------------------------------------------------- what the backend emits, through the card's words
# learner_progress() output -> the Health row's words
for _name, _key, _quote, _text in (
        ("wait_colder", "wait_colder", "it learns when it is cold enough outside", "Waiting: it learns when it is cold enough outside."),
        ("wait_darker", "wait_darker", "it learns in the dark hours", "Waiting: it learns in the dark hours."),
        ("wait_sunnier", "wait_sunnier", "it learns in sunshine", "Waiting: it learns in sunshine."),
        ("wait_other", "wait_other", "Waiting for conditions it can learn in.", "Waiting for conditions it can learn in."),
        ("counting", "count", "Learning: {pct} % of the samples it needs.", "Learning: 25 % of the samples it needs. About 3 days until learned."),
        ("eta", "count", "About {d} days until learned.", "Learning: 25 % of the samples it needs. About 3 days until learned."),
        ("settling", "settle", "Settling on its value: {pct} %.", "Settling on its value: 40 %."),
        ("paused_boost", "boost", "Paused after a boost until {time}.", "Paused after a boost until 01:00 AM tomorrow."),
        ("paused_any", "boost_any", "Paused while a boost runs.", "Paused while a boost runs."),
        ("paused_held", "held", "Paused until its inputs are usable again.", "Paused until its inputs are usable again.")):
    def _l(key=_key):
        return rig()["learner"][key]
    _l.__name__ = "learner_" + _name
    claim(JS, _quote, _text, "learner_progress:learner_progress + card:learnerPhase")(_l)

# payload.REASON_* -> the tooltip's words
for _code, _words in (("cheap_price", "Cheapest hours"), ("comfort_floor", "Holding the minimum temperature"),
                      ("room_floor", "Lifting the floor for a room below its target"), ("preheat_weather", "Pre-heating before colder weather"),
                      ("scheduled", "Keeping the house at target"), ("terminal_value", "Leaving the house warm past the horizon"),
                      ("dhw_window", "Charging the tank inside a hot water window"), ("dhw_ready", "Getting the tank ready for a demand window"),
                      ("dhw_preheat", "Charging the tank outside the hot water windows"), ("legionella", "Anti-legionella cycle"),
                      ("system_identification", "Measuring the house (step-response test)"), ("untagged", "No plan step to attribute it to"),
                      ("manual_plan", "You scheduled this"), ("comfort_mode", "Comfort mode you selected")):
    def _r(code=_code):
        return rig()["reason_words"].get(code)
    _r.__name__ = "reason_" + _code
    if _is_unit(_words):
        claim(JS, _words, _words, "payload:REASON_* + card:reasonHtml")(_r)

# accuracy.COP_REFUSED_* -> the Health page's reason (mapping only; the guards driven above are separate checks)
for _code, _words in (("draw_distorted", "The power draw was distorted by something else in the interval."),
                      ("frost_band", "Skipped in the frost band, where defrosting distorts the reading."),
                      ("cop_learning_off", "Learning the COP correction is turned off in the options."),
                      ("awaiting_draw_evidence", "Waiting to see whether the power draw follows the plan."),
                      ("no_measured_power", "Waiting for a power reading from the heat pump."),
                      ("span_open", "Waiting for the meter span to close."),
                      ("unaligned_meters", "The heat and power meters were not read at the same moments.")):
    def _c(code=_code):
        return rig()["cop_words"].get(code)
    _c.__name__ = "copword_" + _code
    claim(JS, _words, _words, "accuracy:COP_REFUSED_* + card:copState")(_c)


@claim(JS, "Skipped in the frost band, where defrosting distorts the reading.", [True, False], "defrost:in_frost_band")
def frost_band():
    from heatpump_optimizer import defrost
    return [bool(defrost.in_frost_band(1.0)), bool(defrost.in_frost_band(15.0))]

