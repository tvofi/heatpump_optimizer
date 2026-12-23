"""Chunk 3 probes: each returns (ok, result); ok is whether production agrees with the text."""
import ast
import inspect
from collections import deque
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS

from custom_components.heatpump_optimizer import (
    away, config_flow as cf, const as k, coordinator as co, dhw_planner, dhw_schedule as ds,
    external_heat as eh, flow_lift as fl, frost_hold as fh, hybrid_source as hy, mixing_valve as mv,
    modbus_prefill, optimizer as op, price_model as pm, pump_arbiter as pa, setpoint_check as sc,
    setup_slots, thermal_model as tm, wood_fuel as wf,
)

src = inspect.getsource
ROWS = {(r.step, r.key): r for r in cf._OPTION_FIELDS}
NOW = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)


def cfg_of(r):
    return dict(getattr(r.widget, "config", {}) or {})


def fields(step, group, keys):
    def f():
        got = {key: getattr(ROWS.get((step, key)), "group", "MISSING") for key in keys}
        return all(v == group for v in got.values()), f"{step}/{group}: {got}"
    return f


def domains(step, key):
    return cfg_of(ROWS[(step, key)])["filter"][0]["domain"]


class Hass:
    def __init__(self, states=None):
        self.data = {}
        d = states or {}
        self.states = NS(get=d.get)
        self.config = NS(units=NS(temperature_unit="°C"), currency="EUR")


def state(value, **attrs):
    t = datetime.now(timezone.utc)
    return NS(state=str(value), attributes=attrs, last_updated=t, last_reported=t, last_changed=t, entity_id="x")


# ---- entities page
def price_formula():
    st = NS(state="1", attributes={"raw_today": [{"start": NOW.isoformat(), "value": 2.0}], "unit_of_measurement": "EUR/kWh"})
    a = pm.prices_from_entity_state(st, 1.5, 0.25)[0]["total"]
    b = pm.prices_from_entity_state(st, 1.0, 0.0)[0]["total"]
    return abs(a - 3.25) < 1e-9 and b == 2.0, f"2*1.5+0.25 -> {a}; vat1 -> {b}"


def after_save():
    s = src(cf.HeatPumpOptimizerOptionsFlow._save_or_menu)
    ok = "async_update_entry" in s and "AFTER_SAVE_CLOSE" in s and "parent_menu" in s
    return ok, "writes via async_update_entry, then menu or close"


def space_setpoint_domains():
    d = domains("entities", k.CONF_SPACE_SETPOINT_ENTITY)
    return set(d) == {"number", "input_number", "climate"}, str(d)


def edited_value_becomes_restore():
    held = NS(written={"space_setpoint": (21.0, NOW)}, space_before=20.0, misses={}, feedback=None)
    ed = pa._edited(held, 23.0, NOW + timedelta(minutes=2))
    adopts = "async_rebaseline" in src(pa._adopt)
    return not (ed and adopts), f"a hand edit between writes is adopted={ed}; _adopt rebaselines the off-restore={adopts}"


def unreadable_issue():
    s = src(sc._space)
    return "not readable" in s and "read_setpoint" in s, "_space raises ISSUE_SPACE when unreadable"


def _room_inp(unit, low):
    conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": unit}
    hass = Hass({"number.sp": state(20, min=low, max=60, step=0.5, unit_of_measurement="°C")})
    return NS(hass=hass, config=conf, action={})


def indoor_writes_room():
    res = NS()
    old = pa._planned_room
    pa._planned_room = lambda *a, **kw: 21.0
    try:
        ok_low = pa._space_target(_room_inp("indoor", 5), res, NOW, "space", boosted=False)
        refused = pa._space_target(_room_inp("indoor", 25), res, NOW, "space", boosted=False)
    finally:
        pa._planned_room = old
    return ok_low == 21.0 and refused is None, f"indoor, min 5 -> {ok_low}; min 25 -> {refused}"


def water_units():
    ok = k.SPACE_SETPOINT_WATER_UNITS == ("flow", "return") and pa._flow_unit({"space_setpoint_unit": "flow"}) \
        and not pa._flow_unit({"space_setpoint_unit": "indoor"}) \
        and "_flow_target" in src(pa._space_target)
    return ok, f"water units {k.SPACE_SETPOINT_WATER_UNITS}"


def return_shift():
    c = {"space_setpoint_unit": "return"}
    got = [pa._as_target(c, x) for x in (pa.FLOW_HOLD_C, pa.FLOW_GATE_C)]
    flow = pa._as_target({"space_setpoint_unit": "flow"}, 35.0)
    return got == [30.0, 20.0] and flow == 35.0, f"hold, gate in return terms {got}"


def unit_only_prefill():
    import pathlib
    root = pathlib.Path(cf.__file__).parent
    writers = [p.name for p in root.glob("*.py") if "CONF_SPACE_SETPOINT_UNIT: WRITE_TARGET" in p.read_text()]
    return writers == ["modbus_prefill.py"], f"modules assigning the unit key: {writers}"


def inlet_rungs():
    keys = pa.flow_anchor.FLOW_INLET_KEYS
    want = ("heat_pump_return", "buffer_tank", "floor_return", "valve_outlet")
    ok = len(keys) == 4 and all(w in key for w, key in zip(want, keys)) and pa.flow_anchor.RETURN_SKIPPED_RUNG == keys[3]
    return ok, str(keys)


def lift_raised_by_hysteresis():
    base = tm.start_flow_min_lift_k({"flow_min_lift_k": 5.0}, None)
    hys = tm.start_flow_min_lift_k({"flow_min_lift_k": 5.0}, 8.0)
    return base == 5.0 and hys == 5.0, f"lift 5.0: no hysteresis -> {base}; space_hysteresis reading 8 -> {hys}"


def full_power_ceiling():
    top = tm.flow_setpoint_for_level(3.0, 1.0, 3.0, 55.0, 30.0)
    mid = tm.flow_setpoint_for_level(2.0, 1.0, 3.0, 55.0, 30.0)
    return top == 55.0 and mid < 55.0, f"full -> {top}, mid -> {mid}"


def off_is_not_inlet_plus_lift():
    mid = tm.flow_setpoint_for_level(2.0, 1.0, 3.0, 55.0, 30.0)
    return mid == 30.0, f"open loop (option off), inlet+lift=30, planned mid level writes {mid}"


def water_limits():
    r = cfg_of(ROWS[("entities", k.CONF_FLOW_HEAT_C)])
    ok = r["min"] == 30.0 and r["max"] == 70.0 and pa._gate_floor_c({"space_setpoint_unit": "flow"}) == 25.0 \
        and pa._gate_floor_c({"space_setpoint_unit": "return"}) == 20.0
    return ok, f"flow_heat_c {r['min']}..{r['max']}, gate 25/20"


def boost_ceiling():
    def run(high, ceiling=None):
        conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow"}
        if ceiling:
            conf["flow_heat_c"] = ceiling
        hass = Hass({"number.sp": state(30, min=20, max=high, unit_of_measurement="°C")})
        return pa._boost_ceiling_c(NS(hass=hass, config=conf))
    got = (run(65), run(65, 40.0), run(65, 55.0), run(80))
    return got == (65.0, 40.0, 65.0, None), f"max65, +ceiling40, +55, max80 -> {got}"


def frost_defaults():
    r = cfg_of(ROWS[("entities", k.CONF_FROST_HOLD_BELOW_C)])
    ok = k.DEFAULT_FROST_HOLD is True and k.DEFAULT_FROST_HOLD_BELOW_C == 2.0 \
        and ROWS[("entities", k.CONF_FROST_HOLD)].when is cf._power_switch
    return ok, f"default on={k.DEFAULT_FROST_HOLD}, below={k.DEFAULT_FROST_HOLD_BELOW_C}, {r['min']}..{r['max']}"


def frost_latch():
    held = NS(frost=None)

    def run(out, on=True):
        conf = {"frost_hold": on, "heat_pump_switch_entity": "switch.hp"}
        return fh._active(held, NS(config=conf, outdoor_c=out))
    got = [run(5), run(1.9), run(2.9), run(3.0), run(None), run(-20, False)]
    stale = fh.outdoor_reading(None, lambda: -5.0, {"outdoor_temp_entity": "sensor.o"})
    fc = fh.outdoor_reading(None, lambda: -5.0, {})
    back_on = "return True" in src(fh.gate) and '"off"' in src(fh.gate)
    return got == [False, True, True, False, True, False] and stale is None and fc == -5.0 and back_on, f"{got}, stale={stale}, no sensor={fc}"


def frost_floor_and_freeze():
    ok = "_hold_floor_c" in src(pa.desired) and "ran_kw" in src(fh._note_run) and "power is None" in src(fh._note_run)
    return ok, "held space = _hold_floor_c; run or no meter freezes learners"


def feedback_conditions():
    boosts = NS(active=lambda *a: False)

    def run(**over):
        conf = {"space_setpoint_power_feedback": True, "heat_pump_power_entity": "sensor.p", **over}
        old = pa._step_kw, pa._band_kw, pa._experiment_kw
        pa._step_kw, pa._band_kw, pa._experiment_kw = (lambda *a: 1.0), (lambda *a: (0.5, 3.0)), (lambda *a: None)
        try:
            return pa._feedback_on(NS(config=conf, plan=None, defrosting=None), "space", NOW, boosts)
        finally:
            pa._step_kw, pa._band_kw, pa._experiment_kw = old
    got = run(), run(heat_pump_power_entity=None), run(space_setpoint_power_feedback=False)
    ok = got == (True, False, False) and k.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK is True \
        and "_flow_unit(inp.config) and not frost" in src(pa.desired)
    return ok, f"on, no meter, option off -> {got}"


def feedback_numbers():
    ok = pa.FEEDBACK_START_HOLD == timedelta(minutes=5) and pa.FEEDBACK_DEADBAND_SHARE == 0.1 \
        and "rec.w_c - math.copysign" in src(pa._nudged)
    return ok, "hold 5 min, deadband 10 %, moves against the error"


def _fb_inp(extra):
    conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": "sensor.ret", **extra}
    hass = Hass({"number.sp": state(30, min=20, max=60, step=0.5, unit_of_measurement="°C"),
                 "sensor.ret": state(20, unit_of_measurement="°C"),
                 "sensor.low": state(35, unit_of_measurement="°C")})
    return NS(hass=hass, config=conf, measured_power_kw=2.0)


def start_hold_below_low_limit():
    inp = _fb_inp({"space_setpoint_low_limit_entity": "sensor.low"})
    old = pa.ran_kw
    pa.ran_kw = lambda i: 0.5
    try:
        held = pa.ArbiterState()
        low = pa._setpoint_limits_c(inp)[0]
        out = pa._feedback(held, inp, NOW, 25.0, True)
    finally:
        pa.ran_kw = old
    return out >= low, f"controller minimum {low}, loop on, first pass writes {out}"


def low_limit_used_by_hold():
    inp = _fb_inp({"space_setpoint_low_limit_entity": "sensor.low", "space_setpoint_power_feedback": False})
    with_, without = pa._hold_floor_c(inp), pa._hold_floor_c(_fb_inp({"space_setpoint_power_feedback": False}))
    return with_ == without, f"frost-hold space write with option off: {with_} with low-limit sensor, {without} without"


def high_limit():
    hl = pa.flow_limit.high_limit
    got = (hl(50.0, 45.0, 26.0).limit_c, hl(None, 45.0, 26.0).limit_c, hl(None, None, 26.0).limit_c)
    capped = "_space_limit_c" in src(pa._map_inputs) and "hi=_space_limit_c" in src(pa._flow_target) \
        and "_space_limit_c(inp)" in src(pa._feedback_bounds)
    return got == (45.0, 45.0, None) and capped, f"lower of both/typed/empty {got}"


def limit_selectors():
    a = domains("entities", k.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY)
    b = domains("entities", k.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY)
    return list(a) in (["sensor"], "sensor") or a == "sensor", f"{a} {b}"


# ---- comfort
def _oc(**kw):
    return op.OptimizationConfig(comfort_temp_day=21.0, comfort_temp_night=19.0, day_start_hour=6, day_end_hour=22, **kw)


def weekend_defaults():
    sat = datetime(2026, 1, 10, 12)
    a, b = _oc()._comfort_pair(sat), _oc(comfort_temp_day_weekend=23.0, day_start_hour_weekend=8, day_end_hour_weekend=23)._comfort_pair(sat)
    c = _oc(comfort_temp_day_weekend=23.0, comfort_temp_night_weekend=17.0, day_start_hour_weekend=8, day_end_hour_weekend=23)
    got = [c.get_comfort_temp(h, sat) for h in (7, 8, 22, 23)]
    return a == (21.0, 19.0, 6, 22) and b == (23.0, 19.0, 8, 23) and got == [17.0, 23.0, 23.0, 17.0], f"unset {a}; hours 7,8,22,23 -> {got}"


def holiday_profile():
    d = date(2026, 1, 6)
    c = _oc(holiday_comfort_day=18.0, holiday_comfort_night=16.0, holiday_day_start_hour=9,
            holiday_day_end_hour=21, holiday_dates=frozenset({d}))
    when = datetime(2026, 1, 6, 12)
    got = [c.get_comfort_temp(h, when) for h in (8, 9, 20, 21)]
    return got == [16.0, 18.0, 18.0, 16.0], f"holiday hours 8,9,20,21 -> {got}"


def away_wins():
    st = NS(active=True, recovery_active=False, target_temperature=15.0)
    conf = NS(**{n: 21.0 for n in away._OPT_FIELDS})
    got = away._setback_fields(conf, st)
    return got["holiday_comfort_day"] == 15.0, f"holiday day while away -> {got['holiday_comfort_day']}"


def mold_floor():
    s = src(co.HeatPumpOptimizerCoordinator._mold_floor_series)
    f = tm.mold_safe_room_floor
    ok = k.MOLD_SURFACE_RH_LIMIT == 0.8 and "rh is None" in s and "mold_guard_enabled" in s \
        and "np.minimum(floors, cap)" in s and "target_temperature" in s and f(21, 60, -10, 0.6) > f(21, 60, -10, 0.75)
    return ok, f"limit 0.8; needs humidity; capped at target; floor(0.6)={f(21,60,-10,0.6):.2f} > floor(0.75)={f(21,60,-10,0.75):.2f}"


def mold_surface_formula():
    t = tm.mold_safe_room_floor(21, 60, -10, 0.75)
    e = 0.6 * tm.saturation_vapor_pressure(21)
    surface = -10 + 0.75 * (t - -10)
    want = tm.dew_point_for_pressure(e / 0.8)
    return abs(surface - want) < 1e-6 and k.DEFAULT_THERMAL_BRIDGE_FRSI == 0.75, f"surface {surface:.3f} = out + fRsi*(room-out)"


def mold_breach():
    from custom_components.heatpump_optimizer import binary_sensor as bs
    s = src(bs.MoldFloorBreachBinarySensor)
    return "_margin_c()" in s and "shortfall" in s, "on when floor - room exceeds the margin"


# ---- hot water
def holiday_windows():
    a, b = [(6.0, 8.0)], [(10.0, 11.0)]
    w = ds.windows_for_day
    ok = w(None, 5, a, holiday_windows=b, holiday=True) == b and w(None, 5, a, holiday_windows=b, holiday=False) == a \
        and w(None, 5, a, holiday_windows=None, holiday=True) == a and "parse_windows" in src(tm._holiday_dhw_windows)
    return ok, "holiday replaces ordinary on holiday days; empty -> ordinary"


def by_day_precedence():
    a, b, c = [(6.0, 8.0)], [(10.0, 11.0)], [(12.0, 13.0)]
    days = [c] + [None] * 6
    w = ds.windows_for_day
    on = w(None, 0, a, b, True, days) == c and w(None, 1, a, b, True, days) == b and w(None, 1, a, b, False, days) == a
    off = ds.parse_day_overrides({k.CONF_DHW_WINDOWS_BY_DAY: False, k.CONF_DHW_WINDOWS_DAY[0]: "06:00-08:00"})
    return on and off is None, f"weekday>holiday>ordinary; flag off -> {off}"


def weekday_fields():
    keys = k.CONF_DHW_WINDOWS_DAY
    got = [getattr(ROWS.get(("hot_water", key)), "group", None) for key in keys]
    ok = [key[-3:] for key in keys] == "mon tue wed thu fri sat sun".split() and len(set(got)) == 1 and got[0] == "by_day"
    return ok, f"{keys} group {got[0]}"


def dhw_repair():
    d = domains("hot_water", k.CONF_DHW_SETPOINT_ENTITY)
    floor = sc._dhw_floor(NS(dhw_disinfection_temp=60.0, dhw_min_temp=45.0))
    ok = set(d) == {"number", "input_number", "climate", "water_heater"} and floor == 60.0 and "fixable=True" in src(sc._dhw)
    return ok, f"domains {d}; floor=max(min,disinfection)={floor}"


# ---- building
def building_desc():
    keys = (k.CONF_MIXING_VALVE_MODE, k.CONF_BUFFER_TANK_VOLUME, k.CONF_WOOD_TANK_TOP_ENTITY)
    got = [("building", key) in ROWS for key in keys]
    return all(got) and mv.MODE_NONE == "none" and ROWS[("building", keys[0])].default == "none", f"{got}; default none"


def flow_target_two_zone():
    s = src(co.HeatPumpOptimizerCoordinator._command_mixing_valve) if hasattr(co.HeatPumpOptimizerCoordinator, "_command_mixing_valve") else src(co)
    ok = "kind == mixing_valve.WRITE_TARGET_FLOW and not params.two_zone_enabled" in s \
        and "flow_target_needs_two_zone" in src(cf.HeatPumpOptimizerOptionsFlow._plumbing_errors)
    return ok, "only the flow write kind is refused on single zone"


def flow_curve_cop():
    on = tm._flow_curve_params if hasattr(tm, "_flow_curve_params") else None
    ok = k.DEFAULT_FLOW_CURVE_COP_ENABLED is False \
        and "enabled and not cop_flow_carnot" in src(tm) \
        and "curve + p.flow_curve_bias" in src(tm.ThermalModel.curve_flow_temp) \
        and "flow_curve_needs_direct_plant" in src(cf.HeatPumpOptimizerOptionsFlow._plumbing_errors)
    return ok, f"default {k.DEFAULT_FLOW_CURVE_COP_ENABLED}; curve+bias; refused behind a valve"


def watch_lift():
    def run(supply, entity="sensor.s"):
        ctx = NS(_thermal_params=NS(flow_curve_cop=True, cop_map=None), _config=NS(heat_pump_supply_temp_entity=entity),
                 _current_state=NS(outdoor_temperature=0.0))
        coord = NS(_ctx=ctx, _flow_bias=NS(last_supply_c=supply), _thermal_model=NS(lift_factor=lambda o, s: 0.8))
        return co._watch_lift(coord, False)
    got = run(45.0), run(None)
    return got[0][0] == 0.8 and got[1] is None, f"fresh -> {got[0]}, stale -> {got[1]}"


def bias_clamp():
    ok = fl.FLOW_BIAS_CLAMP_K == 15.0 and fl.FLOW_SUPPLY_MAX_C == 75.0 and "-FLOW_BIAS_CLAMP_K" in src(fl) \
        and "min(curve + p.flow_curve_bias, FLOW_SUPPLY_MAX_C)" in src(tm.ThermalModel.curve_flow_temp)
    return ok, "bias >= -15 K, supply <= 75"


def valve_modes():
    r = ROWS[("building", k.CONF_MIXING_VALVE_MODE)]
    s = src(co)
    ok = set(mv.SELECTABLE_MODES) == {"none", "manual", "smart_read", "smart_write"} \
        and "params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE" in s
    return ok, f"modes {mv.SELECTABLE_MODES}; writes only in smart_write"


def valve_target():
    ok = "params.mixing_valve_target or params.comfort_ceiling" in src(co) and k.DEFAULT_MIXING_VALVE_TARGET == 0.0
    return ok, "0 -> comfort ceiling"


def valve_target_entity():
    s = src(co)
    return "valve_target = reader.read(CONF_MIXING_VALVE_TARGET_ENTITY)" in s, "the coordinator reads the entity as the valve target"


def valve_write():
    d = setup_slots.ASSIGNABLE_KEYS[k.CONF_MIXING_VALVE_WRITE_ENTITY]
    ok = {"number", "climate"} <= set(d) and "valve.command(" in src(co) and "ValveTarget(MIXING_VALVE_WRITE_EPSILON)" in src(co)
    return ok, f"domains {d}; writes deduped by {k.MIXING_VALVE_WRITE_EPSILON} K"


def valve_write_kind():
    ok = k.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND == "indoor" and set(mv.WRITE_TARGET_KINDS) == {"indoor", "flow"} \
        and "flow_target_for_indoor(target, outdoor)" in src(co)
    return ok, "default indoor; flow derived by flow_target_for_indoor"


def buffer_max():
    ok = "np.maximum(0.0, p.buffer_max_temp - T_buf)" in src(tm)
    return ok, f"charge headroom clamps at buffer_max_temp (default {k.DEFAULT_BUFFER_MAX_TEMP})"


def tank_room():
    p = tm.ThermalParameters()
    ok = p.tank_room_temp == 20.0 and replace(p, buffer_room_current=3.0).buffer_room_temp == 3.0 \
        and p.buffer_room_temp == 20.0 and "p.dhw_inlet_reference, False, p.tank_room_temp" in src(tm) \
        and "wood_tank_heat_loss_coefficient * (T_w - p.tank_room_temp)" in src(tm)
    return ok, "default 20; probe replaces buffer only; DHW and wood use tank_room_temp"


def combi_needs():
    def on(**kw):
        base = dict(dhw_combi_tank_enabled=True, dhw_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=100.0)
        base.update(kw)
        return replace(tm.ThermalParameters(), **base).combi_tank_active
    got = on(), on(mixing_valve_mode="none"), on(buffer_tank_volume=99.0), on(dhw_enabled=False)
    coil = "not self.dhw_coil_active" in src(tm.ThermalParameters)
    return got == (True, False, False, False) and coil, f"{got}"


def combi_volume():
    p = replace(tm.ThermalParameters(), dhw_combi_tank_enabled=True, dhw_enabled=True, mixing_valve_mode="manual",
                buffer_tank_volume=300.0, combi_potable_volume_l=30.0)
    return "buffer_tank_volume + self.combi_potable_volume_l" in src(tm.ThermalParameters), "store = buffer volume + potable"


def buffer_ua_ref():
    from custom_components.heatpump_optimizer import services
    s = src(services)
    ok = 65 - 20 == 45 and 'vol.Optional("buffer_cooling_rate")' in s
    return ok, "65-20 = 45 K; note buffer_cooling_rate is entered in °C/h via the service only"


def combi_one_node():
    got = co.combi_tank_seed(NS(ok=True, value=47.0), NS(ok=True, value=55.0), None, NOW)
    return got == 47.0, f"buffer probe is the store's one level: {got}"


def combi_presets():
    got = {key: tuple(v) for key, v in k.COMBI_TANK_PRESETS.items()}
    filled = cf._combi_preset_fill({k.CONF_DHW_COMBI_TANK_TYPE: "external_station"}, {})
    custom = cf._combi_preset_fill({k.CONF_DHW_COMBI_TANK_TYPE: "custom"}, {})
    ok = got == {"internal_coil": (0.85, 30.0), "tank_in_tank": (0.95, 150.0), "external_station": (0.75, 0.0)} \
        and filled[k.CONF_COMBI_POTABLE_VOLUME_L] == 0.0 and len(custom) == 1
    r = cfg_of(ROWS[("building", k.CONF_COMBI_DHW_EFFECTIVENESS)])
    return ok and (r["min"], r["max"]) == (0.1, 1.0), f"{got}; eps {r['min']}..{r['max']}"


def combi_legionella():
    def run(vol, force):
        return replace(tm.ThermalParameters(), dhw_combi_tank_enabled=True, dhw_enabled=True, dhw_legionella_enabled=True,
                       mixing_valve_mode="manual", buffer_tank_volume=300.0, combi_potable_volume_l=vol,
                       dhw_combi_legionella_force=force).legionella_cycle_active
    got = run(3.0, False), run(3.0, True), run(3.5, False)
    return got == (False, True, True), f"3 L, forced, 3.5 L -> {got}"


def coil_needs_two_tank():
    return "and self.two_tank_modelled" in src(tm.ThermalParameters.dhw_coil_active.fget), "coil active only with the wood tank modelled"


def decay():
    det = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, decay_minutes=90.0))
    det._activate(NOW, "entity", [])
    det._deactivate(NOW, "entity")
    det._decay(NOW + timedelta(minutes=45))
    mid = det.suppressing
    det._decay(NOW + timedelta(minutes=91))
    return mid and not det.suppressing, f"45 min: {mid}; 91 min: {det.suppressing}"


def pump_idle_evidence():
    s = src(eh.ExternalHeatDetector._collect_evidence)
    return "with the compressor off" in s and "if idle" in s, "rise with compressor off is evidence"


def dhw_held():
    s = src(dhw_planner)
    return 'getattr(initial_state, "external_heat_active", False)' in s, "planner gates discretionary DHW on external heat"


def override_trust():
    age = k.INPUT_MAX_AGE_MINUTES[k.CONF_EXTERNAL_HEAT_ENTITY]
    s = src(co.HeatPumpOptimizerCoordinator._external_heat_override)
    u = src(eh.ExternalHeatDetector._update_activation)
    ok = age == 60.0 and "max_age_minutes=UNBOUNDED" in s and "probe.stale" in s and "self._deactivate(obs.now, source=\"entity\")" in u
    d = domains("building", k.CONF_EXTERNAL_HEAT_ENTITY)
    return ok, f"probe age {age} min, switch unbounded, override both ways; domains {d}"


def outlet_displacement():
    s = src(eh.ExternalHeatDetector._update_displacement)
    c = src(co)
    ok = "(obs.outlet_temp - obs.hp_tank_temp) / denom" in s and "tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer" in c \
        and "obs.hp_tank_temp is None" in s
    return ok, "f=(outlet-hp)/(wood-hp); hp side from the buffer probe (combi: either probe); missing -> 0"


def wood_eff():
    r = cfg_of(ROWS[("building", k.CONF_WOOD_FURNACE_EFFICIENCY)])
    return r["unit_of_measurement"] == "%" and wf.useful_kwh_m3("birch", "packed", 50) == 950.0, f"{r['unit_of_measurement']}"


def lighting():
    s = src(wf)
    return "lighting_window(runs[0][0], timestamps[0], lead)" in s, "lead sets wood_fuel.lighting_window"


def wood_flag():
    off = wf.wood_furnace_on({k.CONF_WOOD_FURNACE_ENABLED: False, k.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"})
    lone = wf.wood_furnace_on({k.CONF_WOOD_TANK_VOLUME: 500})
    hidden = [ROWS[("building", key)].when is cf.wood_furnace_on for key in
              (k.CONF_WOOD_TANK_TOP_ENTITY, k.CONF_EXTERNAL_HEAT_ENABLED, k.CONF_WOOD_PRICE_SEK_M3)]
    return not off and not lone and all(hidden), f"off={off}, lone volume={lone}, rows hidden {hidden}"


def packing():
    got = [v["loose"] / v["packed"] for v in wf.WOOD_KWH_M3.values()]
    return all(abs(x - 0.6) < 1e-9 for x in got), str(got)


def wood_price():
    conf = {k.CONF_WOOD_FURNACE_ENABLED: True, k.CONF_WOOD_TANK_TOP_ENTITY: "s.a", k.CONF_EXTERNAL_HEAT_ENABLED: True,
            k.CONF_WOOD_TYPE: "mixed", k.CONF_WOOD_PACKING: "packed", k.CONF_WOOD_FURNACE_EFFICIENCY: 75}
    full = {**conf, k.CONF_WOOD_PRICE_SEK_M3: 500}
    got = wf.wood_fuel_ready(conf), wf.wood_fuel_ready(full)
    return got == (False, True) and abs(wf.wood_sek_per_kwh(1275, "mixed", "packed", 75) - 1.0) < 1e-9, f"no price/price -> {got}"


def wood_volume():
    s = src(eh.ExternalHeatDetector._update_displacement)
    return "wood_tank_volume_l" in s and "budget = " in src(eh.ExternalHeatDetector.forecast_free_heat), "volume bounds stored free heat"


def wood_type_default():
    return k.DEFAULT_WOOD_TYPE == "mixed", k.DEFAULT_WOOD_TYPE


def hybrid_refusals():
    base = {k.CONF_HYBRID_SOURCE_ENABLED: True}
    a = hy.refusal(base)
    w = hy.refusal({**base, k.CONF_WOOD_FURNACE_ENABLED: True, k.CONF_MIXING_VALVE_MODE: "manual", k.CONF_BUFFER_TANK_VOLUME: 300})
    return a == "hybrid_needs_valve" and w is not None, f"no valve -> {a}; wood -> {w}"


def hybrid_reopen():
    return ROWS[("building", k.CONF_HYBRID_SOURCE_COST)].when is hy.configured, "other rows appear once enabled is saved"


def hybrid_cost():
    r = NS(ok=True, value=0.2)
    got = hy.cost_per_kwh({k.CONF_HYBRID_SOURCE_COST: 0.1}, r), hy.cost_per_kwh({k.CONF_HYBRID_SOURCE_COST: 0.1}, NS(ok=False, value=0.2))
    return got == (0.2, 0.1) and k.INPUT_MAX_AGE_MINUTES[k.CONF_HYBRID_SOURCE_COST_ENTITY] == 1560.0, f"{got}"


def hybrid_availability():
    f = hy.availability_reason
    fl_ = hy.HybridFlags()
    got = (f(fl_, cooling=False, mapped=False, state=None, stale=False), f(fl_, cooling=False, mapped=True, state=None, stale=False),
           f(fl_, cooling=False, mapped=True, state=True, stale=False), f(fl_, cooling=False, mapped=True, state=False, stale=False))
    return got == (None, "unknown", None, "off"), str(got)


def hybrid_never_switches():
    import pathlib
    root = pathlib.Path(cf.__file__).parent
    users = sorted(p.name for p in root.glob("*.py") if "CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY" in p.read_text())
    bad = [u for u in users if "services.async_call" in (root / u).read_text() and u == "hybrid_source.py"]
    return not bad and "async_call" not in src(hy), f"users {users}; hybrid_source makes no service call"


def hybrid_capacity_hold():
    a = hy._available_step({})
    b = hy._available_step({k.CONF_HYBRID_SOURCE_CAPACITY_KW: 6, k.CONF_HYBRID_SOURCE_HOLD_TEMP: 40})
    ok = a.capacity_kw == float("inf") and a.hold_temp_c is None and a.design_spread_k == 5.0 and (b.capacity_kw, b.hold_temp_c) == (6, 40)
    return ok, f"0 -> cap {a.capacity_kw}, hold {a.hold_temp_c}, spread {a.design_spread_k}"


def hybrid_dhw():
    got = hy.freeze_fields({k.CONF_HYBRID_SOURCE_ENABLED: True, k.CONF_HYBRID_SOURCE_OWNS_DHW: True}, hy.HybridFlags(), cooling=False)
    return got["hybrid_owns_dhw"] is True, str(got)


PROBES = {
    "c3_after_save": after_save,
    "c3_sect_entities": fields("entities", "credentials", [k.CONF_PRICE_VAT, k.CONF_PRICE_SURCHARGE, k.CONF_WEATHER_ENTITY]),
    "c3_indoor_fields": fields("entities", "indoor", [k.CONF_SPACE_SETPOINT_ENTITY, k.CONF_FLOW_MIN_LIFT_K, k.CONF_FLOW_HEAT_C,
        k.CONF_FROST_HOLD, k.CONF_FROST_HOLD_BELOW_C, k.CONF_SPACE_SETPOINT_POWER_FEEDBACK, k.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY,
        k.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY, k.CONF_SPACE_SETPOINT_HIGH_LIMIT_C]),
    "c3_comfort_fields": lambda: (all(("comfort", r.key) in ROWS for r in cf._OPTION_FIELDS if r.step == "comfort")
        and {"band", "schedule", "weekend", "holiday", "mold"} >= {r.group for r in cf._OPTION_FIELDS if r.step == "comfort" and r.group in ("weekend", "holiday", "mold")}
        and {r.group for r in cf._OPTION_FIELDS if r.step == "comfort"} >= {"weekend", "holiday", "mold"},
        str(sorted((r.group, r.key) for r in cf._OPTION_FIELDS if r.step == "comfort" and r.group in ("weekend", "holiday", "mold")))),
    "c3_hw_sections": lambda: ({r.group for r in cf._OPTION_FIELDS if r.step == "hot_water"} >= {"schedule", "by_day", "temperatures", "legionella"},
        str({r.group for r in cf._OPTION_FIELDS if r.step == "hot_water"})),
    "c3_hw_fields": fields("hot_water", "schedule", ["holiday_dhw_windows", k.CONF_DHW_WINDOWS_BY_DAY]),
    "c3_hw_temp_fields": fields("hot_water", "temperatures", [k.CONF_DHW_SETPOINT_ENTITY]),
    "c3_valve_fields": fields("building", "valve", [k.CONF_FLOW_CURVE_COP_ENABLED, k.CONF_MIXING_VALVE_MODE, k.CONF_MIXING_VALVE_TARGET,
        k.CONF_MIXING_VALVE_TARGET_ENTITY, k.CONF_MIXING_VALVE_WRITE_ENTITY]),
    "c3_buffer_fields": fields("building", "buffer", [k.CONF_BUFFER_MAX_TEMP]),
    "c3_room_fields": fields("building", "plant_room", [k.CONF_TANK_ROOM_TEMP, k.CONF_BUFFER_ROOM_TEMP_ENTITY]),
    "c3_combi_fields": fields("building", "combi", [k.CONF_DHW_COMBI_TANK_ENABLED, k.CONF_DHW_COMBI_TANK_TYPE,
        k.CONF_COMBI_DHW_EFFECTIVENESS, k.CONF_COMBI_POTABLE_VOLUME_L, k.CONF_DHW_COMBI_LEGIONELLA_FORCE]),
    "c3_wood_fields": fields("building", "wood", [k.CONF_DHW_WOOD_COIL_ENABLED, k.CONF_EXTERNAL_HEAT_DECAY_MINUTES, k.CONF_EXTERNAL_HEAT_ENABLED,
        k.CONF_EXTERNAL_HEAT_ENTITY, k.CONF_EXTERNAL_HEAT_MIN_RISE, k.CONF_VALVE_OUTLET_TEMP_ENTITY, k.CONF_WOOD_FURNACE_EFFICIENCY,
        k.CONF_WOOD_LIGHTING_LEAD_MINUTES, k.CONF_WOOD_PACKING, k.CONF_WOOD_PRICE_SEK_M3, k.CONF_WOOD_TANK_VOLUME, k.CONF_WOOD_TYPE]),
    "c3_hybrid_fields": fields("building", "hybrid", [k.CONF_HYBRID_SOURCE_ENABLED, k.CONF_HYBRID_SOURCE_COST, k.CONF_HYBRID_SOURCE_COST_ENTITY,
        k.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, k.CONF_HYBRID_SOURCE_CAPACITY_KW, k.CONF_HYBRID_SOURCE_HOLD_TEMP,
        k.CONF_HYBRID_SOURCE_DESIGN_SPREAD, k.CONF_HYBRID_SOURCE_OWNS_DHW]),
}
for _f in (price_formula, space_setpoint_domains, edited_value_becomes_restore, unreadable_issue, indoor_writes_room, water_units,
           return_shift, unit_only_prefill, inlet_rungs, lift_raised_by_hysteresis, full_power_ceiling, off_is_not_inlet_plus_lift,
           water_limits, boost_ceiling, frost_defaults, frost_latch, frost_floor_and_freeze, feedback_conditions, feedback_numbers,
           start_hold_below_low_limit, low_limit_used_by_hold, high_limit, limit_selectors, weekend_defaults, holiday_profile,
           away_wins, mold_floor, mold_surface_formula, mold_breach, holiday_windows, by_day_precedence, weekday_fields, dhw_repair,
           building_desc, flow_target_two_zone, flow_curve_cop, watch_lift, bias_clamp, valve_modes, valve_target, valve_target_entity,
           valve_write, valve_write_kind, buffer_max, tank_room, combi_needs, combi_volume, buffer_ua_ref, combi_one_node, combi_presets,
           combi_legionella, coil_needs_two_tank, decay, pump_idle_evidence, dhw_held, override_trust, outlet_displacement, wood_eff,
           lighting, wood_flag, packing, wood_price, wood_volume, wood_type_default, hybrid_refusals, hybrid_reopen, hybrid_cost,
           hybrid_availability, hybrid_never_switches, hybrid_capacity_hold, hybrid_dhw):
    PROBES["c3_" + _f.__name__] = _f
