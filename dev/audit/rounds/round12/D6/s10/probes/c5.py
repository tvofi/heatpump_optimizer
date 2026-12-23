"""Probes for D6 s10 chunk 5 (Finnish options text against production)."""
import ast
import asyncio
import inspect
import pathlib
import textwrap
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

from custom_components.heatpump_optimizer import (
    config_flow as cf, const, coordinator as co, disinfection, duty_ledger, duty_switch, entry_config,
    fault_hold, fault_log, flow_anchor, flow_meter, freq_control, grid_fee, inputs, legionella,
    power_guard, pump_arbiter as pa, pump_mode, pump_schedule, pump_signals, rooms, sensor,
    setpoint_check, silent_mode, supply_hold, thermal_model as tm,
)

UTC = timezone.utc
NOW = datetime(2026, 1, 14, 12, 0, tzinfo=UTC)


def src(obj):
    return textwrap.dedent(inspect.getsource(obj))


def has(obj, *exprs):
    """Each expression (compared as unparsed AST) occurs in obj's code."""
    tree = ast.unparse(ast.parse(src(obj)))
    missing = [e for e in exprs if ast.unparse(ast.parse(e)) not in tree]
    return not missing, f"missing={missing}"


def rows(step, group=None):
    return [r for r in cf._OPTION_FIELDS if r.step == step and (group is None or r.group == group)]


def keys(step, group=None):
    return [r.key for r in rows(step, group)]


FIELDS = {
    ("entities_metering", "compressor"): ["compressor_freq_entity", "compressor_freq_sensor", "flow_meter_entity", "house_flow_meter_entity",
        "house_supply_temp_entity", "house_return_temp_entity", "freq_control_mode", "compressor_freq_min_hz", "compressor_freq_max_hz"],
    ("rooms", None): ["room_temperature_entities", "room_lift_enabled"],
    ("entities_pump", None): ["no_cooling_circuit", "pump_duty_mode", "mode_leg_heat_min_minutes", "mode_leg_dhw_min_minutes",
        "space_hysteresis_entity", "dhw_hysteresis_entity", "fault_hold", "heat_pump_backup_heater_entity", "heat_pump_duty_entity",
        "heat_pump_dhw_booster_entity"],
    ("hot_water_tank", "tank"): ["shower_flow_lpm"],
    ("hot_water_tank", "inlet"): ["dhw_inlet_entity", "dhw_inlet_seasonal_amplitude", "dhw_inlet_temp"],
    ("hot_water_tank", "recovery"): ["greywater_recovery_effectiveness"],
    ("hot_water_tank", "disinfection"): ["dhw_disinfection_mode", "dhw_disinfection_switch_entity", "dhw_elastic_legionella_enabled",
        "dhw_free_disinfection_enabled", "dhw_legionella_min_interval_days", "dhw_quantile_targets_enabled"],
    ("hot_water_pumps", None): ["vvc_pump_entity", "vvc_lead_minutes"],
    ("grid_connection", None): ["main_fuse_amperes", "main_fuse_phases", "fuse_guard_enabled", "peak_guard_enabled", "peak_guard_margin_kw"],
    ("grid_fees", None): ["dso_product", "grid_fee_mode", "grid_fee_fixed", "grid_fee_rules", "grid_fee_entity", "contract_fixed_price"],
}


def c5_fields():
    bad = [(s, g, k) for (s, g), ks in FIELDS.items() for k in ks if k not in keys(s, g)]
    return not bad, f"missing={bad}"


# -- meters ------------------------------------------------------------------
def inst(**cfg):
    return tm.probe_install(cfg)


def c5_meter_sources():
    base = {"heat_pump_thermal_power_entity": "sensor.heat", "heat_pump_power_entity": "sensor.p"}
    metered = inst(**base).cop_measured(False)
    est_p = inst(**base, heat_pump_power_source="estimate").cop_measured(False)
    est_h = inst(**base, heat_pump_thermal_power_source="estimate").cop_measured(False)
    auto = inst(heat_pump_thermal_power_entity="sensor.estimated_heat", heat_pump_power_entity="sensor.p")
    autop = inst(heat_pump_thermal_power_entity="sensor.heat", heat_pump_power_entity="sensor.p_estimate")
    trains = inst(**base, heat_pump_power_source="estimate").cop_sample(3.0, False)
    ok = metered and not est_p and not est_h and auto.cop_estimated and autop.cop_estimated and trains is False
    return ok, f"metered={metered} est_power={est_p} est_heat={est_h} auto={auto.cop_estimated},{autop.cop_estimated} estimate_sample={trains}"


def c5_heat_sees_dhw():
    base = {"heat_pump_thermal_power_entity": "sensor.h", "heat_pump_power_entity": "sensor.p"}
    off, on = inst(**base), inst(**base, heat_meter_sees_dhw=True)
    counter = flow_meter.read_heat_output_kw(None, {"heat_pump_heat_energy_entity": "sensor.e", "heat_pump_thermal_power_entity": "sensor.h"})
    flow_skipped = inst(**base, flow_meter_entity="sensor.f", heat_pump_supply_temp_entity="s", heat_pump_return_temp_entity="r").flow_heat
    ok = not off.cop_measured(True) and on.cop_measured(True) and counter is None and not flow_skipped
    return ok, f"off_dhw={off.cop_measured(True)} on_dhw={on.cop_measured(True)} counter_outranks={counter is None and not flow_skipped}"


def reader_of(value):
    return NS(read=lambda key: NS(ok=True, value=value))


def c5_cop_sensor():
    cfg = {"heat_pump_cop_entity": "sensor.cop"}
    got = [flow_meter.read_cop(reader_of(v), cfg) for v in (0.4, 0.5, 10.0, 10.1)]
    ref = has(co.HeatPumpOptimizerCoordinator._fold_cop_evidence,
              "install.cop_sample(observed_cop if install.cop_sensor else heat_kw, bool(cop_curve_dhw))")[0]
    need = flow_meter.cop_entity_needs_power(dict(cfg), {})
    fine = flow_meter.cop_entity_needs_power({**cfg, "heat_pump_energy_entity": "x", "heat_pump_heat_energy_entity": "h"}, {})
    ok = got == [None, 0.5, 10.0, None] and ref and bool(need) and not fine
    return ok, f"readings={got} sensor_answers_alone={ref} refusal={need}"


def c5_cop_source():
    cfg = {"heat_pump_cop_entity": "sensor.cop", "heat_pump_power_entity": "sensor.p"}
    m = inst(**cfg).cop_measured(False)
    e = inst(**cfg, heat_pump_cop_source="estimate")
    a = inst(heat_pump_cop_entity="sensor.cop_estimated", heat_pump_power_entity="sensor.p")
    ok = m and not e.cop_measured(False) and e.cop_sample(3.0, False) is False and a.cop_estimated
    return ok, f"meter={m} estimate={e.cop_measured(False)} auto_id={a.cop_estimated}"


def c5_cop_dhw():
    cfg = {"heat_pump_cop_entity": "sensor.cop", "heat_pump_power_entity": "sensor.p"}
    off = inst(**cfg).cop_measured(True)
    on = inst(**cfg, heat_pump_cop_sees_dhw=True).cop_measured(True)
    follows = inst(**cfg, heat_meter_sees_dhw=True).cop_measured(True)
    return (not off and on and follows), f"off={off} on={on} unset_follows_heat={follows}"


def c5_house_power():
    a = has(co.HeatPumpOptimizerCoordinator._power_headroom, "house_now = float(self._measured_house_power)")[0]
    code = pathlib.Path(co.__file__).read_text()
    b = "_measured_house_power" in code and "_baseline_house_load" in code
    tracker = [l.strip() for l in code.splitlines() if "CONF_HOUSE_POWER_ENTITY" in l]
    return a and b, f"headroom_reads_house={a} house_entity_lines={tracker[:3]}"


# -- compressor / flow --------------------------------------------------------
def state(v, **attrs):
    return NS(state=str(v), attributes=attrs)


def c5_freq_reading():
    states = {"number.f": state(50, min=25, max=90), "sensor.f": state(41), "number.bare": state(50)}
    both = freq_control.resolve_reading("number.f", "sensor.f", states.get, 20, 120)
    sensor_only = freq_control.resolve_reading(None, "sensor.f", states.get, 20, 120)
    bare = freq_control.resolve_reading("number.bare", None, states.get, 20, 120)
    ok = both == (41.0, 25.0, 90.0, "number") and sensor_only == (41.0, 20.0, 120.0, "sensor") and bare[1:3] == (20.0, 120.0)
    return ok, f"both={both} sensor={sensor_only} bare={bare}"


def c5_freq_map():
    m = freq_control.FrequencyMap()
    for _ in range(10):
        m.observe(30.0, 1.0, 20, 120)
    s = m.summary(20, 120)
    target = m.recommend(1.0, 20, 120)
    mids = {k: v["mid_hz"] for k, v in s.items()}
    return (mids == {"1": 35.0} and target == 35.0), f"buckets={mids} recommend={target}"


def c5_freq_control():
    fn = co.HeatPumpOptimizerCoordinator._command_frequency
    a = has(fn, "float(np.clip(target, hz_min, hz_max))")[0]
    b = "'number', 'set_value'" in ast.unparse(ast.parse(src(fn)))
    w = freq_control.FrequencyWatchdog()
    w.note_command(50)
    seq = [w.note_report(20) for _ in range(4)]
    mode = co.HeatPumpOptimizerCoordinator._freq_mode
    fake = NS(_config=NS(compressor_freq_entity=None, compressor_freq_sensor="sensor.f", freq_control_mode="control"), _freq_fallback=False)
    fake._ctx = fake
    observe_only = mode(fake)
    ok = (a and b and freq_control.FREQ_WRITE_MIN_INTERVAL_S == 300 and seq == [False, False, False, True]
          and const.DEFAULT_FREQ_CONTROL_MODE == "observe" and observe_only == "observe")
    return ok, f"clamp={a} set_value={b} interval={freq_control.FREQ_WRITE_MIN_INTERVAL_S} watchdog(grace,1,2,3)={seq} default={const.DEFAULT_FREQ_CONTROL_MODE} sensor_only={observe_only}"


def c5_flow_meter():
    units = [u for u in ("L/min", "L/s", "m³/h", "kg/s") if inputs.normalize_flow_kg_s(1.0, u) is not None]
    needs = flow_meter.needs_probes({"flow_meter_entity": "sensor.f"}, {})
    counter = flow_meter.read_heat_output_kw(None, {"heat_pump_heat_energy_entity": "e", "flow_meter_entity": "f"})
    with_power = inst(flow_meter_entity="f", heat_pump_supply_temp_entity="s", heat_pump_return_temp_entity="r",
                      heat_pump_power_entity="p", compressor_freq_sensor="x")
    ok = len(units) == 4 and bool(needs) and counter is None and with_power.flow_heat
    return ok, f"units={units} needs_probes={needs} flow_heat_beside_power={with_power.flow_heat}"


def c5_house_flow():
    ref = flow_meter.house_meter_refusal({"house_flow_meter_entity": "sensor.f"}, {})
    none = flow_meter.read_house_heat_kw(None, {"house_flow_meter_entity": "sensor.f"})
    kept = flow_meter.house_meter_page({"house_supply_temp_entity": "sensor.s"}, {})
    kept2 = flow_meter.house_meter_page({"house_supply_temp_entity": "sensor.s", "house_flow_meter_entity": "sensor.f"}, {})
    pre = flow_meter.house_probe_suggestions({"heat_pump_supply_temp_entity": "sensor.s", "heat_pump_return_temp_entity": "sensor.r"})
    replay = "coord._flow_bias.house_heat_kw" in src(co._replay_interval)
    ok = (ref == {"base": "house_flow_meter_needs_probes"} and none is None and kept == {} and "house_supply_temp_entity" in kept2
          and pre["house_supply_temp_entity"] == "sensor.s" and replay)
    return ok, f"refusal={ref} saved_without_flow={kept} prefill={pre} learners_get_house_heat={replay}"


# -- rooms ----------------------------------------------------------------------
def room(i, t, target=None, mode="heat", problem=None):
    return rooms.RoomReading(f"climate.r{i}", t, target, None, mode, problem)


def c5_rooms_summary():
    r = [room(1, 20.0), room(2, 22.0), room(3, None, problem="stale")]
    pub = rooms.published(r)["rooms"]
    health = "never recorded in ``reader.health``" in (inputs.read_room.__doc__ or "")
    calls = [n for n in ast.walk(ast.parse(src(inputs.read_room))) if isinstance(n, ast.Call) and "health" in ast.unparse(n.func)]
    ok = pub["average"] == 21.0 and pub["spread"] == 2.0 and pub["dropped"] == {"climate.r3": "stale"} and not calls
    return ok, f"avg={pub['average']} spread={pub['spread']} dropped={pub['dropped']} health_calls={len(calls)} doc={health}"


def c5_rooms_max():
    errs = asyncio.run(cf._room_errors(None, {"room_temperature_entities": ["x"] * 33}, {})) if hasattr(cf, "_room_errors") else None
    code = pathlib.Path(cf.__file__).read_text()
    refuses = "len(submit.get(CONF_ROOM_TEMPERATURE_ENTITIES) or ()) > rooms.ROOMS_MAX" in code
    return rooms.ROOMS_MAX == 32 and refuses, f"max={rooms.ROOMS_MAX} refuses={refuses}"


class Cfg:
    holiday_dates = ()
    dt_hours = 0.25

    def get_comfort_temp(self, hour, when=None):
        return 21.0

    def get_temp_bounds(self, hour, when=None):
        return (19.0, 23.0)


def c5_room_lift():
    cold = [room(1, 17.0, 21.0)]
    held = rooms.resolve(cold, None, None, Cfg(), 19.0, NOW)
    lim = rooms.floor_limits(held, None, Cfg(), NOW, 40)["room_lifts"]
    off = rooms.resolve([room(1, 17.0, 21.0, mode="off")], None, None, Cfg(), 21.0, NOW).lift_c
    cool = rooms.resolve([room(1, 17.0, 21.0, mode="cool")], None, None, Cfg(), 21.0, NOW).lift_c
    same = rooms.resolve([room(1, 20.0, 21.0)], None, None, Cfg(), 20.0, NOW).lift_c
    ok = held.lift_c == 1.0 and lim.max() <= 1.0 and lim[0] < lim[5] and off == cool == same == 0.0 and const.DEFAULT_ROOM_LIFT_ENABLED is False
    return ok, f"lift={held.lift_c} steps0,5={lim[0]},{lim[5]} off={off} cool={cool} house_equally_short={same}"


def c5_room_gates():
    base = dict(enabled=True, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False)
    got = [rooms.gate(**{**base, k: True}) for k in ("economy", "open_window", "away", "manual_pin", "two_zone")]
    hol = Cfg()
    hol.holiday_dates = (NOW.date(),)
    h = rooms.resolve([room(1, 17.0, 21.0)], None, None, hol, 21.0, NOW).gate
    return got == ["economy", "open_window", "away", "manual_pin", "two_zone"] and h == "holiday", f"{got} holiday={h}"


def c5_room_sensor():
    s = src(sensor.RoomSpreadSensor)
    lift = rooms._lift(rooms.HeldLift(0.5, "climate.r1"))
    ok = "'lift'" in s.replace('"', "'") and lift["entity"] == "climate.r1" and lift["size"] == 0.5
    return ok, f"attr lift={lift}"


# -- pump: cooling, duty ------------------------------------------------------------
class O:
    def __init__(self, **kw):
        self.__dict__.update(kw)


class Hass:
    def __init__(self, states):
        self.calls = []
        self.data = {}
        self.states = NS(get=states.get)

        async def call(domain, service, data, blocking=False, **kw):
            self.calls.append((domain, service, data))
        self.services = NS(async_call=call)


def cooling_run(**cfg):
    mode = NS(state="Cooling", attributes={"options": ["Cooling", "Heating", "Heating + DHW"]})
    hass = Hass({"select.m": mode})
    inp = O(hass=hass, config={"heat_pump_mode_entity": "select.m", **cfg}, mode="auto", entry_released=False)
    held = NS(cooling_returned=None, return_unheld=False, cooling_asked=False)
    entry = O()
    a = asyncio.run(supply_hold.return_heating(entry, held, inp, NOW))
    b = asyncio.run(supply_hold.return_heating(entry, held, inp, NOW + timedelta(minutes=2)))
    return a, b, hass.calls


def c5_no_cooling():
    a, b, calls = cooling_run(no_cooling_circuit=True)
    off = cooling_run()
    ro = has(supply_hold.return_heating, "entity.split('.', 1)[0] not in pump_mode.WRITABLE_DOMAINS")[0]
    ok = a and not b and len(calls) == 1 and calls[0][2].get("option") == "Heating" and not off[2] and ro \
        and "sensor" not in pump_mode.WRITABLE_DOMAINS and supply_hold.RETRY_MINUTES == 5
    return ok, f"calls={calls} second_within_2min={b} off_calls={off[2]} retry={supply_hold.RETRY_MINUTES}"


def c5_no_cooling_guards():
    return (all(x in src(supply_hold.return_heating) for x in ("inp.mode == MODE_OFF", "fault_hold.consult(entry, inp, now)")),
                       "return_heating returns on optimizer Off and on fault hold")


def c5_cooling_repair():
    ok = has(supply_hold.note_cooling, "not EntryConfig.from_mapping(inp.config).no_cooling_circuit",
             "issues.set_issue(inp.hass, ISSUE_COOLING, True, translation_key=f'{ISSUE_COOLING}_{mode.text_key}')")
    return ok


def c5_duty_off_writes_mode():
    """The claim: with pump_duty_mode off/observe the mode is never written."""
    res = {}
    for duty in ("off", "observe"):
        _a, _b, calls = cooling_run(pump_duty_mode=duty, no_cooling_circuit=True)
        res[duty] = calls
    return not any(res.values()), f"writes with no_cooling_circuit: {res}"


def c5_duty_observe():
    ok = has(pa._arbitrate, "mode != DUTY_CONTROL or _pump_off(inp, held) or _fault_stands(inp.hass, held, faulted)")[0]
    off = has(pa.apply, "mode == DUTY_OFF")[0]
    from custom_components.heatpump_optimizer import arbiter_record
    n = arbiter_record.log_steps() if callable(arbiter_record.log_steps) else arbiter_record.log_steps
    ev = has(pa._observe, "float(power) >= ran_kw(inp)")[0]
    return ok and off and n == 96 and ev and const.DEFAULT_PUMP_DUTY_MODE == "off", f"control_only_writes={ok} ledger_steps={n}(x15min=24h) default={const.DEFAULT_PUMP_DUTY_MODE}"


def c5_switch_still_planned():
    code = src(supply_hold.supply_write) if hasattr(supply_hold, "supply_write") else ""
    ok = "pump_duty_mode" not in src(pa.switch_supply) and "pump_duty_mode" not in code and "duty_mode" not in src(pa.write_supply)
    return ok, "switch_supply/write_supply/supply_write do not gate on pump_duty_mode"


def inlet_order():
    return [k for k in flow_anchor.FLOW_INLET_KEYS]


def c5_control_setpoints_flow():
    want = [const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, const.CONF_BUFFER_TANK_TEMP_ENTITY,
            const.CONF_FLOOR_RETURN_TEMP_ENTITY, const.CONF_VALVE_OUTLET_TEMP_ENTITY]
    return (pa.FLOW_HEAT_C == 55 and const.DEFAULT_FLOW_MIN_LIFT_K == 5 and pa.FLOW_HOLD_C == 35 and pa.FLOW_GATE_C == 25
            and inlet_order() == want and pa._as_target({"space_setpoint_unit": "return"}, 25.0) == 20.0), \
        f"heat={pa.FLOW_HEAT_C} lift={const.DEFAULT_FLOW_MIN_LIFT_K} hold={pa.FLOW_HOLD_C} gate={pa.FLOW_GATE_C} inlets={inlet_order()}"


def c5_control_hold_return():
    """The text's 35 (no reading / not in charge) must hold for a return set-point too."""
    cfg = {"space_setpoint_unit": "return"}
    floor = pa._as_target(cfg, pa.FLOW_HOLD_C)
    a = has(pa._floor_on_c, "_as_target(inp.config, FLOW_HOLD_C) if floor_c is None else floor_c")[0]
    b = has(pa._flow_target, "_as_target(inp.config, FLOW_HOLD_C if curve is None else max(curve, FLOW_HOLD_C))")[0]
    return not (a and b and floor != 35.0), f"return set-point: hold/no-reading value={floor} degC, not 35"


def c5_mode_rows():
    opts = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
    st = {"select.m": NS(state="Heating", attributes={"options": opts})}
    inp = NS(hass=NS(states=NS(get=st.get)), config={"heat_pump_mode_entity": "select.m"}, disinfecting=False,
             params=NS(dhw_enabled=True))
    old = pa.cooling_mode
    pa.cooling_mode = lambda *a: None
    try:
        got = {d: pa._mode_for(inp, d) for d in ("dhw", "space", "idle", "both", None)}
        inp.disinfecting = True
        dis = pa._mode_for(inp, "space")
    finally:
        pa.cooling_mode = old
    from custom_components.heatpump_optimizer import duty_legs
    ok = got == {"dhw": "DHW", "space": "heat", "idle": None, "both": "HEATDHW", None: "HEATDHW"} and dis == "HEATDHW" \
        and duty_legs.SPLIT_MIN_MINUTES == 5
    return ok, f"{got} disinfecting_space={dis} split_min={duty_legs.SPLIT_MIN_MINUTES}"


def c5_gate_dhw_30():
    """The claim: with no single-duty option the hot water set-point is lowered to 30 degC."""
    cold = pa._dhw_gate_c(NS(state=NS(dhw_temperature=24.0, dhw_start_hysteresis_k=5.0)))
    warm = pa._dhw_gate_c(NS(state=NS(dhw_temperature=45.0, dhw_start_hysteresis_k=5.0)))
    return cold == 30.0 and warm == 30.0, f"gate: tank 45 -> {warm}, tank 24 hyst 5 -> {cold} (DHW_GATE_C={pa.DHW_GATE_C})"


def c5_lease():
    def run(outdoor, room_c):
        held = NS(dhw_since=NOW - timedelta(minutes=60))
        inp = NS(state=NS(outdoor_temperature=outdoor), plan=None)
        old = pa._below_plan
        pa._below_plan = lambda *a: room_c
        try:
            return pa._leased(inp, held, "dhw", NOW)
        finally:
            pa._below_plan = old
    got = (run(0, True), run(-11, True), run(-11, False))
    return (pa.LEASE_MINUTES == 90 and pa.COLD_LEASE_MINUTES == 30 and got == ("dhw", None, "dhw")), \
        f"lease={pa.LEASE_MINUTES}/{pa.COLD_LEASE_MINUTES} rail={pa.COLD_RAIL_C} at60min={got}"


def c5_silent_switch():
    a = pa._entities({"heat_pump_capacity_limited_entity": "switch.night"})["silent"]
    b = pa._entities({"heat_pump_capacity_limited_entity": "binary_sensor.night"})["silent"]
    c = has(pa._silent_target, "quiet_windows.inside_silent(spec, cfg.quiet_off_windows, now)")[0]
    return a == "switch.night" and b is None and c, f"switch={a} binary={b}"


def c5_rewrite():
    ok = has(pa.hold, "held.misses[slot] > 1")[0]
    return ok and pa.RETRY_MINUTES == 5 and pa.ECHO_GRACE_S == 20, f"retry={pa.RETRY_MINUTES}min grace={pa.ECHO_GRACE_S}s"


def kept(current, since_min, wanted, heat_min=10, dhw_min=10, previous=pump_mode.MODE_DHW):
    mode = pump_mode.MODE_DHW if current == "dhw" else pump_mode.MODE_HEAT
    rec = NS(leg=(mode, NOW - timedelta(minutes=since_min), previous), leg_observed=False, observed_keep=None)
    return duty_switch._kept_leg(rec, wanted, NOW, NS(dhw_min=dhw_min, heat_min=heat_min), (), NOW)


def c5_mode_legs():
    got = (kept("space", 3, "dhw"), kept("space", 15, "dhw"), kept("dhw", 3, "space"), kept("dhw", 15, "space"),
           kept("dhw", 3, "space", dhw_min=0), kept("space", 3, "dhw", heat_min=0))
    ok = got == ("space", "dhw", "dhw", "space", "space", "dhw") and const.DEFAULT_MODE_LEG_MIN_MINUTES == 10
    short = has(duty_switch._kept_leg, "0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need")[0]
    return ok and short, f"(heat@3,heat@15,dhw@3,dhw@15,dhw_min=0,heat_min=0)={got}"


def c5_own_charge_kept():
    rec = NS(leg=None, leg_observed=False, observed_keep=None)
    rule = NS(dhw_min=10, heat_min=10)
    since = NOW - timedelta(minutes=2)
    a = duty_switch._kept_leg(rec, "space", NOW, rule, (), NOW, ("dhw", since))
    b = duty_switch._kept_leg(rec, "space", NOW, rule, (), NOW, ("space", since))
    c = has(duty_switch._current_leg, "rec.leg_observed and duty not in (current, 'defrost', None)")[0]
    return a == "dhw" and b == "space" and c, f"observed dhw -> {a}; sensor left dhw -> {b}"


def c5_duty_words():
    got = [pump_mode.served_duty(x) for x in ("heating", "hot_water", "defrost", "no_request")]
    return got == ["space", "dhw", "defrost", "idle"], f"{got}"


def hstate(value, unit):
    return NS(get=lambda e: NS(state=str(value), attributes={"unit_of_measurement": unit}))


def c5_hyst_units():
    got = [inputs.read_temperature_delta_k(NS(states=hstate(v, u)), "sensor.h") for v, u in ((5, "K"), (5, "°C"), (9, "°F"), (21, "K"))]
    return got == [5.0, 5.0, 5.0, None], f"{got}"


def c5_space_hyst():
    lift = [tm.start_flow_min_lift_k({}, h) for h in (8.0, None)]
    a = has(pa._floor_lift_k, "start_flow_min_lift_k(inp.config, getattr(inp.state, 'space_start_hysteresis_k', None))")[0]
    return lift == [8.0, 5.0] and a, f"lift with hysteresis 8 / none = {lift}"


def c5_dhw_hyst():
    got = [tm.dhw_start_below_c(55, h) for h in (5.0, 0.0, None)]
    return got == [50.0, None, None], f"start_below(55, 5/0/None)={got}"


def c5_dhw_start_mask():
    from custom_components.heatpump_optimizer import dhw_start
    code = src(dhw_start)
    a = "start[cycle_step] = dhw_start_below_c(dhw_step_target_c(params, True, grid), hysteresis_k)" in code
    b = "'not-startable'" in src(duty_ledger).replace('"', "'")
    return a and b, f"cycle_step_judged_on_cycle_temp={a} ledger_not_startable={b}"


def c5_dhw_min_warning():
    seen = []
    old = setpoint_check.set_issue
    setpoint_check.set_issue = lambda hass, key, on, **kw: seen.append(on)
    old2 = setpoint_check.dhw_step_target_c
    setpoint_check.dhw_step_target_c = lambda *a: 55.0
    try:
        for floor in (52.0, 48.0):
            setpoint_check._dhw_start(NS(states=hstate(5, "K")), {"dhw_hysteresis_entity": "sensor.h"},
                                      NS(dhw_min_temp=floor, dhw_enabled=True))
    finally:
        setpoint_check.set_issue = old
        setpoint_check.dhw_step_target_c = old2
    return seen == [True, False], f"raised for floor 52/48 with start 50: {seen}"


def c5_fault_text():
    healthy = [fault_log.code_text([s]) for s in ("OK", "normal", "idle")]
    bad = [fault_log.code_text(["E5, P3"]), fault_log.code_text(["Heating now"])]
    ok = healthy == [None] * 3 and bad == ["E5, P3", "Heating now"] and fault_log.EPISODES_MAX == 200 and const.FAULT_TEXT_ENTITIES_MAX == 4
    return ok, f"healthy={healthy} codes={bad} episodes_max={fault_log.EPISODES_MAX} max={const.FAULT_TEXT_ENTITIES_MAX}"


def c5_fault_diag():
    code = pathlib.Path(inspect.getfile(fault_log)).with_name("diagnostics.py").read_text()
    s = src(fault_log.diagnostics_view)
    return '("fault_log", lambda c: fault_log.diagnostics_view(c.entry))' in code and "episodes" in s, "fault_log in diagnostics with episodes"


def c5_fault_hold():
    changed = NOW
    st = NS(state="on", attributes={}, last_changed=changed, last_updated=changed, last_reported=changed)
    hass = O(states=NS(get=lambda e: st), data={})
    cfg = {"heat_pump_fault_entity": "binary_sensor.f", "fault_hold": True}
    raised = []
    old = (fault_hold.issues.set_issue, fault_hold.issues.clear_issue)
    fault_hold.issues.set_issue = lambda *a, **k: raised.append("set")
    fault_hold.issues.clear_issue = lambda *a, **k: raised.append("clear")

    class E:
        pass
    e = E()
    try:
        a = fault_hold.holding(e, hass, cfg, off=False, now=NOW + timedelta(minutes=5))
        b = fault_hold.holding(e, hass, cfg, off=False, now=NOW + timedelta(minutes=10))
        gate = fault_hold.gate(e, NS(), NS(hass=hass, config=cfg, mode="auto", entry_released=False), False)
        st.state = "off"
        c = fault_hold.holding(e, hass, cfg, off=False, now=NOW + timedelta(minutes=11))
    finally:
        fault_hold.issues.set_issue, fault_hold.issues.clear_issue = old
    writers = [n for n in ("coordinator.py", "heat_curve.py", "pump_arbiter.py", "supply_hold.py", "early_cutoff.py")
               if "fault_hold." in pathlib.Path(inspect.getfile(fault_hold)).with_name(n).read_text()]
    return (not a and b and gate is None and not c and raised == ["set", "clear"] and len(writers) == 5), \
        f"at5={a} at10={b} off_gated={gate} cleared={raised} writers={writers}"


def interval_power(electric):
    fake = NS(_commanded_split=lambda: (2.0, 0.0), _immersion_active=False, _measured_power=2.0,
              _pump_signals=NS(electric_heat=NS(resistive_heat=electric), mode_observed=False, space_heat=True),
              _config=NS(heat_pump_power_entity="sensor.p"), _thermal_params=NS(), _accuracy=NS(draw=None))
    fake._ctx = fake
    old = co.heat_energy.meter_of
    co.heat_energy.meter_of = lambda s: NS(attribution=lambda sp: NS(space=1.0, dhw=0.0), unplanned_charge=lambda sp: False)
    old2 = co.heat_energy.ran_hot_water
    co.heat_energy.ran_hot_water = lambda a: False
    try:
        return co.HeatPumpOptimizerCoordinator._interval_space_power(fake)
    finally:
        co.heat_energy.meter_of, co.heat_energy.ran_hot_water = old, old2


def c5_backup_house_learners():
    """The claim: the house learners keep running while the backup heater is on."""
    a, b = interval_power(False), interval_power(True)
    s = pathlib.Path(co.__file__).read_text()
    skips = "if previous_state is None or previous_time is None or power is None:" in s and "power = self._interval_space_power()" in s
    return not (a is not None and b is None and skips), f"interval power with a power meter: heater off={a} heater on={b}; None skips the house-loss interval={skips}"


def c5_backup_cop_block():
    mk = lambda flag: NS(_immersion_active=False, _pump_signals=NS(electric_heat=NS(compressor_draw_distorted=flag)))
    d = pump_signals.PumpElectricHeat(backup_heater=True)
    e = pump_signals.PumpElectricHeat(dhw_booster=True)
    f = pump_signals.PumpElectricHeat(capacity_limited=True)
    ok = co._cop_fold_blocked(mk(True)) and d.compressor_draw_distorted and e.compressor_draw_distorted and f.compressor_draw_distorted
    return ok, f"distorted backup/booster/limited={d.compressor_draw_distorted},{e.compressor_draw_distorted},{f.compressor_draw_distorted}"


def c5_capacity_power_kept():
    f = pump_signals.PumpElectricHeat(capacity_limited=True)
    return (not f.resistive_heat and interval_power(f.resistive_heat) is not None), f"capacity-limited interval keeps measured power: {interval_power(f.resistive_heat)}"


def c5_immersion_feedback():
    fake = NS(_config=NS(immersion_feedback_enabled=True),
              _immersion_events=[(NOW - timedelta(days=d)).isoformat() for d in (1, 2, 3)])
    fake._ctx = fake
    fn = co.HeatPumpOptimizerCoordinator._immersion_dhw_margin
    a = fn(fake, NOW)
    fake._config.immersion_feedback_enabled = False
    b = fn(fake, NOW)
    edge = has(co.HeatPumpOptimizerCoordinator._detect_immersion,
               "self._pump_signals.electric_heat.dhw_booster_started")[0]
    return a == 2.0 and b == 0.0 and edge, f"margin on={a} off={b} booster_edge_recorded={edge}"


def c5_immersion_needs_power():
    p = tm.ThermalParameters.from_config({})
    return (not co.immersion_over(None, p, 2.0) and co.immersion_over(50.0, p, 2.0)), "the meter detector needs a measured power"


def c5_supply_lift():
    on = tm.ThermalParameters.from_config({"flow_curve_cop_enabled": True})
    off = tm.ThermalParameters.from_config({})
    a = has(tm.ThermalModel.compute_cop, "self.curve_flow_temp(outdoor_temp) if self.params.flow_curve_cop else None")[0]
    b = has(tm.ThermalModel.curve_flow_temp, "min(curve + p.flow_curve_bias, FLOW_SUPPLY_MAX_C)")[0]
    c = has(co._fold_flow_lift, "coord._flow_bias.observe(supply, curve)")[0]
    return on.flow_curve_cop and not off.flow_curve_cop and a and b and c, f"default={off.flow_curve_cop} on={on.flow_curve_cop}"


# -- tank -------------------------------------------------------------------------
def c5_shower():
    hits = [p.name for p in pathlib.Path(cf.__file__).parent.glob("*.py")
            if ".shower_flow_lpm" in p.read_text() and p.name != "config_flow.py"]
    ok = hits == ["coordinator.py"] and 'out["shower_minutes"] = round(litres / flow, 1)' in src(co.HeatPumpOptimizerCoordinator._dhw_mixed_water)
    return ok, f"readers={hits}"


def c5_inlet():
    p = tm.ThermalParameters.from_config({"dhw_inlet_temp": 10.0, "dhw_inlet_seasonal_amplitude": 3.0})
    cold, warm = p.seasonal_inlet_temp(60), p.seasonal_inlet_temp(242)
    flat = tm.ThermalParameters.from_config({}).seasonal_inlet_temp(60)
    live = has(co._live_sensor_fields, "params.seasonal_inlet_temp(now.timetuple().tm_yday) if inlet is None else inlet")[0]
    ok = abs(cold - 7) < 0.01 and abs(warm - 13) < 0.01 and flat == 10.0 and const.DEFAULT_DHW_INLET_TEMP == 10 and live
    return ok, f"day60={cold:.2f} day242={warm:.2f} default={flat} probe_wins={live}"


def c5_greywater():
    a = tm.ThermalParameters.from_config({}).dhw_draw_power
    b = tm.ThermalParameters.from_config({"greywater_recovery_effectiveness": 0.5}).dhw_draw_power
    return const.DEFAULT_GREYWATER_RECOVERY == 0 and abs(b - a / 2) < 1e-9, f"draw 0={a:.3f} 0.5={b:.3f}"


def switch_run(mode="control", already=False, blocked=False):
    st = {"switch.d": "on" if already else "off"}
    calls = []

    async def svc(domain, service, data, blocking=False):
        calls.append(service)
        st["switch.d"] = "on" if service == "turn_on" else "off"
    sw = disinfection.DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": mode}, svc, st.get)
    sw.observed = already

    async def go():
        await sw.turn_on(dhw_blocked=blocked)
        sw._readings = {"switch.d": (st["switch.d"] == "on", None)}
        sw.end_boost()
        await sw.release(NOW)
    asyncio.run(go())
    return calls, st["switch.d"]


def c5_disinfection_switch():
    got = [switch_run("observe")[0], switch_run()[0], switch_run(already=True), switch_run(blocked=True)[0]]
    ok = got[0] == [] and got[1] == ["turn_on", "turn_off"] and got[2] == ([], "on") and got[3] == []
    none = disinfection.DisinfectionSwitch({"dhw_disinfection_mode": "control"}, None, lambda e: None).controlling
    return ok and not none, f"observe,control,already_on,blocked={got} control_without_switch={none}"


def c5_disinfection_hand():
    st = {"switch.d": "off"}

    async def svc(domain, service, data, blocking=False):
        st["switch.d"] = "on" if service == "turn_on" else "off"
    sw = disinfection.DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control"}, svc, st.get)

    async def go():
        sw.observed = False
        await sw.turn_on(dhw_blocked=False)
        st["switch.d"] = "off"
        st["switch.d"] = "on"  # a person turns it on by hand during the cycle
        sw._readings = {"switch.d": (True, None)}
        sw.end_boost()
        await sw.release(NOW)
    asyncio.run(go())
    return st["switch.d"] == "off", f"after cycle end: {st['switch.d']}"


def c5_disinfection_attr():
    """The claim: the switch state is shown on the hot water sensor's attributes."""
    view = {"dhw_disinfection_switch": {"entity_id": "switch.d", "mode": "observe", "state": True}}
    shown = []
    for name in ("DHWTemperatureSensor", "DHWScheduleSensor"):
        cls = getattr(sensor, name)
        fake = NS(coordinator=NS(data={**view, "predictive_info": {}}), _data=lambda: {**view, "predictive_info": {}})
        attrs = cls.extra_state_attributes.fget(fake)
        if "dhw_disinfection_switch" in attrs:
            shown.append(name)
    root = pathlib.Path(sensor.__file__).parent
    readers = [p.name for p in root.glob("*.py") if p.name in ("sensor.py", "binary_sensor.py", "climate.py", "switch.py", "entity.py")
               and "dhw_disinfection_switch\"" in p.read_text()]
    return bool(shown or readers), f"sensors showing it={shown}; entity modules reading the payload key={readers}"


def c5_elastic():
    fn = __import__("custom_components.heatpump_optimizer.dhw_planner", fromlist=["x"])
    code = src(fn)
    hard = code.find("if deadline_step < n_steps:")
    el = code.find("params.dhw_elastic_legionella_enabled")
    gate = ">= float(params.dhw_legionella_min_interval_days) * 24.0" in code
    return 0 < hard < el and gate, f"deadline branch first={0 < hard < el} min_interval_gate={gate}"


def c5_elastic_day_or_two():
    """The claim: the cycle runs at most a day or two early."""
    lo_interval, hi_interval = _range("hot_water", "dhw_legionella_interval_days")
    lo_min, _ = _range("hot_water_tank", "dhw_legionella_min_interval_days")
    p = tm.ThermalParameters.from_config({"dhw_legionella_interval_days": 30, "dhw_legionella_min_interval_days": 1,
                                          "dhw_elastic_legionella_enabled": True})
    early = p.dhw_legionella_interval_days - p.dhw_legionella_min_interval_days
    dflt = const.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS - const.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS
    return early <= 2, f"defaults allow {dflt} days early; accepted settings interval={hi_interval}, min={lo_min} allow {early} days"


def _range(step, key):
    c = next(r for r in rows(step) if r.key == key).widget.config
    return c["min"], c["max"]


def c5_free_disinfection():
    fn = legionella.LegionellaGuard
    s = pathlib.Path(legionella.__file__).read_text()
    a = "if self.hold_minutes < DHW_LEGIONELLA_HOLD_MINUTES:" in s and "elif dhw_temp < target - CREDIT_INSTANT_MARGIN_K:" in s
    return a and const.DHW_LEGIONELLA_HOLD_MINUTES == 20, f"hold={const.DHW_LEGIONELLA_HOLD_MINUTES} instant_when_off={a}"


def c5_quantile():
    s = src(co.HeatPumpOptimizerCoordinator._dhw_plan_fields)
    ok = "params.dhw_enabled and params.dhw_windows_active and ctx._config.dhw_quantile_targets_enabled" in s and "quantile(label, 0.9)" in s
    return ok, "p90 per configured window replaces the mean when opted in"


def c5_vvc():
    win = [(6.0, 8.0)]
    at = lambda h, m: pump_schedule.vvc_should_run(datetime(2026, 1, 14, h, m), win, 30)[0]
    got = (at(5, 0), at(5, 40), at(7, 0), at(9, 0), pump_schedule.vvc_should_run(NOW, None, 30)[0])
    s = pathlib.Path(co.__file__).read_text()
    b = "scheduled = params.dhw_enabled and params.dhw_windows_active" in s
    return got == (False, True, True, False, True) and b, f"(05:00,05:40,07:00,09:00,no schedule)={got}"


# -- grid -----------------------------------------------------------------------------
def c5_fuse_zero():
    fake = NS(_fuse_kw=lambda: None, _capacity_tariff=lambda: NS(enabled=False), _measured_house_power=None)
    none = co.HeatPumpOptimizerCoordinator._power_headroom(fake)
    tar = NS(enabled=True, sample_factor=lambda now: 1.0)
    fake2 = NS(_fuse_kw=lambda: None, _capacity_tariff=lambda: tar, _peak_tracker=NS(threshold_kw=lambda t: 6.0),
               _measured_house_power=1.0, _optimization_result=None)
    with_t = co.HeatPumpOptimizerCoordinator._power_headroom(fake2)
    s = src(co.HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor)
    g = "if ctx._config.fuse_guard_enabled and (fuse_kw := self._fuse_kw()) is not None" in pathlib.Path(co.__file__).read_text()
    kw = entry_config.EntryConfig.from_mapping({"main_fuse_amperes": 0}).fuse_kw()
    ok = kw is None and const.DEFAULT_MAIN_FUSE_A == 0 and none == {"available": False} and with_t["limit_source"] == "capacity threshold" \
        and "if fuse is None" in s and g
    return ok, f"fuse_kw(0)={kw} headroom_no_tariff={none} with_tariff={with_t['limit_source']}"


def c5_fuse_cap():
    s = pathlib.Path(co.__file__).read_text()
    ok = "np.clip(fuse_kw - self._baseline_house_load(n), 0.0, None)" in s
    a = entry_config.EntryConfig.from_mapping({"main_fuse_amperes": 16}).fuse_kw()
    return ok and abs(a - 11.04) < 1e-9 and const.DEFAULT_MAIN_FUSE_PHASES == 3, f"16A 3ph={a} kW; caps = fuse - baseline"


def c5_fuse_breach_on_sensors():
    """The claim: an unreachable comfort floor under a cap is said on the plan's sensors."""
    root = pathlib.Path(sensor.__file__).parent
    users = sorted(p.name for p in root.glob("*.py") if "power_cap_breach_c" in p.read_text())
    on = [u for u in users if u in ("sensor.py", "binary_sensor.py", "climate.py", "entity.py")]
    fake_info = {"power_cap_breach_c": 3.0}
    return bool(on), f"modules using power_cap_breach_c={users}; entity modules={on}"


def c5_peak_guard():
    lever = [power_guard.has_lever(c) for c in ({"dhw_enabled": False}, {"dhw_enabled": True},
             {"dhw_enabled": False, power_guard.CURVE_SURFACE_KEYS[0]: "x"})]
    when = next(r for r in rows("grid_connection") if r.key == "peak_guard_enabled").when is power_guard.has_lever
    g = power_guard.GuardState() if hasattr(power_guard, "GuardState") else power_guard.PeakGuard()
    first = [g.update(NOW + timedelta(seconds=60 * i), "w", 4.8, 5.0, 0.5, floor_hold=False) for i in range(4)]
    engaged = g.suppressing
    g.update(NOW + timedelta(seconds=600), "w", 6.0, 5.0, 0.5, floor_hold=True)
    released = not g.suppressing
    nudge = has(co.HeatPumpOptimizerCoordinator._guard_floor_hold, "params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp")[0]
    ok = lever == [False, True, True] and when and engaged and released and nudge
    return ok, f"levers={lever} engages_below_threshold_by_margin={engaged} floor_releases={released}"


def c5_peak_meter():
    g = power_guard.PowerGuard() if hasattr(power_guard, "PowerGuard") else None
    cls = next(v for v in vars(power_guard).values() if isinstance(v, type) and hasattr(v, "dormant_reason"))
    r = cls().dormant_reason(None)
    return r == "no power meter configured", f"without a meter: {r}"


def c5_silent_windows():
    a = silent_mode.compose(None, {"silent_mode_windows": "22:00-06:00", "silent_mode_power_fraction": 0.75},
                            datetime(2026, 1, 14, 0, 0, tzinfo=UTC), 96, 0.25, 4.0)
    b = silent_mode.compose(None, {"silent_mode_windows": "", "silent_mode_power_fraction": 0.75},
                            datetime(2026, 1, 14, 0, 0, tzinfo=UTC), 96, 0.25, 4.0)
    return a is not None and a[0] == 3.0 and a[48] == 4.0 and b is None, f"00:00 cap={a[0]} noon={a[48]} empty={b}"


def c5_dso_catalog():
    pid = next(iter(grid_fee.SWEDEN_CATALOG))
    a = grid_fee.apply_catalog(pid)
    ok = a[const.CONF_GRID_FEE_MODE] == "rules" and a[const.CONF_PEAK_TARIFF_ENABLED] is True and const.CONF_GRID_FEE_RULES in a \
        and const.CONF_PEAK_TARIFF_PRICE in a and grid_fee.apply_catalog("zzz") is None and "until 2026-05-31" in grid_fee.SWEDEN_CATALOG[pid]["dated"]
    return ok, f"{pid} (dated {grid_fee.SWEDEN_CATALOG[pid]['dated']}) still written; unknown -> {grid_fee.apply_catalog('zzz')}"


def c5_grid_fee():
    def sch(**c):
        return grid_fee.GridFeeSchedule.from_config(c)
    r = sch(grid_fee_mode="rules", grid_fee_rules="= 0.2", grid_fee_fixed=0.1).current_fee(NOW)
    e = sch(grid_fee_mode="entity", grid_fee_fixed=0.1).current_fee(NOW, 0.3)
    n = sch(grid_fee_mode="none", grid_fee_fixed=0.1).current_fee(NOW)
    return abs(r - 0.3) < 1e-9 and abs(e - 0.4) < 1e-9 and n == 0.0, f"rules={r} entity={e} none={n}"


# -- Finnish wording against production's own labels and arithmetic -------------------
def _tr(lang="fi"):
    import json
    return json.loads(pathlib.Path(cf.__file__).with_name("translations").joinpath(f"{lang}.json").read_text())


def c5_tr_cop_ratio():
    text = _tr()["options"]["step"]["entities_metering"]["sections"]["meters"]["data_description"]["heat_pump_power_source"]
    ratio = flow_meter.cop_evidence(3.0, 1.0, 2.0, 6.0, 1.0)[0]
    return "mitatun tehon yli" not in text, f"production COP = heat / power = {ratio}; FI says 'mitattu lämpö mitatun tehon yli'"


def c5_tr_auto_label():
    d = _tr()
    text = d["options"]["step"]["entities_metering"]["sections"]["meters"]["data_description"]["heat_pump_cop_source"]
    label = d["selector"]["meter_source"]["options"]["auto"]
    return "Automaattinen tulkitsee" not in text, f"option label={label!r}; text says 'Automaattinen'"


def c5_tr_verdict_labels():
    d = _tr()
    text = d["options"]["step"]["entities_pump"]["data_description"]["dhw_hysteresis_entity"]
    st = d["entity"]["sensor"]["duty_step"]["state"]
    labels = (st["not-startable"], st["idle-instead"])
    return all(x.lower() in text.lower() for x in labels), f"labels={labels}"


def c5_tr_helper():
    text = _tr()["options"]["step"]["hot_water_tank"]["sections"]["disinfection"]["data_description"]["dhw_disinfection_switch_entity"]
    cop = _tr()["options"]["step"]["entities_metering"]["sections"]["meters"]["data_description"]["heat_pump_cop_entity"]
    return "tai apu," not in text, f"text says 'tai apu'; COP sensor text says 'apuri': {'apuri' in cop}"


def c5_tr_headroom_label():
    d = _tr()
    text = d["options"]["step"]["grid_connection"]["data_description"]["main_fuse_amperes"]
    label = d["entity"]["sensor"]["cost_power_headroom"]["name"]
    return "varaustilaanturi" not in text, f"headroom sensor label={label!r}; text says 'varaustilaanturi'"


PROBES = {n: f for n, f in globals().items() if n.startswith("c5_") and callable(f)}
