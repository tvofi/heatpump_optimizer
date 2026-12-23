"""sv.json claim checks, part 4: entity pages, pump telemetry, modbus prefill."""
import asyncio, contextlib, functools, inspect, json
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

from harness import FakeHass, FakeState, FakeEntry
from plants import _PaCoord, _PA_TUYA, _PA_MODBUS, _PA_T0, _pa_run, _pa_turn_off, _pa_result
from heatpump_optimizer import (accuracy, boost, config_flow as cf, const, device_prefill, duty_ledger, duty_legs,
    duty_switch, fault_hold, fault_log, flow_anchor, flow_lift, flow_meter, freq_control, frost_hold, heat_energy,
    inputs, modbus_prefill, prefill_offer, price_model, pump_arbiter as pa, pump_mode, pump_signals,
    setpoint_check, supply_hold, thermal_model as tm)
from heatpump_optimizer.arbiter_record import ArbiterState, log_steps
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.entry_config import EntryConfig

run = asyncio.run
UTC = timezone.utc
T0 = _PA_T0
SV = json.load(open("custom_components/heatpump_optimizer/translations/sv.json"))


# ---------------- flow registry helpers ----------------
def rows(page, cfg=None):
    return {r.key: r for r in cf._page_rows(page, cfg or {})}

ALL = {"space_setpoint_entity": "number.w", "space_setpoint_unit": "flow", "heat_pump_switch_entity": "switch.hp",
       "heat_pump_mode_entity": "select.m", "heat_pump_cop_entity": "sensor.cop"}

def opts(page, key):
    return rows(page, ALL)[key]

def domains(page, key):
    f = opts(page, key).widget.config["filter"][0]
    return f.get("domain"), f.get("device_class")

def rng(key):
    return cf.option_range(key)


# ---------------- arbiter helpers ----------------
def coord(duties="ssss", flow=True, options=_PA_TUYA, duty="control", cfg=None, states=None, unit=None,
          mode_state="Heating + DHW"):
    c = _PaCoord(options, duties=duties, flow=flow, duty=duty)
    base = {"pump_duty_mode": duty, "heat_pump_mode_entity": "select.pump_mode",
            "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.water_set",
            "space_setpoint_unit": unit or ("flow" if flow else "indoor"),
            "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
    base.update(cfg or {})
    c._config = EntryConfig.from_mapping(base)
    c.device("select.pump_mode", mode_state)
    for k, v in (states or {}).items():
        c.hass.states.set(k, v if isinstance(v, FakeState) else FakeState(v))
    return c

def inp(c, **kw):
    return replace(c.arbiter_inputs(), **kw)

def last(c, entity="number.water_set"):
    vals = [(d or {}).get("value", (d or {}).get("option")) for _a, _b, d in c.hass.services.calls
            if (d or {}).get("entity_id") == entity]
    return vals[-1] if vals else None

def temp(v, **a):
    return FakeState(str(v), unit="°C", attributes={"device_class": "temperature", **a})

def target(c, now=T0, **kw):
    return pa._flow_target(inp(c, **kw), "space", now)

def plan(kw):
    p = _pa_result("ssss")
    p.power_schedule = [kw] * 4
    p.solve_band = {"planned_min_kw": 0.5, "planned_max_kw": 3.0}
    return p

def flowc(cfg=None, kw=3.0, unit="flow", inlet=30.0, states=None):
    s = {"sensor.ret": temp(inlet)}
    s.update(states or {})
    c = coord(unit=unit, cfg={"heat_pump_return_temp_entity": "sensor.ret", **(cfg or {})}, states=s)
    c._optimization_result = plan(kw)
    return c


# ---------------- entities page ----------------
def c_entities_writes():
    r = rows("entities", {"heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.w"})
    written = [k for k in r if k in ("heat_pump_switch_entity", "space_setpoint_entity")]
    others = [k for k in r if k in cf._WRITTEN_ENTITY_KEYS and k != "space_setpoint_entity"]
    return len(written) == 2 and not others

def c_clear():
    cleaned = cf._clear_absent({}, "entities", {"indoor_temp_entity": "sensor.x"})
    return cleaned["indoor_temp_entity"] is None and cleaned["heat_pump_switch_entity"] is None

def c_required():
    req = [k for k, r in rows("entities", ALL).items() if r.required]
    flow = NS(hass=FakeHass())
    e = lambda s: run(cf.HeatPumpOptimizerOptionsFlow._entities_errors(flow, s, {}))
    return (req == ["weather_entity"] and "tibber_token" in e({"price_source": "tibber"})
            and "price_entity" in e({"price_source": "entity"})
            and not e({"price_source": "entity", "price_entity": "sensor.p"}))

def c_optional():
    return [k for k, r in rows("entities", ALL).items() if r.required] == ["weather_entity"] and not any(
        r.required for p in ("entities_metering", "entities_pump") for r in rows(p, ALL).values())

def c_after_save():
    src = inspect.getsource(cf.HeatPumpOptimizerOptionsFlow._save_or_menu)
    return "async_update_entry" in src and "CONF_AFTER_SAVE" in src and "AFTER_SAVE_CLOSE" in src

def price(vat, sur):
    st = FakeState("1.0", attributes={"raw_today": [{"start": "2026-01-10T00:00:00+00:00",
                   "end": "2026-01-10T01:00:00+00:00", "value": 2.0}], "unit_of_measurement": "SEK/kWh"})
    r = price_model.prices_from_entity_state(st, vat, sur)
    return r[0]["total"]

def c_surcharge():
    return abs(price(1.25, 0.5) - (2.0 * 1.25 + 0.5)) < 1e-9

def c_vat1():
    return abs(price(1.0, const.DEFAULT_PRICE_SURCHARGE) - 2.0) < 1e-9


# ---------------- space set-point ----------------
def c_sp_domains():
    return domains("entities", "space_setpoint_entity")[0] == ["number", "input_number", "climate"]

def c_indoor_writes_restores():
    c = coord(duties="s---", flow=False)
    c.hass.states.get("number.water_set").attributes = {"min": 5, "max": 63}
    c.device("number.water_set", "19")
    _pa_run(c, 1)
    wrote = last(c)
    c.device("number.water_set", "21")
    _pa_turn_off(c)
    return wrote == 21.0 and last(c) == 19.0

def c_off_observe_read_only():
    out = []
    for d in ("off", "observe"):
        c = coord(duty=d)
        _pa_run(c, 1)
        out.append(not c.hass.services.calls)
    h = FakeHass({"number.w": FakeState("unavailable")})
    setpoint_check._space(h, {"space_setpoint_entity": "number.w"})
    reg = getattr(h, "issues", [])
    return all(out) and any(k[1] == setpoint_check.ISSUE_SPACE for k in reg)

def c_indoor_room():
    c = coord(flow=False)
    c.hass.states.get("number.water_set").attributes = {"min": 5, "max": 63}
    return pa._space_target(c.arbiter_inputs(), c._optimization_result, T0, "space", boosted=False) == 21.0

def c_flow_water():
    return target(flowc(kw=3.0)) == 55.0

def c_return_terms():
    f, r = flowc(unit="flow"), flowc(unit="return")
    def hold(c):
        c._thermal_model = NS(params=NS(min_electrical_power=0.4), curve_flow_temp=lambda _o: None)
        return pa._flow_target(inp(c), None, T0)
    def curve(c):
        c._thermal_model = NS(params=NS(), curve_flow_temp=lambda _o: 45.0)
        return pa._flow_target(inp(c), None, T0)
    return (pa._gate_floor_c(f._config) == 25 and pa._gate_floor_c(r._config) == 20
            and (hold(f), hold(r)) == (35.0, 30.0) and (curve(f), curve(r)) == (45.0, 40.0)
            and target(r) == 55.0)

def c_unit_no_infer():
    default = cf._field_marker(opts("entities", "space_setpoint_unit"), {"space_setpoint_entity": "number.pump_flow"}, FakeHass())
    pref = modbus_prefill.infer({"r4109": ("sensor.x", "0", 1.0)}, {})
    return default.default() == "indoor" and pref.get("space_setpoint_unit") == "flow"

def c_control_writes_kind():
    a = coord(flow=False); a.hass.states.get("number.water_set").attributes = {"min": 5, "max": 63}
    _pa_run(a, 1)
    b = flowc(kw=3.0); _pa_run(b, 1)
    r = flowc(kw=3.0, unit="return"); _pa_run(r, 1)
    return last(a) == 21.0 and last(b) == 55.0 and last(r) == 55.0


# ---------------- flow lift / ceiling ----------------
def c_min_lift():
    keys = [const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, const.CONF_BUFFER_TANK_TEMP_ENTITY,
            const.CONF_FLOOR_RETURN_TEMP_ENTITY, const.CONF_VALVE_OUTLET_TEMP_ENTITY]
    ok = list(flow_anchor.FLOW_INLET_KEYS) == keys
    for unit, want_valve in (("flow", True), ("return", False)):
        c = flowc(unit=unit, kw=0.5)
        ok = ok and target(c) == 35.0
        v = coord(unit=unit, cfg={"valve_outlet_temp_entity": "sensor.v"}, states={"sensor.v": temp(33)})
        ok = ok and (pa._flow_inlet_c(v.arbiter_inputs()) == 33.0) is want_valve
    return ok

def c_ceiling():
    vals = [target(flowc(cfg={"flow_heat_c": 45.0}, kw=k)) for k in (0.5, 1.5, 3.0, 5.0)]
    return vals[2] == 45.0 and max(vals) == 45.0

def c_below30():
    return rng("flow_heat_c")[0] == 30 and pa._gate_floor_c(flowc()._config) == 25 \
        and pa._gate_floor_c(flowc(unit="return")._config) == 20

def c_boost_max():
    def t(cfg, hi, k):
        c = flowc(cfg=cfg, kw=k)
        c.hass.states.get("number.water_set").attributes = {"min": 25, "max": hi}
        return pa._flow_target(inp(c), "space", T0, boosted=True)
    return (t({}, 63, 0.5) == 63 and t({}, 70, 0.0) == 70 and t({"flow_heat_c": 40.0}, 63, 0.5) == 40
            and rng("flow_heat_c")[1] == 70 and t({}, 80, 0.5) != 80)


# ---------------- frost ----------------
def fr(cfg=None, out=-5.0, state="on"):
    h = FakeHass({"switch.hp": FakeState(state)})
    conf = {"heat_pump_switch_entity": "switch.hp", **(cfg or {})}
    held = ArbiterState()
    i = pa.ArbiterInputs(hass=h, config=conf, mode="auto", plan=None, plan_stale=False, entry_released=False,
        state=NS(), thermal=NS(params=NS()), params=NS(), action={}, measured_power_kw=None, disinfecting=False, outdoor_c=out)
    return held, i

def c_frost_default():
    held, i = fr()
    n, j = fr({"heat_pump_switch_entity": ""})
    return const.DEFAULT_FROST_HOLD is True and frost_hold._active(held, i) and not frost_hold._active(n, j)

def c_frost_latch():
    ok = True
    for out, st, want in ((-5.0, "on", None), (-5.0, "off", True), (None, "on", None), (2.0, "on", False)):
        held, i = fr(out=out, state=st)
        ok = ok and frost_hold.gate(held, lambda: i, False) is want
    held, i = fr(out=-5.0); frost_hold._active(held, i)
    seq = []
    for o in (2.5, 2.99, 3.0):
        seq.append(frost_hold._active(held, replace(i, outdoor_c=o)))
    nosensor = frost_hold.outdoor_reading(None, lambda: 7.5, {})
    stale = frost_hold.outdoor_reading(None, lambda: 7.5, {"outdoor_temp_entity": "sensor.o"})
    return ok and seq == [True, True, False] and nosensor == 7.5 and stale is None

def c_frost_control():
    c = coord(cfg={"heat_pump_switch_entity": "switch.hp"}, states={"switch.hp": "on"})
    i = c.arbiter_inputs()
    hold = pa.desired(c, i, "space", T0, frost=True).space_setpoint
    held = ArbiterState(); held.frost_holding = True
    frost_hold._note_run(held, replace(i, measured_power_kw=None), T0)
    nometer = frost_hold._record(held).ran_until
    h2 = ArbiterState(); h2.frost_holding = True
    frost_hold._note_run(h2, replace(i, measured_power_kw=0.0, thermal=NS(params=NS(min_electrical_power=0.6))), T0)
    return hold == 25.0 and nometer is not None and frost_hold._record(h2).ran_until is None

def c_frost_optout():
    held, i = fr({"frost_hold": False})
    return frost_hold.gate(held, lambda: i, False) is False

def c_frost_below():
    held, i = fr(out=1.9); h2, j = fr(out=2.0)
    return const.DEFAULT_FROST_HOLD_BELOW_C == 2.0 and frost_hold._active(held, i) and not frost_hold._active(h2, j)


# ---------------- power feedback ----------------
FB = {"space_setpoint_power_feedback": True, "heat_pump_power_entity": "sensor.p"}
BOOSTS = NS(active=lambda *_a: False)

def fbc(cfg=None, unit="flow", kw=1.5, **kw2):
    return flowc(cfg={**FB, **(cfg or {})}, unit=unit, kw=kw, **kw2)

def c_fb_default():
    return const.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK is True

def c_fb_conditions():
    on = lambda c: pa._feedback_on(c.arbiter_inputs(), "space", T0, BOOSTS)
    c = fbc(); r = fbc(unit="return")
    nop = flowc(cfg={"space_setpoint_power_feedback": True})
    ind = coord(flow=False); 
    obs = fbc(cfg={"pump_duty_mode": "observe"}); _pa_run(obs, 1)
    offc = fbc(cfg={"space_setpoint_power_feedback": False})
    return on(c) and on(r) and not on(nop) and not on(offc) and not obs.hass.services.calls \
        and "_flow_unit(inp.config) and not frost" in inspect.getsource(pa.desired)

def fb_run(power, minutes, base=40.0, inlet=30.0):
    c = fbc(); held = ArbiterState(); out = []
    for m in minutes:
        i = inp(c, measured_power_kw=power)
        out.append(pa._feedback(held, i, T0 + timedelta(minutes=m), base, True))
    return out

def c_fb_nudge():
    ms = list(range(0, 12))
    over, under, inside = fb_run(2.5, ms), fb_run(0.8, ms), fb_run(1.6, ms)
    return (over[:5] == [40.0] * 5 and over[-1] < 40.0 and under[-1] > 40.0 and abs(inside[-1] - 40.0) < 1e-9
            and pa.FEEDBACK_START_HOLD == timedelta(minutes=5) and pa.FEEDBACK_DEADBAND_SHARE == 0.1)

def c_fb_off():
    got = [target(flowc(cfg={"space_setpoint_power_feedback": False, "heat_pump_power_entity": "sensor.p"}, kw=k)) for k in (0.5, 1.5, 3.0)]
    return all(g == 35.0 for g in got)  # "inlet plus the lift" at every level

def c_fb_low_limit():
    c = fbc(cfg={"space_setpoint_low_limit_entity": "sensor.lo"}, kw=0.6, states={"sensor.lo": temp(45)})
    held = ArbiterState()
    base = pa._flow_target(c.arbiter_inputs(), "space", T0)
    out = pa._feedback(held, inp(c, measured_power_kw=0.6), T0, base, True)
    _pa_run(c, 1)
    return out >= 45.0 and last(c) >= 45.0

def c_low_only_by_loop():
    c = coord(cfg={"space_setpoint_power_feedback": False, "space_setpoint_low_limit_entity": "sensor.lo"},
              states={"sensor.lo": temp(40)})
    hold = pa._hold_floor_c(c.arbiter_inputs())
    return hold == 25.0  # option off: the low sensor must change nothing

def hl(extra=None, sensor=40, kw=3.0, boosted=False, duty="space"):
    cfg = {**(extra or {})}
    st = {}
    if sensor is not None:
        cfg["space_setpoint_high_limit_entity"] = "sensor.hi"; st["sensor.hi"] = temp(sensor)
    c = flowc(cfg=cfg, kw=kw, states=st)
    return pa._flow_target(inp(c), duty, T0, boosted=boosted)

def c_high_sensor():
    c = fbc(cfg={"space_setpoint_high_limit_entity": "sensor.hi"}, states={"sensor.hi": temp(40)})
    held = ArbiterState(); hi = 0
    for m in range(0, 40):
        hi = max(hi, pa._feedback(held, inp(c, measured_power_kw=0.8), T0 + timedelta(minutes=m), 39.0, True))
    return hl() == 40 and hl(boosted=True, kw=0.5) == 40 and hi <= 40

def c_both_limits():
    return hl({"space_setpoint_high_limit_c": 35.0}) == 35 and hl({"space_setpoint_high_limit_c": 45.0}) == 40 \
        and hl(sensor=None) == 55.0

def c_manual_high():
    return hl({"space_setpoint_high_limit_c": 45.0}, sensor=None) == 45 and \
        hl({"space_setpoint_high_limit_c": 45.0}, sensor=None, boosted=True) == 45

def c_manual_empty():
    c = flowc(kw=0.5)
    return pa._flow_target(inp(c), "space", T0, boosted=True) == 63


# ---------------- metering ----------------
def c_metering_page():
    r = rows("entities_metering", ALL)
    return all(k in r for k in ("heat_pump_power_entity", "solar_radiation_entity", "compressor_freq_entity"))

def c_energy_cls():
    return domains("entities_metering", "heat_pump_energy_entity")[1] == "energy" \
        or "energy" in str(opts("entities_metering", "heat_pump_energy_entity").widget.config)

def span(heat=4.0, elec=1.6, hours=1.0, dhw_seen=False, dhw=None, shares=(1.0, 0.0), quantum=0.001):
    e = heat_energy.SpanEnergy(T0, T0 + timedelta(hours=hours), hours, heat, elec, quantum, dhw, dhw_seen)
    ev = heat_energy.SpanEvidence(e, None, None, T0, {}, (1.5, 0.0), heat_energy.attribution(shares, (1.0, 0.0)))
    return heat_energy.span_heat(ev, 3.0)

def c_counter_pair():
    s = span()
    return abs(s.heat_kw - 4.0) < 1e-9 and abs(s.elec_kw - 1.6) < 1e-9

def c_energy_alone():
    m = heat_energy.HeatEnergyMeter()
    cap = tm.probe_install({"heat_pump_energy_entity": "sensor.e"})
    src = inspect.getsource(heat_energy.HeatEnergyMeter.observe_counters)
    return cap.electric_counter and not cap.measured_power and not cap.measured_heat and not cap.reads_cop \
        and m.cycle_elec_kwh(None) is None and "configured" in src

def c_heat_precedence():
    h = FakeHass({"sensor.t": FakeState("5", unit="kW")})
    r = inputs.InputReader(h, {"heat_pump_thermal_power_entity": "sensor.t"})
    cfg = {"heat_pump_heat_energy_entity": "sensor.h", "heat_pump_thermal_power_entity": "sensor.t",
           "flow_meter_entity": "sensor.f", "heat_pump_supply_temp_entity": "sensor.s", "heat_pump_return_temp_entity": "sensor.r"}
    import heatpump_optimizer.coordinator as co
    close = heat_energy.close_after_h(0.5, co.HOUSE_LOSS_SAMPLE_BOUNDS_H)
    return flow_meter.read_heat_output_kw(r, cfg) is None and not tm.probe_install(cfg).flow_heat and 0.9 <= close <= 1.6

def c_heat_cop_measured():
    cap = tm.probe_install({"heat_pump_heat_energy_entity": "sensor.h", "heat_pump_energy_entity": "sensor.e"})
    src = inspect.getsource(__import__("heatpump_optimizer.coordinator", fromlist=["x"])._async_learn_heat_span)
    return cap.cop_measured(False) and "_async_learn_house_heat_loss" in src and "space_kw" in src

def c_heat_split():
    # no operating-mode entity, but the actual-duty role reads: is the hour still not split?
    m = heat_energy.HeatEnergyMeter()
    for k in range(5):
        m.observe_mode(T0 + timedelta(minutes=15 * k), "HEATDHW", True, T0, "space" if k < 3 else "dhw",
                       T0 if k < 3 else T0 + timedelta(minutes=30))
    shares = m.dwell.shares(T0, T0 + timedelta(hours=1))
    s = span(heat=4.0, shares=shares, dhw_seen=False, dhw=1.0)
    return s.space_kw is None  # claim: combined mode / no mode entity -> not read as space heating

def c_power_slot():
    return "power" in str(opts("entities_metering", "heat_pump_power_entity").widget.config)

def c_no_power_commanded():
    c = hp_coord({}, power=None)
    c._current_action = {"power": 2.0, "dhw_power": 0.0}
    c._measured_power = None
    return c._interval_space_power() == 2.0

def c_power_cop_measurable():
    cap = tm.probe_install({"heat_pump_power_entity": "sensor.p"})
    state = accuracy.cop_observability(electric=cap.cop_electric(), measured_heat=cap.measured_heat, estimated=cap.cop_estimated)
    return state != accuracy.COP_NOT_MEASURABLE

def pw(unit, v):
    h = FakeHass({"sensor.p": FakeState(v, unit=unit)})
    return inputs.InputReader(h, {"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.p"})

def c_w_kw():
    return pw("W", "1500").read_power_kw("heat_pump_power_entity").value == 1.5 and pw("kW", "1.5").read_power_kw("heat_pump_power_entity").value == 1.5

def c_thermal_w_kw():
    return pw("W", "1500").read_power_kw("heat_pump_thermal_power_entity").value == 1.5 and pw("kW", "1.5").read_power_kw("heat_pump_thermal_power_entity").value == 1.5

def c_thermal_cop():
    cap = tm.probe_install({"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.t"})
    src = inspect.getsource(Coord._fold_cop_evidence)
    return cap.cop_measured(False) and cap.measured_heat and "_fold_capacity_envelope(float(observed_cop), heat_kw)" in src

def c_thermal_over_flow():
    cfg = {"heat_pump_thermal_power_entity": "sensor.p", "flow_meter_entity": "sensor.f",
           "heat_pump_supply_temp_entity": "sensor.s", "heat_pump_return_temp_entity": "sensor.r"}
    got = flow_meter.read_heat_output_kw(pw("kW", "6"), cfg, (40.0, 30.0))
    return got == 6.0 and not tm.probe_install(cfg).flow_heat

def c_src_options():
    return list(cf._METER_SOURCES) == ["auto", "meter", "estimate"]

def c_learn_both_measured_only():
    est = tm.probe_install({"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.t", "heat_pump_power_source": "estimate"})
    ok = tm.probe_install({"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.t"})
    return est.cop_sample(4.0, False) is False and not est.cop_measured(False) and ok.cop_sample(4.0, False) is True

def c_auto_estimat():
    return tm._estimated("auto", "sensor.hp_Estimated_power") and not tm._estimated("auto", "sensor.hp_power") \
        and const.DEFAULT_METER_SOURCE == "auto"

def c_thermal_estimate():
    cap = tm.probe_install({"heat_pump_power_entity": "sensor.p", "heat_pump_thermal_power_entity": "sensor.estimated_heating_output"})
    return cap.cop_estimated and cap.cop_sample(4.0, False) is False

def c_sees_order():
    a = tm.probe_install({"heat_pump_heat_energy_entity": "a", "heat_pump_thermal_power_entity": "b", "flow_meter_entity": "f",
                          "heat_pump_supply_temp_entity": "s", "heat_pump_return_temp_entity": "r", "heat_meter_sees_dhw": True})
    b = tm.probe_install({"heat_pump_thermal_power_entity": "b", "flow_meter_entity": "f", "heat_pump_supply_temp_entity": "s",
                          "heat_pump_return_temp_entity": "r"})
    c = tm.probe_install({"flow_meter_entity": "f", "heat_pump_supply_temp_entity": "s", "heat_pump_return_temp_entity": "r"})
    return a.heat_counter and a.heat_sees_dhw and not b.flow_heat and b.measured_heat and c.flow_heat

def c_off_no_dhw_cop():
    cfg = {"heat_pump_power_entity": "p", "heat_pump_thermal_power_entity": "t"}
    return const.DEFAULT_HEAT_METER_SEES_DHW is False and not tm.probe_install(cfg).cop_measured(True) \
        and tm.probe_install({**cfg, "heat_meter_sees_dhw": True}).cop_measured(True)

def c_cop_domain():
    return "sensor" in str(domains("entities_metering", "heat_pump_cop_entity")[0])

def c_cop_only():
    cap = tm.probe_install({"heat_pump_cop_entity": "sensor.c", "heat_pump_thermal_power_entity": "t", "heat_pump_power_entity": "p"})
    h = FakeHass({"sensor.c": FakeState("0.4")})
    rd = lambda v: flow_meter.read_cop(inputs.InputReader(FakeHass({"sensor.c": FakeState(v)}), {"heat_pump_cop_entity": "sensor.c"}), {"heat_pump_cop_entity": "sensor.c"})
    src = inspect.getsource(Coord._fold_cop_evidence)
    return cap.cop_sensor and "observed_cop if install.cop_sensor else heat_kw" in src and rd("0.4") is None \
        and rd("10.1") is None and rd("0.5") == 0.5 and rd("10") == 10.0

def c_cop_needs():
    f = lambda extra: flow_meter.cop_entity_needs_power({"heat_pump_cop_entity": "sensor.c", **extra}, {})
    return bool(f({})) and not f({"heat_pump_power_entity": "p"}) and not f({"heat_pump_heat_energy_entity": "h"})

def c_cop_source():
    return "heat_pump_cop_source" in rows("entities_metering", ALL) and c_src_options()

def c_cop_est():
    cap = tm.probe_install({"heat_pump_cop_entity": "sensor.estimated_cop", "heat_pump_power_entity": "p"})
    return cap.cop_estimated and not cap.cop_measured(False) and cap.cop_sample(4.0, False) is False

def c_cop_follows():
    a = tm.probe_install({"heat_pump_cop_entity": "c", "heat_meter_sees_dhw": True})
    b = tm.probe_install({"heat_pump_cop_entity": "c"})
    return a.cop_sees_dhw and not b.cop_sees_dhw

def c_house_slot():
    return "power" in str(opts("entities_metering", "house_power_entity").widget.config)

def c_house_peak():
    src = inspect.getsource(Coord)
    return "ctx._config.house_power_entity or ctx._config.heat_pump_power_entity" in src


# ---------------- compressor ----------------
class Ent(FakeState):
    pass

def num(v, mn=None, mx=None):
    a = {}
    if mn is not None: a["min"] = mn
    if mx is not None: a["max"] = mx
    return FakeState(v, attributes=a)

def c_freq_observe_until():
    return const.DEFAULT_FREQ_CONTROL_MODE == "observe" and tm.probe_install(
        {"compressor_freq_entity": "number.f"}).writes == frozenset() and freq_control.FrequencyMap().recommend(2.0, 20, 90) is None

def c_freq_echo():
    echo = freq_control.resolve_reading("number.f", None, {"number.f": num("50", 20, 90)}.get, 20, 90)[0]
    w = freq_control.FrequencyWatchdog(); w.note_command(50.0)
    return echo == 50.0 and not any(w.note_report(echo) for _ in range(6))

def c_freq_sensor_alone():
    r = freq_control.resolve_reading(None, "sensor.f", {"sensor.f": num("40")}.get, 20, 90)
    flow = NS()
    e = run(cf.HeatPumpOptimizerOptionsFlow._metering_errors(flow, {"freq_control_mode": "control"}, {}))
    return r == (40.0, 20.0, 90.0, "sensor") and e == {"freq_control_mode": "freq_control_needs_number"}

def c_flow_units():
    u = set(const.FLOW_UNIT_TO_KG_S)
    n = flow_meter.needs_probes({"flow_meter_entity": "sensor.f"}, {})
    return {"L/min", "L/s", "m³/h", "kg/s"} <= u and bool(n)

def c_flow_dhw_side():
    return flow_meter.metered_run(True, flow_meter.DHW, False) == flow_meter.RUN_UNSEEN \
        and flow_meter.metered_run(True, flow_meter.DHW, True) == flow_meter.RUN_METERED \
        and "omfattar varmvatten" in SV["options"]["step"]["entities_metering"]["sections"]["meters"]["data"]["heat_meter_sees_dhw"]

def c_flow_rank():
    return c_thermal_over_flow() and c_heat_precedence() and tm.probe_install(
        {"flow_meter_entity": "f", "heat_pump_supply_temp_entity": "s", "heat_pump_return_temp_entity": "r",
         "heat_pump_power_entity": "p", "compressor_freq_entity": "n"}).flow_heat

def house(cfg=None, **kw):
    h = FakeHass({"sensor.f": FakeState("10", unit="L/min"), "sensor.s": temp(35), "sensor.r": temp(30)})
    c = {"house_flow_meter_entity": "sensor.f", "house_supply_temp_entity": "sensor.s", "house_return_temp_entity": "sensor.r", **(cfg or {})}
    return flow_meter.read_house_heat_kw(inputs.InputReader(h, c), c)

def c_house_replay():
    import heatpump_optimizer.coordinator as co
    src = inspect.getsource(co._replay_fabric)
    return (house() or 0) > 0 and "coord._flow_bias.house_heat_kw" in inspect.getsource(co) and "_replay_interval" in src and \
        "metered_step(self, house_heat_kw" in inspect.getsource(tm)

def c_house_needs():
    e = flow_meter.house_meter_refusal({"house_flow_meter_entity": "sensor.f", "house_supply_temp_entity": "sensor.s"}, {})
    return e == {"base": "house_flow_meter_needs_probes"} and house({"house_return_temp_entity": ""}) is None

def c_house_prefill():
    s = flow_meter.house_probe_suggestions({"heat_pump_supply_temp_entity": "sensor.a", "heat_pump_return_temp_entity": "sensor.b"})
    dropped = flow_meter.house_meter_page({"house_supply_temp_entity": "sensor.a"}, {})
    kept = flow_meter.house_meter_page({"house_supply_temp_entity": "sensor.a", "house_flow_meter_entity": "sensor.f"}, {})
    return s["house_supply_temp_entity"] == "sensor.a" and "house_supply_temp_entity" not in dropped and "house_supply_temp_entity" in kept

def c_observe_never():
    src = inspect.getsource(Coord._command_frequency)
    return "self._freq_mode() != FREQ_MODE_CONTROL" in src and const.DEFAULT_FREQ_CONTROL_MODE == "observe"

def c_control_rails():
    src = inspect.getsource(Coord._command_frequency)
    send = inspect.getsource(Coord)
    w = freq_control.FrequencyWatchdog(); w.note_command(50.0); w.note_report(50.0)
    trips = [w.note_report(70.0) for _ in range(3)]
    return (freq_control.FREQ_WRITE_MIN_INTERVAL_S == 300 and trips == [False, False, True] and "np.clip(target, hz_min, hz_max)" in src
            and '"number", "set_value"' in send and "self._freq_fallback = True" in send)

def c_control_needs_number():
    e = run(cf.HeatPumpOptimizerOptionsFlow._metering_errors(NS(), {"freq_control_mode": "control"}, {}))
    return "freq_control_mode" in e

def c_range_fallback():
    a = freq_control.resolve_reading(None, "s", {"s": num("40")}.get, 25, 80)[1:3]
    b = freq_control.resolve_reading("n", None, {"n": num("40")}.get, 25, 80)[1:3]
    return a == (25, 80) and b == (25, 80)

def c_map_range():
    m = freq_control.FrequencyMap()
    m.observe(24.0, 1.0, 20, 120); m.observe(115.0, 3.0, 20, 120)
    return sorted(m.buckets) == [0, 9] and freq_control.FREQ_DECILES == 10

def c_number_max_wins():
    return freq_control.resolve_reading("n", None, {"n": num("40", 15, 100)}.get, 25, 80)[1:3] == (15.0, 100.0)


# ---------------- pump page ----------------
def ret(no_cooling=True, mode="Cooling", domain="select", opt="auto", duty="off", fault=False, state_opts=_PA_TUYA):
    ent = f"{domain}.m"
    st = {ent: FakeState(mode, attributes={"options": list(state_opts)})}
    cfg = {"heat_pump_mode_entity": ent, "no_cooling_circuit": no_cooling, "pump_duty_mode": duty}
    if fault:
        cfg.update(heat_pump_fault_entity="binary_sensor.f")
        st["binary_sensor.f"] = FakeState("on", last_updated=datetime(2020, 1, 1, tzinfo=UTC))
    h = FakeHass(st)
    i = pa.ArbiterInputs(hass=h, config=cfg, mode=opt, plan=None, plan_stale=False, entry_released=False, state=NS(),
                         thermal=None, params=NS(), action={}, measured_power_kw=None, disinfecting=False)
    held = ArbiterState(); entry = FakeEntry(entry_id=f"r{id(h)}")
    async def go():
        a = await supply_hold.return_heating(entry, held, i, T0)
        b = await supply_hold.return_heating(entry, held, i, T0 + timedelta(minutes=2))
        c = await supply_hold.return_heating(entry, held, i, T0 + timedelta(minutes=5, seconds=1))
        return a, b, c
    out = run(go())
    return out, [d.get("option") for _x, _y, d in h.services.calls], h

def c_return():
    out, w, _ = ret()
    out2, w2, _ = ret(mode="Cooling + DHW")
    return out == (True, False, True) and w == ["Heating", "Heating"] and w2[0] == "Heating + DHW"

def c_return_blocked():
    return not ret(opt="off")[1] and not ret(fault=True)[1] and not ret(domain="sensor")[1]

def c_cooling_left():
    out, w, h = ret(no_cooling=False)
    cfg = {"heat_pump_mode_entity": "select.m"}
    h = FakeHass({"select.m": FakeState("Cooling", attributes={"options": list(_PA_TUYA)})})
    i = pa.ArbiterInputs(hass=h, config=cfg, mode="auto", plan=None, plan_stale=False, entry_released=False, state=NS(),
                         thermal=None, params=NS(), action={}, measured_power_kw=None, disinfecting=False)
    supply_hold.note_cooling(ArbiterState(), i, NS(mode=pump_mode.FULL_CAPABILITY), True)
    return not w and any("pump_mode_cooling" in k[1] for k in getattr(h, "issues", []))

def c_off_never():
    # Off duty control, "no cooling circuit" on, pump reads Cooling: is the mode still left alone?
    out, w, _ = ret(duty="off")
    return not w

def c_observe_never_writes():
    out, w, _ = ret(duty="observe")
    return not w

def c_ledger24():
    return log_steps() * 15 == 24 * 60 and "diagnostics_view" in dir(pa) and '"ledger"' in inspect.getsource(pa.diagnostics_view)

def c_switch_all_modes():
    ok = True
    for d in ("off", "observe", "control"):
        c = coord(duty=d, cfg={"heat_pump_switch_entity": "switch.hp"}, states={"switch.hp": "on"})
        run(pa.write_supply(c, "switch.hp", False, "plan"))
        ok = ok and any(s == "turn_off" for _d, s, _x in c.hass.services.calls)
    return ok

def c_duty_sentence():
    # hot water always first on a both step?
    learner = duty_switch.DutySwitchLearner()
    d = learner.directions[duty_switch.DIRECTIONS[0]]
    d.usable, d.k, d.kept_w, d.off_s = True, 10.0, 0.0, [600.0]
    rec = NS(learner=learner, loaded=True, order=None, leg=None, observed_keep=None,
             solve_before=0, solve_stopped=False, approach_min=0.0)
    res = _pa_result("bbbb")
    first = duty_switch.served_leg(rec, res, 0, "both", res.timestamps[0], EntryConfig.from_mapping(
        {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}), 15)
    return first == "dhw"

def c_single_lowered():
    # GCHV-style select (no single-duty options): is the hot water set-point lowered to 30?
    c = coord(options=_PA_MODBUS, mode_state="Heat + DHW")
    c.hass.states.get("number.dhw_set").attributes = {"min": 10, "max": 63}
    c._current_state = NS(outdoor_temperature=2.0, dhw_temperature=20.0)
    cold = pa.desired(c, c.arbiter_inputs(), "space", T0).dhw_setpoint
    return cold == 30.0

def c_lease():
    def go(out, mins, room):
        held = ArbiterState()
        st = NS(outdoor_temperature=out, room_temperature=room)
        i = NS(state=st, plan=_pa_result("d" * 12), room_c=lambda: room)
        pa._leased(i, held, "dhw", T0)
        return pa._leased(i, held, "dhw", T0 + timedelta(minutes=mins))
    return (go(2.0, 90, 19.0) == "dhw" and go(2.0, 91, 19.0) is None and go(-11.0, 31, 19.0) is None
            and go(-11.0, 30, 19.0) == "dhw" and go(2.0, 91, 22.0) == "dhw")

def c_silent():
    c = coord(cfg={"heat_pump_capacity_limited_entity": "switch.night", "quiet_silent_windows": "06:00-07:00",
                   "silent_mode_windows": "06:00-07:00"})
    i = c.arbiter_inputs()
    boost.held_for(c)
    a = pa._silent_target(c, i, T0); b = pa._silent_target(c, i, T0 + timedelta(hours=3))
    return a is True and b is False

def c_written_back():
    # a mode a person sets to Cooling by hand while the optimizer is active: written back?
    c = coord(duties="ssss")
    _pa_run(c, 0)
    c.device("select.pump_mode", "Cooling")
    c.hass.services.calls.clear()
    _pa_run(c, 1); _pa_run(c, 2)
    return any((d or {}).get("entity_id") == "select.pump_mode" for _a, _b, d in c.hass.services.calls)

def c_retry():
    c = coord(duties="ssssssssssss")
    _pa_run(c, 0)
    for m in (1, 2, 3):
        c.device("select.pump_mode", "DHW (Hot Water)")
        _pa_run(c, m)
    held = pa.state_for(c)
    warned = any(k[1] == pa.ISSUE_IGNORED for k in getattr(c.hass, "issues", []))
    due = held.retry.get("mode")
    return pa.RETRY_MINUTES == 5 and warned and due is not None

def rule(heat=0, dhw=0):
    return duty_legs.entry_rule(duty_legs.DEFAULT_RULE, EntryConfig.from_mapping(
        {"mode_leg_heat_min_minutes": heat, "mode_leg_dhw_min_minutes": dhw}), 0, False)

def c_heat_min():
    space, dhw = [0.0, 0.5, 0.0], [2.0, 2.0, 2.0]   # middle step: short heating between hot water
    off = duty_legs.plan_legs(space, dhw, None, rule(0, 0))
    on = duty_legs.plan_legs(space, [2.0, 1.0, 2.0], None, rule(10, 0))
    off2 = duty_legs.plan_legs(space, [2.0, 1.0, 2.0], None, rule(0, 0))
    return len(off2[1]) == 2 and on[1] == ((duty_legs.DHW_NAME if hasattr(duty_legs, "DHW_NAME") else "dhw", 15.0),)

def c_leg_zero():
    return rng("mode_leg_heat_min_minutes")[0] == 0 and duty_legs.plan_legs([0.0, 0.5, 0.0], [2.0, 1.0, 2.0], None, rule(0, 0))[1][0][0] == "dhw" \
        and len(duty_legs.plan_legs([0.0, 0.5, 0.0], [2.0, 1.0, 2.0], None, rule(0, 0))[1]) == 2

def c_dhw_min():
    base = duty_legs.plan_legs([1.5], [0.8], None, rule(0, 0))[0]
    lng = duty_legs.plan_legs([1.5], [0.8], None, rule(0, 10))[0]
    return base[0][0] == "dhw" and base[0][1] < 10 and lng[0][0] == "dhw" and lng[0][1] == 10.0

def c_hyst_units():
    r = lambda v, u: inputs.read_temperature_delta_k(FakeHass({"sensor.h": FakeState(v, unit=u)}), "sensor.h")
    d = domains("entities_pump", "space_hysteresis_entity")[0]
    return r("5", "K") == 5 and r("5", "°C") == 5 and abs(r("9", "°F") - 5) < 1e-9 and r("21", "K") is None and r("20", "K") == 20 and "sensor" in d and "number" in d

def c_lift_hyst():
    cfg = {"flow_min_lift_k": 5.0}
    return tm.start_flow_min_lift_k(cfg, 8.0) == 8.0 and tm.start_flow_min_lift_k(cfg, 2.0) == 5.0

def c_lift_empty():
    return tm.start_flow_min_lift_k({"flow_min_lift_k": 4.0}, None) == 4.0 and inputs.read_temperature_delta_k(
        FakeHass({"sensor.h": FakeState("unavailable")}), "sensor.h") is None

def c_dhw_plan_skip():
    import numpy as np
    from heatpump_optimizer import dhw_start
    plan_ = np.array([1.0, 1.0, 0.0])
    start = np.full(3, 45.0)
    cold = dhw_start.startable_steps(plan_, np.array([40.0, 46.0, 46.0]), start, False)
    warm = dhw_start.startable_steps(plan_, np.array([50.0, 50.0, 50.0]), start, False)
    under = dhw_start.startable_steps(plan_, np.array([50.0, 50.0, 50.0]), start, True)
    nl = duty_ledger._against_plan({"start_below": 45.0, "tank": 50.0}, "dhw", "idle", False)
    return bool(not warm[0] and cold[0] and under[1] and nl == "not-startable") and \
        "cycle_step" in inspect.getsource(dhw_start.dhw_start_temps)

def c_dhw_min_warn():
    h = FakeHass({"sensor.h": FakeState("10", unit="K")})
    params = NS(dhw_enabled=True, dhw_min_temp=45.0, dhw_setpoint=50.0)
    with contextlib.suppress(Exception):
        pass
    p = tm.ThermalParameters.from_config({"dhw_enabled": True, "dhw_min_temperature": 45.0, "dhw_setpoint": 50.0})
    setpoint_check._dhw_start(h, {"dhw_hysteresis_entity": "sensor.h"}, p)
    return any(k[1] == setpoint_check.ISSUE_DHW_START for k in getattr(h, "issues", []))

def c_dhw_hyst_zero():
    return tm.dhw_start_below_c(50, 0) is None and tm.dhw_start_below_c(50, None) is None

def c_fault_text():
    ok = const.FAULT_TEXT_ENTITIES_MAX == 4 and fault_log.code_text(["OK"]) is None
    return ok and fault_log.code_text(["E5, P3"]) == "E5, P3" and bool(
        run(cf._fault_text_errors(None, {"heat_pump_fault_text_entities": list("abcde")}, {})))

def c_fault_kept():
    log = fault_log.Log(0)
    for n in range(201):
        fault_log.note(log, 2 * n, "E1"); fault_log.note(log, 2 * n + 1, None)
    import heatpump_optimizer.diagnostics as dg
    return len(log.episodes) == 200 and '("fault_log"' in inspect.getsource(dg) and log.episodes[0][2] == "E1"

def c_fault_other():
    return all(fault_log.code_text([s]) is None for s in ("OK", "normal", "idle", "standby")) \
        and fault_log.code_text(["Heating pump 3"]) == "Heating pump 3"

def fault(minutes, value="on", cfg=None, off=False):
    st = FakeState(value, last_updated=T0)
    h = FakeHass({"binary_sensor.f": st})
    conf = {"heat_pump_fault_entity": "binary_sensor.f", **(cfg or {})}
    entry = FakeEntry(entry_id=f"f{id(h)}")
    fault_hold.holding(entry, h, conf, off=off, now=T0)
    return fault_hold.holding(entry, h, conf, off=off, now=T0 + timedelta(minutes=minutes)), h, entry

def c_fault_hold():
    on, h, entry = fault(10)
    issue = any(k[1] == "pump_fault_hold" for k in getattr(h, "issues", []))
    i = NS(hass=h, config={"heat_pump_fault_entity": "binary_sensor.f"}, mode="auto", entry_released=False)
    held = NS(supply_held=False)
    src = inspect.getsource(Coord._command_frequency) + inspect.getsource(__import__("heatpump_optimizer.heat_curve", fromlist=["x"]))
    cleared = not fault_hold.holding(entry, FakeHass({"binary_sensor.f": FakeState("off")}), i.config, off=False, now=T0 + timedelta(minutes=20))
    return const.DEFAULT_FAULT_HOLD and on and issue and "fault_hold.held" in src and "fault_hold.holding" in src and cleared

def c_fault_short():
    return not fault(9)[0]

def c_fault_warnings():
    return fault(11)[0] and not fault(11, cfg={"fault_hold": False})[0]

def hp_coord(extra, backup=None, limited=None, power="sensor.p"):
    data = {"tibber_token": "x", "weather_entity": "weather.home", **extra}
    if power: data["heat_pump_power_entity"] = power
    c = Coord(FakeHass(), FakeEntry(data=data))
    c._pump_signals = pump_signals.PumpSignals(electric_heat=pump_signals.PumpElectricHeat(backup_heater=backup, capacity_limited=limited))
    c._current_action = {"power": 2.0, "dhw_power": 0.0}
    c._measured_power = 2.0
    return c

def c_backup_cop():
    from heatpump_optimizer import coordinator as co
    return co._cop_fold_blocked(hp_coord({}, backup=True)) and not co._cop_fold_blocked(hp_coord({}, backup=False))

def c_backup_learning():
    base = hp_coord({}, backup=False)._interval_space_power()
    on = hp_coord({}, backup=True)._interval_space_power()
    return base == 2.0 and on is not None   # None = the house learner gets no interval

def c_only_flag():
    c = hp_coord({}, backup=True, power=None)
    p = c._ctx._thermal_params
    from heatpump_optimizer import coordinator as co
    return not co.immersion_over(None, p, 2.0) and co._cop_fold_blocked(c)

def c_limited_stops():
    from heatpump_optimizer import coordinator as co
    return co._cop_fold_blocked(hp_coord({}, limited=True))

def c_limited_keeps():
    return hp_coord({}, limited=True)._interval_space_power() == 2.0

def c_booster():
    src = inspect.getsource(Coord)
    r = lambda on, cnt: Coord._immersion_dhw_margin(NS(_ctx=NS(_config=NS(immersion_feedback_enabled=on)),
        _immersion_events=[(T0 - timedelta(days=1)).isoformat()] * cnt), T0) if hasattr(Coord, "_immersion_dhw_margin") else None
    from heatpump_optimizer import coordinator as co
    return ("dhw_booster_started:" in src and r(True, 3) == 2.0 and r(False, 3) == 0.0 and r(True, 1) == 0.0
            and co._cop_fold_blocked(NS(_immersion_active=False, _pump_signals=pump_signals.PumpSignals(
                electric_heat=pump_signals.PumpElectricHeat(dhw_booster=True)))))

def c_duty_words():
    s = pump_mode.served_duty
    return (s("heating"), s("hot_water"), s("defrost"), s("no_request")) == ("space", "dhw", "defrost", "idle")

def c_duty_keep():
    r = NS(leg=None, observed_keep=None)
    rl = rule(10, 10)
    legs = ((("space", 15.0),),) * 3
    start = T0
    a = duty_switch._kept_leg(r, "space", T0 + timedelta(minutes=2), rl, legs, start, ("dhw", T0))
    b = duty_switch._kept_leg(r, "space", T0 + timedelta(minutes=11), rl, legs, start, ("dhw", T0))
    c_ = duty_switch._kept_leg(r, "space", T0 + timedelta(minutes=2), rl, legs, start, ("space", T0))
    return a == "dhw" and b == "space" and c_ == "space"

def c_supply_slot():
    return "temperature" in str(opts("entities_pump", "heat_pump_supply_temp_entity").widget.config)

def c_bias_learn():
    b = flow_lift.FlowCurveBias()
    for _ in range(100):
        b.observe(40.0, 35.0)
    return b.bias_k > 0

def c_bias_recorded():
    p = tm.ThermalParameters.from_config({})
    m0 = tm.ThermalModel(replace(p, flow_curve_bias=0.0)); m1 = tm.ThermalModel(replace(p, flow_curve_bias=8.0))
    return not p.flow_curve_cop and m0.compute_cop(-5.0) == m1.compute_cop(-5.0)

def c_bias_gate():
    p = tm.ThermalParameters.from_config({})
    on = lambda bias: tm.ThermalModel(replace(p, flow_curve_cop=True, flow_curve_bias=bias)).compute_cop(-15.0)
    label = SV["options"]["step"]["building"]["sections"]["valve"]["data"]["flow_curve_cop_enabled"]
    return c_bias_recorded() and on(0.0) != on(15.0) and label == "Prissätt framledningstemperaturens lyft (ingen shuntventil)"


# ---------------- modbus prefill ----------------
def snap(extra=None):
    st = {"sensor.hp_gchv_r404": "500", "sensor.hp_gchv_r405": "650", "sensor.hp_gchv_r406": "450",
          "sensor.hp_gchv_r711": "1", "sensor.hp_gchv_r712": "1536", "sensor.hp_gchv_r713": "2048",
          "sensor.hp_gchv_r714": "128", "sensor.hp_gchv_r518": "5632", "sensor.hp_gchv_r519": "1536",
          "sensor.hp_gchv_r4109": "0", "sensor.hp_unit_capacity": "12",
          "sensor.hp_outdoor_air_temperature": "3", "sensor.hp_dhw_tank_temperature": "45",
          "sensor.hp_leaving_water_temperature_t1": "35", "sensor.hp_entering_water_temperature_tw_in": "30",
          "binary_sensor.hp_night_mode_frequency_reduction_active": "off", **(extra or {})}
    h = FakeHass({k: FakeState(v) for k, v in st.items()})
    return modbus_prefill.snapshot(h.states.get, modbus_prefill.candidates("hp"))

def c_reads_mapped():
    from heatpump_optimizer import name_match
    return set(device_prefill._SOURCES) and "tuya_heat_pump" in device_prefill._SOURCES and \
        "name_match.matches" in inspect.getsource(device_prefill.resolve_with_fallback)

def c_suggests():
    s = modbus_prefill.infer(snap(), {})
    need = {"dhw_setpoint", "dhw_legionella_temperature", "dhw_min_temperature", "dhw_windows", "dhw_legionella_interval_days",
            "silent_mode_windows", "heat_pump_max_power", "space_setpoint_unit", "outdoor_temp_entity", "dhw_temp_entity"}
    kept = {"a": 1, "b": "", "c": None}
    src = inspect.getsource(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    return need <= set(s) and s["heat_pump_max_power"] == round(12 / const.DEFAULT_HEAT_PUMP_COP_NOMINAL, 1) \
        and 'value not in (None, "")' in src

def c_device_wins():
    src = inspect.getsource(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    return src.index("if device_id:") < src.index("modbus_prefill.candidates(prefix)") and "_device_records" in src

def c_empty_prefix():
    src = inspect.getsource(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    return "DEFAULT_MODBUS_PREFILL_PREFIX" in src and "modbus_prefill.candidates(prefix)" in src

def c_prefix_form():
    return modbus_prefill.candidates("hp")["outdoor_temp_entity"].entity_ids[0] == "sensor.hp_outdoor_air_temperature"

def c_prefix_saved():
    src = inspect.getsource(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    return "self._prefill = (prefix if snap else None" in src and "if matched_prefix is not None:" in src

def slot(key, ent):
    def f():
        s = snap()
        return modbus_prefill.infer(s, {}).get(key) == ent and key not in modbus_prefill.infer(s, {key: "sensor.other"})
    return f

def c_offer():
    e = FakeEntry(); e.options = {"prefill_offer": True}
    h = FakeHass(); h.config_entries.async_entries = lambda *_a: [e]
    tabled = NS(roles={"x": 1}, source={"x": "tuya_heat_pump"})
    return cf._prefill_offer_stored(h) and prefill_offer.qualifies(tabled)

def c_offer_off():
    h = FakeHass(); h.config_entries.async_entries = lambda *_a: [FakeEntry()]
    return const.DEFAULT_PREFILL_OFFER is False and not cf._prefill_offer_stored(h) \
        and "entry.options.get(CONF_PREFILL_OFFER" in inspect.getsource(cf._prefill_offer_stored)


def K(f, note):
    return (f, note)

CHECKS = {
 "12f3d61fb1": K(c_entities_writes, "_page_rows('entities'): switch + space set-point are the only written entity slots"),
 "6fa414297e": K(c_clear, "config_flow._clear_absent stores None for emptied pickers"),
 "7deafbae39": K(c_required, "only weather_entity required; _entities_errors demands token or price entity"),
 "804dbe9c64": K(c_optional, "no other required row on the three entity pages (optionality only)"),
 "d92fd15dea": K(c_after_save, "SRC: _save_or_menu async_update_entry; after_save chooses menu/close"),
 "1d6958453e": K(c_surcharge, "price_model.prices_from_entity_state: 2.0*1.25+0.5"),
 "2f7ac9f815": K(c_surcharge, "value*vat+surcharge"),
 "c35cd98ccb": K(c_vat1, "vat 1.0 with default surcharge 0 leaves 2.0"),
 "f31a531871": K(c_sp_domains, "selector domains number/input_number/climate"),
 "ba9cb03860": K(c_indoor_writes_restores, "pump_arbiter.apply writes 21.0; Off restores the 19 read before"),
 "0174871d15": K(c_off_observe_read_only, "off/observe: no service calls; setpoint_check raises on unreadable"),
 "10767fd944": K(c_indoor_room, "_space_target indoor writes planned room 21.0"),
 "0cb2d0f462": K(c_flow_water, "_flow_target writes water temperature 55 at full level"),
 "1b6029888f": K(c_return_terms, "gate 25->20, hold 35->30, curve 45->40, heating ceiling unmoved"),
 "b15576d523": K(c_indoor_room, "indoor unit writes the ~21 C room target to the entity (conditional rationale)"),
 "125e83aa49": K(c_unit_no_infer, "default stays indoor; modbus_prefill.infer r4109=0 suggests flow"),
 "37f5a4695e": K(c_control_writes_kind, "apply writes room 21 (indoor) / water 55 (flow, return)"),
 "093323e6cd": K(c_min_lift, "FLOW_INLET_KEYS order, return skips valve outlet, min level = 30+5 (gate+lift if inlet below gate)"),
 "9f29cad95b": K(c_ceiling, "_flow_target: ceiling 45 written at top, never exceeded in plan"),
 "8c09ab99cf": K(c_below30, "flow_heat_c min 30; gate 25 flow / 20 return"),
 "4fc5ac7f46": K(c_boost_max, "_boost_ceiling_c: entity max 63/70 written; ceiling!=55 caps; max 80 not used"),
 "35325745d8": K(c_frost_default, "DEFAULT_FROST_HOLD True; inactive with no switch"),
 "a6920690e7": K(c_frost_latch, "frost_hold.gate/outdoor_reading; clears at below+1 K"),
 "e5c14cc81a": K(c_frost_control, "desired(frost) writes entity min 25; learners frozen (not when meter idle)"),
 "185b8d88e5": K(c_frost_optout, "frost_hold False lets OFF pass"),
 "23630e2ab1": K(c_frost_below, "default 2.0, strict below"),
 "f733aca734": K(c_fb_default, "DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK True"),
 "b5a78f5cec": K(c_fb_conditions, "_feedback_on needs option, power entity, water unit; observe writes nothing"),
 "ffa813c6d7": K(c_fb_nudge, "_feedback: 5 min hold, down when over, up when under, 10% deadband"),
 "5526601769": K(c_fb_off, "FALSE: feedback off writes the level map (inlet+lift=35 only at minimum; 55 at full level), pump_arbiter._flow_target"),
 "40106ae90f": K(c_fb_low_limit, "FALSE: start hold writes the open-loop base 35 below a low limit of 45 (pump_arbiter._feedback returns base)"),
 "8cf29e78cf": K(c_low_only_by_loop, "FALSE: frost hold _hold_floor_c raises to the low sensor (40, not 25) with the loop off"),
 "cdfd70e817": K(c_high_sensor, "high sensor 40 caps heating, boost and loop"),
 "4dbe8c11f8": K(c_both_limits, "lower of sensor/typed applies; nothing set -> 55"),
 "bad358f183": K(c_manual_high, "typed 45 caps writes"),
 "668ccdbd53": K(c_manual_high, "typed 45 caps heating and boost"),
 "b4b57e8f2a": K(c_both_limits, "min of sensor and typed"),
 "e404b92062": K(c_manual_empty, "no limit: boost writes entity max 63"),
 "d5352e9c88": K(c_metering_page, "page rows include power, solar, compressor frequency"),
 "ad39165c3a": K(c_energy_cls, "energy selector"),
 "28af555b6a": K(c_counter_pair, "heat_energy.span_heat: heat and electric deltas over one span"),
 "f0aa91c672": K(c_energy_alone, "probe_install: energy counter alone reads no COP/heat"),
 "d7ab0fdb4a": K(c_counter_pair, "span_heat heat_kw from counter delta"),
 "0a3e3d299b": K(c_heat_precedence, "read_heat_output_kw None with counter; span about an hour (close_after_h)"),
 "e800a4c0a2": K(c_heat_cop_measured, "cop_measured with counter+energy; SRC: span feeds house learner"),
 "ebaa498e93": K(c_heat_split, "FALSE: the actual-duty entity also splits the hour (heat_energy.observed_duty served first), with no mode entity or a combined mode"),
 "a55e844a71": K(c_power_slot, "power selector"),
 "e2e6c59aba": K(c_no_power_commanded, "_interval_space_power returns commanded 2.0 with no power entity"),
 "510142693b": K(c_power_cop_measurable, "FALSE: power meter alone gives accuracy.cop_observability == not measurable (needs metered heat)"),
 "0e21507713": K(c_w_kw, "read_power_kw W and kW"),
 "46480e28fd": K(c_thermal_w_kw, "read_power_kw W and kW"),
 "9f98e31ff3": K(c_thermal_cop, "cop_measured; SRC: capacity envelope takes heat_kw"),
 "7843a69c15": K(c_thermal_over_flow, "thermal entity answers alone over flow meter"),
 "be840d1a9f": K(c_src_options, "meter_source auto/meter/estimate"),
 "65b75d749b": K(c_learn_both_measured_only, "estimate trains (False) but not measured; metered heat/power True"),
 "b073194b1f": K(c_auto_estimat, "thermal_model._estimated"),
 "4fbfa171fa": K(c_src_options, "meter_source options"),
 "83f4f9359a": K(c_thermal_estimate, "estimated thermal: cop_sample False"),
 "ee5d8e7c77": K(c_sees_order, "probe_install precedence counter > thermal > flow"),
 "778c76bff6": K(c_off_no_dhw_cop, "cop_measured(dhw) False by default (no COP sensor)"),
 "4eb5e9d0bd": K(c_cop_domain, "sensor selector"),
 "3b5cb6f80c": K(c_cop_only, "SRC+read_cop: sensor answers alone, 0.5..10"),
 "a0322a90c7": K(c_cop_needs, "flow_meter.cop_entity_needs_power"),
 "210b8a39e6": K(c_cop_source, "cop source selector"),
 "002210a96c": K(c_cop_est, "estimated COP trains, not measured"),
 "485ed8a22c": K(c_cop_follows, "cop_sees_dhw flag"),
 "6266bdca8e": K(c_cop_follows, "unset follows heat_meter_sees_dhw"),
 "36820b9d58": K(c_house_slot, "power selector for whole house"),
 "fa6f669b3a": K(c_house_peak, "SRC: peak reads house_power_entity else heat pump power"),
 "d0823366d5": K(c_freq_observe_until, "observe default; no write surface until control"),
 "bae0408428": K(c_freq_echo, "number echo never diverges (the 'many registers' prevalence not checked)"),
 "c88fa6cfe3": K(c_freq_sensor_alone, "sensor alone observes; control refused without number"),
 "dbc5f250e0": K(c_flow_units, "FLOW_UNIT_TO_KG_S L/min,L/s,m3/h,kg/s; needs_probes"),
 "ac0abb2176": K(c_flow_dhw_side, "metered_run: space-side meter unseen on DHW"),
 "524b4fee53": K(c_flow_rank, "counter/thermal outrank flow meter"),
 "245c79086a": K(c_house_replay, "read_house_heat_kw; SRC: replay uses house_heat_kw"),
 "aaeafbc77c": K(c_house_needs, "house_meter_refusal"),
 "e3ef0d4f15": K(c_house_prefill, "house_probe_suggestions / house_meter_page"),
 "14c6fb3cf3": K(c_observe_never, "SRC: _command_frequency returns unless control"),
 "bedf7336e7": K(c_control_rails, "300 s limit, clip, number.set_value, 3 strikes (SRC+watchdog)"),
 "faccc8b817": K(c_control_needs_number, "_metering_errors"),
 "bdd5652c6d": K(c_range_fallback, "resolve_reading falls back to options range"),
 "89f6c44aca": K(c_map_range, "FrequencyMap deciles across range"),
 "7fdff58282": K(c_number_max_wins, "entity max wins"),
 "69ea59243e": K(c_return, "return_heating writes Heating(+DHW), 5 min spacing"),
 "3c953f5e0e": K(c_return_blocked, "Off, fault hold, sensor slot: no write"),
 "99650e39b1": K(c_cooling_left, "option off: no write; repair raised when heat is asked"),
 "631385cb8b": K(c_off_never, "FALSE: with no_cooling_circuit on, supply_hold.return_heating writes Heating to the mode select while duty control is Off"),
 "295f96ed74": K(c_observe_never_writes, "FALSE: same, supply_hold.return_heating writes the mode in Observe; ledger part ok"),
 "4da3d70289": K(c_switch_all_modes, "write_supply turns the switch off in all three duty modes"),
 "b3cf48af65": K(c_duty_sentence, "FALSE: with learned hot-water->heating stop duty_switch.served_leg serves heating FIRST on a both step (duty_legs.leg_rule)"),
 "6ddd97ceb7": K(c_single_lowered, "FALSE: tank 20 C: hot-water set-point lowered to 20, not 30 (pump_arbiter._dhw_gate_c = min(30, tank+hysteresis))"),
 "713f1309fc": K(c_lease, "_leased: 90 / 30 min below -10, unless room at plan"),
 "6fe2886eba": K(c_silent, "_silent_target on inside, off outside (a live boost releases it)"),
 "4ea799204b": K(c_written_back, "FALSE: a hand-set Cooling mode is left alone (pump_arbiter.desired returns no writes in cooling mode)"),
 "bb7e852fb1": K(c_retry, "hold/_not_held: repair + 5 min retry"),
 "d95eeceb41": K(c_heat_min, "duty_legs: short heating between hot water served as hot water"),
 "0f0d3723ab": K(c_leg_zero, "minimum 0 keeps the split"),
 "89fbc8e1d0": K(c_dhw_min, "short hot-water leg lengthened to 10"),
 "d18b4eeae3": K(c_hyst_units, "read_temperature_delta_k K/C/F, 0..20"),
 "98393e8f51": K(c_lift_hyst, "start_flow_min_lift_k = max(lift, hysteresis)"),
 "e9dc3cc65c": K(c_lift_empty, "configured lift when unread"),
 "e92507691f": K(c_hyst_units, "same reader for dhw hysteresis"),
 "723a1835d3": K(c_dhw_plan_skip, "dhw_start.startable_steps; duty_ledger not-startable"),
 "2faaf149a8": K(c_dhw_min_warn, "setpoint_check._dhw_start raises dhw_minimum_above_start"),
 "4981ed1ad6": K(c_dhw_hyst_zero, "dhw_start_below_c None for 0/unread"),
 "1a6a70b382": K(c_fault_text, "max 4; OK healthy; comma list (external entity names not verified)"),
 "cf3a507bff": K(c_fault_kept, "EPISODES_MAX 200; diagnostics fault_log"),
 "2a4e479187": K(c_fault_other, "fault_log.code_text / HEALTHY"),
 "d99440d055": K(c_fault_hold, "10 min latch, repair, clears; SRC: frequency and heat curve consult it"),
 "a07e234dff": K(c_fault_short, "9 min: no hold"),
 "a5df982c48": K(c_fault_warnings, "any on flag holds; option off disables"),
 "5d7d270d82": K(c_backup_cop, "_cop_fold_blocked with backup heater"),
 "f23dafe09c": K(c_backup_learning, "FALSE: with a power meter, _interval_space_power returns None while backup heater on, so the house heat-loss learner gets no interval"),
 "70979c8c34": K(c_only_flag, "immersion_over(None) is False: without a meter only the flag marks the element"),
 "6189874258": K(c_limited_stops, "_cop_fold_blocked with capacity_limited"),
 "1b98eec269": K(c_limited_keeps, "measured power still used while limited"),
 "406a77d2c2": K(c_booster, "booster edge books event; 3 in 14 d with option -> margin 2.0"),
 "0ccbb3f9ce": K(c_duty_words, "pump_mode.served_duty words"),
 "2c7b9ebccb": K(c_duty_keep, "duty_switch._kept_leg observed dhw kept for 10 min"),
 "546400e151": K(c_bias_learn, "FlowCurveBias.observe learns supply - curve"),
 "ab99aecad9": K(c_bias_recorded, "bias does not move COP with price-lift off"),
 "ae21c317eb": K(c_bias_gate, "bias priced only with flow_curve_cop; label matches"),
 "5abcbda626": K(c_reads_mapped, "SRC: device_prefill sources + name fallback, modbus candidates"),
 "f563f40083": K(c_suggests, "modbus_prefill.infer; blank fields dropped (SRC)"),
 "04438980bf": K(c_device_wins, "SRC: picked device replaces prefix"),
 "d782d5b103": K(c_empty_prefix, "SRC: no device -> prefix"),
 "1c238468ef": K(c_prefix_form, "candidates('hp')"),
 "35780309d9": K(c_prefix_saved, "SRC: saved only if snapshot non-empty"),
 "8e9b5d60e4": K(slot("outdoor_temp_entity", "sensor.hp_outdoor_air_temperature"), "infer: only when empty"),
 "fc2a920db0": K(slot("dhw_temp_entity", "sensor.hp_dhw_tank_temperature"), "infer: only when empty"),
 "4d93946b9a": K(slot("heat_pump_supply_temp_entity", "sensor.hp_leaving_water_temperature_t1"), "infer"),
 "19a29d7ac1": K(slot("heat_pump_return_temp_entity", "sensor.hp_entering_water_temperature_tw_in"), "infer"),
 "2a4fbed556": K(slot("heat_pump_capacity_limited_entity", "binary_sensor.hp_night_mode_frequency_reduction_active"), "infer"),
 "17c0b39c65": K(c_offer, "_prefill_offer_stored (read from existing entries) and prefill_offer.qualifies"),
 "970ef46358": K(c_offer_off, "default off, read from entry options"),
}

_HW = "external hardware/integration behaviour, not decided by this code"
_ADV = "advice on what suits a controller or install; no code decides it"
UNVERIFIABLE = {
 "2b9c6d5f0f": "behaviour of an earlier release, not in this tree",
 "385b65d8d8": _ADV, "f5681887aa": _ADV, "0d48c1953c": _ADV, "4f7b374000": _ADV,
 "cd3579376e": "physical freezing risk",
 "ba8aab9128": _HW, "f6cea32346": _HW + " (Luxtronik entity name and input 10104)",
 "5a757a943b": _HW + " (Luxtronik entity name and input 10103)",
 "09766f5f60": _HW, "301406f997": _HW,
 "97bd76b876": _HW, "2ea0cc8fc0": _ADV,
 "dba528d34e": "hydraulic fact about the install", "0474fef726": "hydraulic fact about the install",
 "50bde7b0fc": "scope phrase: infer also suggests mixing_valve_write_target_kind (a heating-system page field) from register 4109; whether that is reading 'about the heating system' is a judgement",
 "b7fbd67a75": "roles come from definitions/names, but suggested values are read from the unit's entity states; 'not from a reading of your unit' is ambiguous",
}

_D = "field description of what the chosen entity should be"
_I = "instruction"
NO_CLAIM = {
 "6bad4cf052": _I, "befeab8438": _D, "a21ed39086": _D, "167da93d06": "field description (with an outside naming remark)",
 "40455dcff7": _D, "f347997f01": _I, "b63f463957": _D, "3cef99dc45": _D, "6e41a8e1e3": _D,
 "6c31c798e1": "heading", "7dde368d13": "heading", "ba99395f7c": _I, "4ab0fc8607": _I,
 "047281fdf2": _D, "687a2f5a95": _D, "c988fd3382": _I,
}
