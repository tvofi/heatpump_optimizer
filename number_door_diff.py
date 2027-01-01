"""R13-NUMBER-DOOR: every converted place, before and after, on the same values.

usage: NUMBER_DOOR_REPO=<a clone> python3 number_door_diff.py <before sha> <after sha> [name part]

Both versions are imported from git objects side by side (gitpkg.py). Each row calls the
production function with each probe value and prints where the two answers differ. A row that
differs on a bool, a nan, an infinity or an int past a double is the group's stated change
when the new answer is the place's own answer to a word; every other difference is marked
LOOK and is a finding unless the group's text names it.
"""
from __future__ import annotations

import asyncio
import importlib
import json
import logging
import math
import os
import sys
import warnings
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gitpkg  # noqa: E402

BEFORE, AFTER = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
gitpkg.mount_dir(AFTER, "tests/hastub")
gitpkg.mount_pkg("before_hpo", BEFORE)
gitpkg.mount_pkg("after_hpo", AFTER)
logging.disable(logging.CRITICAL)
warnings.simplefilter("ignore")

import numpy as np  # noqa: E402

NAN, INF, HUGE = float("nan"), float("inf"), 10 ** 400
STAMP, NOW = "2026-01-10T00:00:00+00:00", datetime(2026, 1, 10, tzinfo=timezone.utc)
VALUES = {
    "a comma": "21,5", "a unit": "21.5 °C", "unknown": "unknown", "unavailable": "unavailable",
    "empty": "", "None": None, "True": True, "False": False, "a list": [1.0], "nan": NAN, "inf": INF, "-inf": -INF,
    "minus zero": -0.0, "10**400": HUGE, "1e308": 1e308, "2**31+1": 2 ** 31 + 1, "10**17": 10 ** 17, "text nan": "nan",
    "text Infinity": "Infinity", "text 1e400": "1e400", "spaces": " 21.5 ", "text 21.5": "21.5", "text 3": "3", "text 3.0": "3.0",
    "text -1": "-1", "text 1_0": "1_0", "0": 0, "1": 1, "3": 3, "3.0": 3.0, "3.7": 3.7, "0.5": 0.5, "21.5": 21.5, "-1": -1, "-0.5": -0.5,
    "np.float64(2.5)": np.float64(2.5), "np.float32(2.5)": np.float32(2.5), "np.float32(nan)": np.float32(NAN),
    "np.int64(3)": np.int64(3), "Decimal(2.5)": Decimal("2.5"), "a dict": {"a": 1}, "a tuple": (1.0, 2.0), "text 12": "12",
}
#: The values whose refusal is the group's stated change.
STATED = {"True", "False", "nan", "inf", "-inf", "10**400", "text nan", "text Infinity", "text 1e400", "np.float32(nan)"}

#: A row where not one of these gives an answer never reaches its place, and proves nothing.
GOOD = {"text 21.5", "text 3", "1", "3", "3.0", "0.5", "21.5", "a list"}


class Pkg:
    def __init__(self, name):
        self._name = name

    def __getattr__(self, mod):
        return importlib.import_module(f"{self._name}.{mod}")


P = {"before": Pkg("before_hpo"), "after": Pkg("after_hpo")}


def show(value, depth=0):
    """One comparable text for an answer, whichever package it came from."""
    if isinstance(value, np.ndarray):
        value = value.tolist()
    if isinstance(value, np.generic):
        return show(value.item(), depth)
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return repr(value)
    if isinstance(value, float):
        return repr(round(value, 9)) if math.isfinite(value) else repr(value)
    if isinstance(value, int):
        return repr(value) if abs(value) < 1e30 else "<a huge int>"
    if isinstance(value, dict) or type(value).__name__ == "mappingproxy":
        return "{" + ", ".join(f"{show(k)}: {show(v, depth + 1)}" for k, v in value.items()) + "}"
    if isinstance(value, tuple) and hasattr(value, "_fields"):
        return type(value).__name__ + show(tuple(value), depth + 1)
    if isinstance(value, (list, tuple)) or type(value).__name__ == "deque":
        return "[" + ", ".join(show(v, depth + 1) for v in value) + "]"
    if isinstance(value, (datetime, timedelta)):
        return repr(value)
    if hasattr(value, "__dict__") and depth < 6:
        return type(value).__name__ + show(vars(value), depth + 1)
    if hasattr(type(value), "__slots__") and depth < 6:
        return type(value).__name__ + show({k: getattr(value, k, None) for k in type(value).__slots__}, depth + 1)
    return type(value).__name__


def middle(a, b):
    """The two answers, cut to where they differ."""
    if len(a) + len(b) < 170:
        return f"{a} -> {b}"
    i = 0
    while i < min(len(a), len(b)) and a[i:i + 1] in (b[i:i + 1],):
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] in (b[-1 - j],):
        j += 1
    lo = max(0, i - 24)
    return f"..{a[lo:len(a) - j + 8][:120]} -> ..{b[lo:len(b) - j + 8][:120]}"


def said(call, p, v):
    try:
        return show(call(p, v))
    except Exception as err:  # noqa: BLE001 - the kind of refusal is the measurement
        return f"raises {type(err).__name__}"


ROWS: dict[str, object] = {}


def row(name):
    def keep(fn):
        ROWS[name] = fn
        return fn
    return keep


# -- the readers themselves ------------------------------------------------------------------
ROWS["const.finite_float"] = lambda p, v: p.const.finite_float(v)
ROWS["const.typed_number"] = lambda p, v: p.const.typed_number(v)

# -- live inputs: the state machine holds text ------------------------------------------------


class States:
    def __init__(self, state):
        self.state = state

    def get(self, _entity):
        return self.state


class Hass:
    """A stand-in the integration can hold by weak reference, as it holds the real one."""

    def __init__(self, state):
        self.states, self.data = States(state), {}
        self.config = NS(units=NS(temperature_unit="\u00b0C"), language="en")


def reading(p, v, unit, key="indoor_temp_entity", method="read"):
    state = NS(state=v, attributes={} if unit is None else {"unit_of_measurement": unit}, last_updated=NOW, last_reported=NOW, last_changed=NOW)
    inputs = p.inputs
    hass = Hass(state)
    reader = inputs.InputReader(hass, {key: "sensor.x"}, now=lambda: NOW)
    got = getattr(reader, method)(key)
    return got.value, got.problem, got.unit


#: Every key with an age limit, a plausible window or a ceiling.
KEYS = sorted({*P["after"].const.INPUT_MAX_AGE_MINUTES, *P["after"].const.INPUT_PLAUSIBLE_RANGE_C,
               *P["after"].inputs.INPUT_POWER_MAX_KW})


def every_key(p, v, unit, method):
    return {key: reading(p, v, unit, key, method) for key in KEYS}


for _unit in (None, "°C", "°F", "K", "W", "kW", "MW", "Wh", "kWh", "MWh", "furlong"):
    ROWS[f"inputs.read, unit {_unit}"] = lambda p, v, u=_unit: reading(p, v, u)
for _unit in (None, "W", "kW", "MW", "furlong"):
    ROWS[f"inputs.read_power_kw, unit {_unit}"] = lambda p, v, u=_unit: reading(p, v, u, "power_entity", "read_power_kw")
for _unit in (None, "", "\u00b0C", "\u00b0F", "K", "W", "kW", "MW", "Wh", "kWh", "MWh", "%", "l/min", "m\u00b3/h", "SEK/kWh", "furlong"):
    ROWS[f"inputs.read, every key, unit {_unit!r}"] = lambda p, v, u=_unit: every_key(p, v, u, "read")
    ROWS[f"inputs.read_power_kw, every key, unit {_unit!r}"] = lambda p, v, u=_unit: every_key(p, v, u, "read_power_kw")
    ROWS[f"inputs.read_flow_kg_s, every key, unit {_unit!r}"] = lambda p, v, u=_unit: every_key(p, v, u, "read_flow_kg_s")


@row("inputs.read_room")
def _(p, v):
    state = NS(state=v, attributes={"unit_of_measurement": "\u00b0F"}, last_updated=NOW, last_reported=NOW, last_changed=NOW)
    reader = p.inputs.InputReader(Hass(state), {}, now=lambda: NOW)
    got = p.inputs.read_room(reader, "sensor.x")
    return got
ROWS["debugger.trace_cell, a sensor"] = lambda p, v: p.debugger.trace_cell("sensor.t", v)
ROWS["debugger.trace_cell, a select"] = lambda p, v: p.debugger.trace_cell("select.t", v)
ROWS["fault_log.flag_text, a sensor"] = lambda p, v: p.fault_log.flag_text("sensor.fault", v)
ROWS["fault_log.flag_text, a binary sensor"] = lambda p, v: p.fault_log.flag_text("binary_sensor.fault", v)
for _slot in ("night_start_hour", "silent", "mode", "space_setpoint"):
    def _observed(p, v, slot=_slot):
        slots = p.pump_slots
        slot = slot if slot in ("silent", "mode", "space_setpoint") else next(k for k in p.arbiter_record.NIGHT_KEYS if k.endswith("_hour"))
        keep, slots.slot_entity = slots.slot_entity, lambda _config, _slot: "number.x"
        try:
            return slots.observed(NS(states=States(NS(state=v, attributes={})), data={}), {}, slot)
        finally:
            slots.slot_entity = keep
    if _slot != "space_setpoint":
        ROWS[f"pump_slots.observed, {_slot}"] = _observed


@row("coordinator._parse_ecl110_state, the payload")
def _(p, v):
    return p.coordinator._parse_ecl110_state(v)


@row("coordinator._parse_ecl110_state, displace")
def _(p, v):
    return p.coordinator._parse_ecl110_state(json.dumps({"displace": v, "effective_displace": 1}))


@row("coordinator._parse_ecl110_state, effective")
def _(p, v):
    return p.coordinator._parse_ecl110_state(json.dumps({"displace": 1, "effective_displace": v}))


@row("coordinator._parse_ecl110_state, bare json")
def _(p, v):
    return p.coordinator._parse_ecl110_state(json.dumps(v))


for _field in ("temperature", "wind_speed", "precipitation", "humidity", "solar_irradiance", "native_solar_irradiance"):
    ROWS[f"coordinator._plausible_forecast_rows, {_field}"] = lambda p, v, f=_field: p.coordinator._plausible_forecast_rows([{f: v}])[0][f]


@row("open_meteo place (coordinator._solar_location), the option")
def _(p, v):
    cls = p.coordinator.HeatPumpOptimizerCoordinator
    held = object.__new__(cls)
    held.__dict__.update(_ctx=NS(_config=NS(solar_location={"latitude": v, "longitude": 18})), hass=NS(config=NS(latitude=59.5, longitude=17.5), data={}))
    return held._solar_location()


@row("open_meteo place (coordinator._solar_location), the home")
def _(p, v):
    cls = p.coordinator.HeatPumpOptimizerCoordinator
    held = object.__new__(cls)
    held.__dict__.update(_ctx=NS(_config=NS(solar_location=None)), hass=NS(config=NS(latitude=v, longitude=17.5), data={}))
    return held._solar_location()


ROWS["coordinator.plan_stale_limit_minutes"] = lambda p, v: p.coordinator.plan_stale_limit_minutes(NS(optimization_interval=v))


def _loaded(p, method, store, key, stored, out):
    cls = p.coordinator.HeatPumpOptimizerCoordinator
    held = object.__new__(cls)

    async def read():
        return stored
    held.__dict__.update({store: NS(async_load=read, key=key, bounded=()), "hass": NS(data={}), "entry": NS(entry_id="e"),
                          "_ctx": NS(_config=NS(outage_recovery_enabled=False))}, **out)
    return held, asyncio.run(getattr(held, method)())


@row("coordinator energy total")
def _(p, v):
    held, _got = _loaded(p, "_async_load_energy_totals", "_energy_store", "energy", {"space_kwh": v, "space_cost": v},
                         {"_energy_totals": {"space_kwh": 1.0, "space_cost": 1.0}})
    return held._energy_totals


@row("coordinator operation score")
def _(p, v):
    held, _got = _loaded(p, "_async_load_ledger", "_ledger_store", "ledger", {"operation_score": v},
                         {"_operation_score": "kept", "_start_counter": NS(restore=lambda _r: None), "_book_starts": lambda _r: None,
                          "_entry_released": True, "_ledger": None, "_month_reports": {}, "_score_day": {}})
    return held._operation_score


@row("driving_grade.restore")
def _(p, v):
    held = {"kept": 1.0}
    code = p.driving_grade.CODES[0]
    p.driving_grade.restore(held, {code: v}, lambda part: p.store_schema.admitted("ledger", {"operation_drivers": part}))
    return held


# -- options and forms -----------------------------------------------------------------------
ROWS["entry_config._whole"] = lambda p, v: p.entry_config._whole(v, 9)
ROWS["config_flow._peak_window_as_int"] = lambda p, v: p.config_flow._peak_window_as_int({p.const.CONF_PEAK_TARIFF_WINDOW: v}, {}, {})[p.const.CONF_PEAK_TARIFF_WINDOW]
ROWS["grid_fee.peak_window_shown"] = lambda p, v: p.grid_fee.peak_window_shown({p.const.CONF_PEAK_TARIFF_WINDOW: v})
ROWS["grid_fee._parse_rule"] = lambda p, v: p.grid_fee._parse_rule(f"08:00-10:00 = {v}").rate
ROWS["cop_law._row_values"] = lambda p, v: p.cop_law._row_values(f"{v}")
ROWS["cop_law._row_values, two"] = lambda p, v: p.cop_law._row_values(f"2; {v}")


@row("config_flow._widen_to_fit")
def _(p, v):
    sel = p.config_flow.selector
    got = p.config_flow._widen_to_fit(sel.NumberSelector(sel.NumberSelectorConfig(min=0, max=10)), [v])
    return None if got is None else (got.config if hasattr(got, "config") else show(got))


for _kw in ({}, {"gt_zero": True}, {"min_val": 1.0}):
    def _field_row(p, v, kw=_kw):
        errors = {}
        return p.scenario_offer._finite_field(errors, {"x": v}, "x", **kw), list(errors)
    ROWS[f"scenario_offer._finite_field {_kw}"] = _field_row


@row("thermal_model.clamp, a mass")
def _(p, v):
    params = p.thermal_model.ThermalParameters()
    params.room_thermal_mass = v
    params.clamp()
    return params.room_thermal_mass


@row("thermal_model.clamp, the window area")
def _(p, v):
    params = p.thermal_model.ThermalParameters()
    params.window_area = v
    params.clamp()
    return params.window_area


def _gains(p, hour, profile):
    params = p.thermal_model.ThermalParameters()
    params.internal_gains_profile = profile
    return p.thermal_model.ThermalModel(params).internal_gains_at(hour)


ROWS["thermal_model.internal_gains_at, the hour"] = lambda p, v: _gains(p, v, [0.5 + h / 100 for h in range(24)])
ROWS["thermal_model.internal_gains_at, an hour's gain"] = lambda p, v: _gains(p, 3.0, [v] * 24)
ROWS["thermal_model.internal_gains_at, an array"] = lambda p, v: _gains(p, 3.0, np.full(24, 0.25))
ROWS["thermal_model.internal_gains_at, 23 hours"] = lambda p, v: _gains(p, 3.0, [0.25] * 23)

# -- prices ----------------------------------------------------------------------------------
ROWS["price_model.apply_price_adjustments"] = lambda p, v: [r["total"] for r in p.price_model.apply_price_adjustments([{"total": v}], 1.25, 0.1)]
ROWS["price_model._entries_by_day, the total"] = lambda p, v: p.price_model._entries_by_day([{"starts_at": STAMP, "total": v}])
ROWS["price_model._entries_by_day, the start"] = lambda p, v: p.price_model._entries_by_day([{"starts_at": v, "total": 1.0}])
ROWS["price_model._stored_rows"] = lambda p, v: p.price_model._stored_rows([[1.0, v], [1.0, 2.0]], 2, "x")
ROWS["price_model._stored_counts"] = lambda p, v: p.price_model._stored_counts([v, 4])
ROWS["duty_legs.priced_pair"] = lambda p, v: p.duty_legs.priced_pair([v, 1.0])
ROWS["duty_legs.priced_pair, the pair"] = lambda p, v: p.duty_legs.priced_pair(v)

# -- published figures -----------------------------------------------------------------------
ROWS["entity.payload_number"] = lambda p, v: p.entity.payload_number(v)
ROWS["entity.payload_number, int"] = lambda p, v: p.entity.payload_number(v, int)
ROWS["issued_forecasts._is_real_int"] = lambda p, v: p.issued_forecasts._is_real_int(v)
ROWS["issued_forecasts._is_nonneg_finite"] = lambda p, v: p.issued_forecasts._is_nonneg_finite(v)
ROWS["issued_forecasts._fmt_num"] = lambda p, v: p.issued_forecasts._fmt_num(v, 2)
ROWS["boost._due_inside_horizon"] = lambda p, v: p.boost._due_inside_horizon(NS(data={"dhw_legionella_due_in_hours": v, "horizon_hours": 24.0}))
ROWS["boost._due_inside_horizon, the horizon"] = lambda p, v: p.boost._due_inside_horizon(NS(data={"dhw_legionella_due_in_hours": 2, "horizon_hours": v}))
ROWS["diagnostics._over_age"] = lambda p, v: p.diagnostics._over_age({"problem": "p", "age_minutes": v, "max_age_minutes": 0})


@row("diagnostics aged minutes")
def _(p, v):
    data = {"input_ages_minutes": {"a": v}, "input_problems": [], "input_ages_at": STAMP}
    return p.diagnostics._inputs_at(data, NOW + timedelta(minutes=7)).get("input_ages_minutes")


ROWS["notifier._comfort"] = lambda p, v: {k: o[-1] if isinstance(o, tuple) else o for k, o in (p.notifier._comfort(
    {"min_temperature": 18.0, "horizon": {"t": ["x", "y"], "room": [v, 17.0], "space_reason": ["x", "y"]}}) or {}).items()}
ROWS["notifier._manual"] = lambda p, v: sorted(p.notifier._manual({"manual_plan": {"active": True, "released_space": [{"step": v}], "expires_at": "x"}}) or {})


@row("plan_breach.breach_of")
def _(p, v):
    return p.plan_breach.breach_of({"mode": p.const.MODE_AUTO, "predictive_info": {p.plan_breach._FIGURE["space"]: v}}, "space")


ROWS["learner_progress._snapshot_count"] = lambda p, v: p.learner_progress._snapshot_count({"learners": {"thermal_learning": {"n": v}}}, ("n",))
ROWS["topology.rank_sensor_advisor"] = lambda p, v: p.topology.rank_sensor_advisor({}, [v, 2.0])


@row("accuracy.delivered_ratio")
def _(p, v):
    return p.accuracy.delivered_ratio(NS(predicted_power_kw=v, actual_power_kw=2.0)), p.accuracy.delivered_ratio(NS(predicted_power_kw=2.0, actual_power_kw=v))


def _plan(p, **over):
    plan = {"room": [20.0, 20.5, 21.0], "space": [1.0, 2.0], "dhw": [], "prices": [2.0, 3.0], **over}
    return p.accuracy.plan_promise(NOW, 0.5, plan["room"], plan["space"], plan["dhw"], plan["prices"])


for _part in ("room", "space", "dhw", "prices"):
    ROWS[f"accuracy.plan_promise, a {_part} step"] = lambda p, v, k=_part: _plan(p, **{k: [v, 20.0, 20.0][: 3 if k == "room" else 2]})
ROWS["accuracy.plan_promise, arrays"] = lambda p, v: _plan(p, space=np.array([1.0, 2.0]), room=np.array([20.0, 20.5, 21.0]), prices=np.array([2.0, 3.0]))
ROWS["accuracy.plan_promise, no dhw"] = lambda p, v: _plan(p, dhw=v if v is None else [])


@row("diagnosis.attribute, an input")
def _(p, v):
    tm = p.thermal_model
    model = tm.ThermalModel(tm.ThermalParameters.from_config({}))
    state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    return p.diagnosis.attribute(model, state, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": v}, 21.0)


@row("diagnosis.attribute, the plan's input")
def _(p, v):
    tm = p.thermal_model
    model = tm.ThermalModel(tm.ThermalParameters.from_config({}))
    state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    return p.diagnosis.attribute(model, state, {"electrical_power": 1.0, "outdoor_temp": 0.0, "wind_speed": v, "dt_hours": 0.25}, {"wind_speed": 5.0}, 21.0)


def _derate(p, ratio=None, duty=None, outdoor=1.0, humidity=85.0):
    held = p.defrost.DefrostDerate()
    for _n in range(3):
        if ratio is not None:
            held.observe(outdoor, humidity, ratio)
        if duty is not None:
            held.observe_duty(outdoor, humidity, duty)
    return held.factors, held.counts, held.duty, held.duty_counts


ROWS["defrost.observe, the ratio"] = lambda p, v: _derate(p, ratio=v)
ROWS["defrost.observe, the outdoor"] = lambda p, v: _derate(p, ratio=0.8, outdoor=v)
ROWS["defrost.observe, the humidity"] = lambda p, v: _derate(p, ratio=0.8, humidity=v)
ROWS["defrost.observe_duty, the duty"] = lambda p, v: _derate(p, duty=v)
ROWS["defrost.observe_duty, the outdoor"] = lambda p, v: _derate(p, duty=0.1, outdoor=v)


@row("defrost.factor, the humidity")
def _(p, v):
    held = p.defrost.DefrostDerate()
    for _n in range(40):
        held.observe(1.0, 85.0, 0.8)
        held.observe(1.0, 20.0, 0.9)
    return held.factor(1.0, v)


@row("defrost.factor, the outdoor")
def _(p, v):
    held = p.defrost.DefrostDerate()
    for _n in range(40):
        held.observe(1.0, 85.0, 0.8)
    return held.factor(v, 85.0)


# -- arbiter ---------------------------------------------------------------------------------
def _writable(p, slot, v):
    rec = p.arbiter_record
    return rec.writable({"hour": next(k for k in rec.NIGHT_KEYS if k.endswith("_hour")),
                         "minute": next(k for k in rec.NIGHT_KEYS if not k.endswith("_hour")),
                         "set": next(k for k in rec.SLOTS if k not in ("mode", "silent", *rec.NIGHT_KEYS))}[slot], v)


for _s in ("hour", "minute", "set"):
    ROWS[f"arbiter_record.writable, {_s}"] = lambda p, v, s=_s: _writable(p, s, v)


@row("pump_arbiter._flow_command")
def _(p, v):
    arb = p.pump_arbiter
    fakes = dict(flow_setpoint_driven=lambda _c: True, _gate_c=lambda _i: 20.0, _heat_ceiling_c=lambda _c: 55.0,
                 _gate_floor_c=lambda _c: 20.0, _bounded=lambda *_a, **_k: 50.0, _full_draw_c=lambda _i, c: c)
    held = {k: getattr(arb, k) for k in fakes}
    for k, f in fakes.items():
        setattr(arb, k, f)
    try:
        return arb._flow_command(NS(mode=p.const.MODE_AUTO, config={}), NS(written={"space_setpoint": (v, NOW)}))
    finally:
        for k, f in held.items():
            setattr(arb, k, f)


# -- what a store holds: each leaf of a whole record in turn ----------------------------------
def leaves(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from leaves(v, (*path, k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from leaves(v, (*path, i))
    else:
        yield path


def put(node, path, v):
    node = json.loads(json.dumps(node))
    at = node
    for step in path[:-1]:
        at = at[step]
    at[path[-1]] = v
    return node


def record(name, good, load, through_store=False):
    """One row per leaf of ``good``; each leaf replaced, ``load`` called."""
    seen = set()
    for path in leaves(good):
        kind = tuple("#" if isinstance(s, int) else s for s in path)
        if kind in seen and len(path) > 1 and isinstance(path[-1], int) and path[-1] > 1:
            continue
        seen.add(kind)
        ROWS[f"{name} / {'.'.join(map(str, path))}"] = lambda p, v, at=path: load(p, put(good, at, v))


record("accuracy store", {
    "lead_sigma": {"6.0": 0.5, "24.0": 1.0}, "lead_counts": {"6.0": 4, "24.0": 2},
    "lead_pending": [[STAMP, 6.0, 21.0]], "promises": {"2026-01-10": {"start": STAMP, "step_minutes": 15.0, "room": [20.0, 21.0], "cost": [0.0, 1.0]}},
    "draw": {"config": [1.0, 4.0], "samples": [[1.5, 1.0, 45.0, 50.0], [2.5, 2.0, 46.0, 50.0]], "idle": [0.05, 0.06], "ceiling": [[3.0, 5.0, "probe"]],
             "floor_kw": 1.4, "floor_since": 1, "overdraws": 2,
             "sweep": {"start_s": 1.0, "last_s": 2.0, "kwh": 3.0, "levels": [[1.0, 2.0, 3.0, 4.0]]}},
}, lambda p, d: (lambda t: {k: getattr(t, k) for k in ("lead_sigma", "lead_counts", "lead_pending", "promises")} | {"draw": t.draw.as_dict() if hasattr(t.draw, "as_dict") else t.draw})(
    p.accuracy.AccuracyTracker.from_dict(d)))
record("draw_range._stored_sweep", {"start_s": 1.0, "last_s": 2.0, "kwh": 3.0, "levels": [[1.0, 2.0, 3.0, 4.0]]}, lambda p, d: p.draw_range._stored_sweep(d))
ROWS["draw_range._stored_sweep, tuples in memory"] = lambda p, v: p.draw_range._stored_sweep({"start_s": 1.0, "last_s": 2.0, "kwh": 3.0, "levels": [(1.0, 2.0, 3.0, 4.0)]})
ROWS["draw_range.DrawRange.from_dict, tuples in memory"] = lambda p, v: p.draw_range.DrawRange.from_dict({"config": [1.0, 4.0], "samples": [(1.5, 1.0, 45.0, 50.0)]}).as_dict()
record("measured COP", {"cop": 3.0, "curve_dhw": True, "dhw_temp": 50.0, "at": STAMP}, lambda p, d: p.accuracy.MeasuredCop._stored_measurement(d))
ROWS["measured COP, the record"] = lambda p, v: p.accuracy.MeasuredCop._stored_measurement(v)
record("comfort learner", {"configured_weight": 5.0, "learned_weight": 6.0, "evidence": 2.0, "overrides": 3, "last_update": STAMP,
                           "history": [{"t": STAMP, "delta_c": 1.0, "indoor_temp": 20.0, "planned_setpoint": 21.5, "relative_price": 1.1}]},
       lambda p, d: p.comfort_learning.ComfortLearner.from_dict(d, 5.0))
record("curve learner", {"bias": 1.0, "comfortable_days": 2, "resets": 1, "last_day": "2026-01-10", "last_step_at": STAMP, "open_worst": 0.5, "open_day": "2026-01-10"},
       lambda p, d: p.curve_learning.CurveLearner.from_dict(d))
record("draw statistics", {"reservoirs": {"w": [1.0, 2.0]}, "open_label": "w", "open_date": "2026-01-10", "open_kwh": 0.5}, lambda p, d: p.dhw_draws.DrawStats.from_dict(d))
record("drift detector", {"stat": 1.0, "tripped": True, "reference": [1.0, 2.0], "reference_cov": [1.0, 0.0, 0.0, 1.0]},
       lambda p, d: (lambda c: (c.load(d), c)[1])(p.drift.Cusum(threshold=2.0, drift=0.1)))
record("day book", {"day": "2026-01-10", "kwh": 2.0, "sek": 3.0, "free_streak": 1.0},
       lambda p, d: p.driving_grade.stored_book(d, lambda part: p.store_schema.admitted("ledger", {"score_day": part})))
record("flow-curve bias", {"bias_k": 1.0, "samples": 2, "charge_space": [1.0, 2.0], "charge_dhw": [1.0], "coupling": [0.5]}, lambda p, d: p.flow_lift.FlowCurveBias.from_dict(d))
record("frequency map", {"3": [0.01, 4], "4": [0.02, 5]}, lambda p, d: p.freq_control.FrequencyMap.from_dict(d).buckets)
ROWS["frequency map / the decile"] = lambda p, v: p.freq_control.FrequencyMap.from_dict({v: [0.01, 4]}).buckets if not isinstance(v, (list, dict)) else None
record("ledger month", {"lines": {"space": {"kwh": 1.0, "sek": 2.0}}, "meta": {"m": {"sum": 2.0, "count": 3}}}, lambda p, d: p.ledger._clean_month(d))
record("peak tracker", {"month": "2026-01", "peaks": [5.0, 4.0], "peak_days": ["2026-01-02", "2026-01-03"], "closed_month": "2025-12", "closed_peaks": [6.0],
                        "window_key": "2026-01-10T00:00:00+00:00|60", "window_sum": 48.0, "window_samples": 6, "window_factor": 1.0, "window_wsum": 0.0, "window_weight": 0.0},
       lambda p, d: p.tariff.PeakTracker.from_dict(d))
record("peak tracker, weighted", {"window_key": "k", "window_sum": 48.0, "window_samples": 6, "window_factor": 0.5, "window_wsum": 4.0, "window_weight": 0.5},
       lambda p, d: p.tariff.PeakTracker.from_dict(d))
record("snapshot ring", {"snapshots": [], "bias_days": 2, "last_day": "2026-01-10", "streak_started": "x", "drift_inputs_healthy": True}, lambda p, d: p.snapshots.SnapshotRing.from_dict(d))
record("start counter", {"lifetime": 7, "months": {"2026-01": 3}, "running": True}, lambda p, d: p.wear.StartCounter.from_dict(d))
record("approach row", [5.0, True, False], lambda p, d: p.dhw_approach._sample(d))
ROWS["approach tally"] = lambda p, v: p.dhw_approach._tally(v)
ROWS["switch number"] = lambda p, v: p.duty_switch._stored_number(v, 30.0)
ROWS["switch tally"] = lambda p, v: p.duty_switch._tally(v)
record("legionella record", {"last_cycle": STAMP, "confirmed": True, "cycle_started": STAMP, "cycle_peak": 60.0, "overdue_periods": 1, "last_attempt": STAMP, "last_attempt_peak": 55.0},
       lambda p, d: p.legionella.read_record(d))
record("boost length", {"hours": 3}, lambda p, d: p.boost._restored_length("space", d))
@row("boost settle tail, the boosted hours")
def _(p, v):
    later = (NOW + timedelta(hours=3)).isoformat()
    held = p.boost.BoostState()
    held.space_boosted = timedelta(0)
    p.boost._restore_settle(held, {"space_settle": {"until": later, "boosted_h": v}}, NOW)
    return held.space_boosted


@row("dhw_planner._dhw_window_floors, the p90")
def _(p, v):
    return _floors(p, (v, 8))


@row("dhw_planner._dhw_window_floors, the count")
def _(p, v):
    return _floors(p, (4.0, v))


def _floors(p, entry):
    tm = p.thermal_model
    params = tm.ThermalParameters.from_config({})
    hours = np.arange(96) * 0.25
    windows = [(6.0, 9.0)]
    label = p.dhw_planner.draw_window_label(6.0, windows, 0.25)
    params.dhw_window_ready_energy = {label: entry}
    held = NS(model=tm.ThermalModel(params), _dhw_planner_draws=lambda raw, _wood, _dt: raw)
    got = p.dhw_planner.DhwPlanner._dhw_window_floors(held, params, windows, hours, None, 0.25, 96, None)
    return got[1:]


record("fault log", {"since_s": 1767916800, "source": "sensor.fault", "dropped": 2, "episodes": [[1767916800, 1767916860, "e", "x"]], "open": None, "codes": {}},
       lambda p, d: p.fault_log.loaded(d, 1768003200))
record("gains profile", [0.5] * 24, lambda p, d: p.fabric_learning.restored_gains_profile(d, [0.1] * 24))
ROWS["gains profile, the list"] = lambda p, v: p.fabric_learning.restored_gains_profile(v, [0.1] * 24)


def _standby(p, d):
    held = p.dhw_learning.StandbyCooling(lambda: p.thermal_model.ThermalParameters(), lambda **_k: None, lambda: None)
    held.load(d)
    return held.rate, held.samples


record("tank cooling", {"cooling_rate": 0.5, "cooling_samples": 4}, _standby)


def _profile(p, d):
    learner = p.dhw_learning.DhwProfileLearner(
        NS(), "e1", lambda: NS(dhw_cooling_rate=0.3, dhw_tank_volume=200.0, dhw_hourly_draw_pattern=[1.0] * 24),
        publish=lambda **_k: None, frozen=lambda *_a, **_k: None, heating_active=lambda: False, external_heat_active=lambda: False)
    learner.apply_payload(d)
    return learner.hourly_profile, learner.profile_weekday, learner.profile_weekend, learner.daytype_samples, learner.standby.rate


record("draw profile", {"hourly_profile": [1.0] * 12 + [2.0] * 12, "profile_weekday": [1.0] * 12 + [3.0] * 12, "profile_weekday_samples": 3,
                        "profile_weekend": [1.0] * 12 + [0.5] * 12, "profile_weekend_samples": 2, "cooling_rate": 0.4}, _profile)
ROWS["thermal_learning._learned_pair, the value"] = lambda p, v: p.thermal_learning._learned_pairs({"0": [v, 3]}, int)
ROWS["thermal_learning._learned_pair, the count"] = lambda p, v: p.thermal_learning._learned_pairs({"0": [2.0, v]}, int)


def _scalar(p, d):
    held = []
    return p.thermal_learning._stored_learner(d, "k", "n", held.append), held


record("thermal_learning._stored_learner", {"k": 1.2, "n": 5}, _scalar)
ROWS["thermal_learning setter"] = lambda p, v: (lambda held: (p.thermal_learning._refuses_non_finite(lambda _s, x: held.append(x))(None, v), held)[1])([])
ROWS["store._poisoned"] = lambda p, v: p.store._poisoned(v)
ROWS["store._sanitize"] = lambda p, v: p.store._sanitize({"a": [v]})
ROWS["store._bound_epoch"] = lambda p, v: p.store._bound_epoch(v, p.store_schema.Domain("real", epoch_s=1.0), datetime(1970, 1, 1, 0, 0, 2, tzinfo=timezone.utc))
ROWS["store_schema.in_domain, real"] = lambda p, v: p.store_schema.in_domain(p.store_schema.Domain("real", 0.0, 30.0), v)
ROWS["store_schema.in_domain, int"] = lambda p, v: p.store_schema.in_domain(p.store_schema.Domain("int", 0, 30), v)


def _emitter(p, d):
    em = p.emitter_learning
    return em._parse_matrices(d, 2)


record("emitter matrices", {"precision": [[1.0, 0.0], [0.0, 1.0]], "rhs": [1.0, 2.0], "prior_scales": [1.0, 1.0]}, _emitter)
ROWS["emitter matrices, no list"] = lambda p, v: p.emitter_learning._parse_matrices({"precision": v, "rhs": [1.0, 2.0], "prior_scales": [1.0, 1.0]}, 2)
record("emitter zones", {"a": {"fingerprint": [1.0, 2.0], "count": 3}}, lambda p, d: p.emitter_learning._parse_zone_payload(d, ("a",)))
record("emitter header", {"count": 3, "states_disagree": False, "seeded_from_evidence": False}, lambda p, d: p.emitter_learning._parse_header(d))
@row("emitter learner, the seed position")
def _(p, v):
    params = p.thermal_model.ThermalParameters.from_config({})
    lr = p.emitter_learning.EmitterLearner()
    lr.load(None, params)
    stored = lr.as_dict()
    stored["seed_position"] = v
    fresh = p.emitter_learning.EmitterLearner()
    fresh.load(stored, params)
    return fresh.seed_position, fresh.count


ROWS["emitter evidence"] = lambda p, v: p.emitter_learning.seed_scales_from_evidence({"position": v}, p.thermal_model.ThermalParameters.from_config({}))


def main():
    looks = stated = same = 0
    broken, dead = [], []
    for name, call in ROWS.items():
        if ONLY and ONLY not in name:
            continue
        word = said(call, P["after"], "x")
        answers = []
        for label, v in VALUES.items():
            was, now = said(call, P["before"], v), said(call, P["after"], v)
            if label in GOOD:
                answers += [was, now]
            if was.startswith("raises ") and was in ("raises AttributeError", "raises NameError", "raises ImportError", "raises ModuleNotFoundError") and now == was:
                broken.append((name, label, was))
            if was == now:
                same += 1
                continue
            mark = "stated" if label in STATED and now == word else "LOOK"
            stated, looks = stated + (mark == "stated"), looks + (mark == "LOOK")
            print(f"{mark:6} | {name} | {label} | {middle(was, now)}")
        if all(a.startswith("raises ") for a in answers):
            dead.append((name, sorted(set(answers))))  # a row that never reaches its place proves nothing
    print(f"RESULT rows={len(ROWS)} same={same} stated={stated} look={looks}")
    for item in dead:
        print("DEAD ROW", *item)
    for item in sorted({b[0] for b in broken}):
        print("HARNESS?", item, [b[1:] for b in broken if b[0] == item][:2])


if __name__ == "__main__":
    main()
