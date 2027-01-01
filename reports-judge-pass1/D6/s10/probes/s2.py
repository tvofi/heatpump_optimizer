"""D6-s10 s2: sentence-level claims of /root/work/s2.txt (translations/fi.json and strings.json pages).

Where an earlier probe module (b1-b4) already drives exactly the sentence's fact, its check is re-registered
here under the sentence's unit id; the rest are driven below.
"""
import asyncio, dataclasses, importlib.util, json, sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

sys.path[:0] = ["dev/audit/harnesses", "custom_components"]
import numpy as np
import probelib
from probelib import check
from harness import FakeHass, FakeState, FakeEntry
import r12_d6_flow_claims as fl
import r12_d6_coordinator_claims as cc
from heatpump_optimizer import (
    config_flow as cf, const as c, coordinator as co, dhw_learning, dhw_planner, dhw_schedule, dhw_start, diagnostics,
    disinfection, duty_ledger, duty_legs, duty_switch, entry_config as ec, external_heat as eh, fault_log,
    flow_meter, freq_control, grid_fee, inputs, legionella, modbus_prefill, device_prefill, plan_breach,
    pump_arbiter as pa, pump_signals, quiet_windows, rooms, scenario_savings, sensor, setup_check,
    thermal_model as tm, zone_flow, zone_groups,
)

UTC = timezone.utc
NOW = datetime(2026, 1, 15, 12, tzinfo=UTC)
run = asyncio.run
EC, TP = ec.EntryConfig, tm.ThermalParameters

_POOL = {}


def _load(name):
    before = len(probelib.CHECKS)
    spec = importlib.util.spec_from_file_location("s2_pool_" + name, Path(__file__).with_name(name + ".py"))
    spec.loader.exec_module(importlib.util.module_from_spec(spec))
    for unit, fact, kind, fn in probelib.CHECKS[before:]:
        _POOL[(name, unit, fact)] = (kind, fn)
    del probelib.CHECKS[before:]


for _n in ("b1", "b2", "b3", "b4"):
    _load(_n)


def S(uid):
    return "translations/fi.json#" + uid


def R(uid, mod, unit, fact):
    kind, fn = _POOL[(mod, unit, fact)]
    check(S(uid), fact, fn, kind)


def C(uid, fact, fn, kind="drive"):
    check(S(uid), fact, fn, kind)


def row(key):
    return [r for r in cf._OPTION_FIELDS if r.key == key][0]


def sel(key):
    return row(key).widget.config


def domains(key):
    got = set()
    for f in sel(key).get("filter", [sel(key)]):
        d = f.get("domain", [])
        got |= {d} if isinstance(d, str) else set(d)
    return got


M, CP, FL = "O/entities_metering/§/meters/dd/", "O/entities_metering/§/compressor/dd/", "O/entities_metering/§/flow/dd/"

# ---- meters
C("1370a8c201", "the power-source answer offers a real meter and an estimate",
  lambda: {"meter", "estimate"} <= set(sel(c.CONF_THERMAL_POWER_SOURCE)["options"]))


def estimate_learns():
    cfg = {c.CONF_POWER_ENTITY: "sensor.p", c.CONF_THERMAL_POWER_ENTITY: "sensor.t", c.CONF_THERMAL_POWER_SOURCE: "estimate"}
    est, real = tm.probe_install(cfg), tm.probe_install({**cfg, c.CONF_THERMAL_POWER_SOURCE: "meter"})
    # False = folded into the COP scale, not a measured COP; None would mean the sample is refused.
    return est.cop_sample(3.0, False) is False and real.cop_sample(3.0, False) is True and est.cop_measured(False) is False


C("8abdd72740", "an estimated heat reading trains the COP scale but is never a measured COP", estimate_learns)
C("70fe2b8065", "the heat reading in force: energy counter, else thermal power, else flow sensor", lambda: (
    (lambda p: p(c.CONF_HEAT_ENERGY_ENTITY).heat_counter and not p(c.CONF_HEAT_ENERGY_ENTITY).flow_heat
     and not p(c.CONF_THERMAL_POWER_ENTITY).flow_heat and not p(c.CONF_THERMAL_POWER_ENTITY).heat_counter
     and p(None).flow_heat)(lambda k: tm.probe_install({**{x: "sensor.x" for x in tm.FLOW_HEAT_KEYS}, **({k: "sensor.y"} if k else {})}))))
R("70fe2b8065", "b3", M + "heat_meter_sees_dhw", "off: hot-water runs record no measured COP, on: they do")
C("687371db75", "the COP-source answer offers computed-from-meters and the pump's estimate",
  lambda: {"meter", "estimate"} <= set(sel(c.CONF_COP_SOURCE)["options"]))
C("0917516791", "an estimated COP sensor is folded but not graded as measured", lambda: (
    (lambda p: p("estimate").cop_sample(3.0, False) is False and p("meter").cop_sample(3.0, False) is True)(
        lambda s: tm.probe_install({c.CONF_COP_ENTITY: "sensor.c", c.CONF_COP_SOURCE: s}))))


def cop_dhw(v):
    return tm.probe_install({c.CONF_COP_ENTITY: "sensor.c", c.CONF_COP_SEES_DHW: v}).cop_sample(3.0, True)


C("0b223b9272", "COP sensor covering hot water: hot-water runs measured only when on", lambda: cop_dhw(True) is True and cop_dhw(False) is False)
C("c11e84ef9b", "off: hot-water runs record no measured COP", lambda: cop_dhw(False) is False)

# ---- compressor
C("92e716cf0c", "the frequency entity slot takes number entities", lambda: "number" in domains(c.CONF_COMPRESSOR_FREQ_ENTITY), "value")
C("eefa995b88", "the actual-frequency slot takes sensors", lambda: "sensor" in domains(c.CONF_COMPRESSOR_FREQ_SENSOR), "value")
R("eefa995b88", "b3", CP + "compressor_freq_sensor", "sensor reading beats the number's echo")


def freq(states, sensor_slot=None):
    h = FakeHass(states)
    rd = inputs.entry_reader(h, EC.from_mapping({c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}), now=lambda: NOW)
    return freq_control.resolve_reading("number.f", sensor_slot, h.states.get, 25.0, 100.0, rd)


def echo_blind():
    w = freq_control.FrequencyWatchdog()
    w.note_command(60.0)
    trips = [w.note_report(freq({"number.f": FakeState("60")})[0]) for _ in range(6)]
    m = freq_control.FrequencyMap()
    for _ in range(40):
        m.observe(freq({"number.f": FakeState("60")})[0], 2.0, 25.0, 100.0)
    return not any(trips) and list(m.buckets) == [int((60 - 25) / 75 * c_deciles)]


c_deciles = freq_control.FREQ_DECILES
C("39f753ecdb", "an echoed set-point never trips the watchdog and the map files samples under the set-point", echo_blind)
C("52ade24568", "with no actual-frequency sensor the number's state is taken as the real frequency",
  lambda: freq({"number.f": FakeState("47")})[0] == 47.0)


def freq_decile(hz, lo, hi):
    m = freq_control.FrequencyMap()
    m.observe(hz, 2.0, lo, hi)
    return list(m.buckets)


C("77aee8b5d1", "the learned map splits min..max into equal deciles", lambda: (
    freq_decile(25.0, 25, 125) == [0] and freq_decile(34.9, 25, 125) == [0] and freq_decile(35.1, 25, 125) == [1]
    and freq_decile(124.9, 25, 125) == [9] and freq_decile(35.1, 15, 115) == [2]))
C("46a5e4c252", "the maximum is the top of the map's range", lambda: (
    freq_decile(99.0, 20, 100) == [9] and freq_decile(99.0, 20, 180) == [4] and freq_decile(110.0, 20, 100) == []))

# ---- flow
C("d9865f1442", "a flow-sensor heat reading counts hot-water runs only with covers-hot-water on", lambda: (
    (lambda p: p(True).flow_heat and p(True).cop_sample(3.0, True) is True is not p(False).cop_sample(3.0, True)
     and p(False).cop_sample(3.0, True) is False)(lambda v: tm.probe_install(
         {**{x: "sensor.x" for x in tm.FLOW_HEAT_KEYS}, c.CONF_POWER_ENTITY: "sensor.p", c.CONF_HEAT_METER_SEES_DHW: v}))))


def house_learners(valve):
    """A learner's replayed step (thermal_learning.replay_step) with the house meter reading 0 vs 6 kW."""
    from heatpump_optimizer import thermal_learning as tl
    m = tm.ThermalModel(TP.from_config({c.CONF_MIXING_VALVE_MODE: valve} if valve else {}))
    st = tm.ThermalState(room_temperature=21.0, buffer_tank_temperature=40.0)
    a, b = (tl.replay_step(m, st, 2.0, 0.0, (0.0, 0.0), 0.25, 12.0, None, kw) for kw in (0.0, 6.0))
    return b.slab_temperature + b.room_temperature > a.slab_temperature + a.room_temperature


R("cfea60edf4", "b3", FL + "house_flow_meter_entity", "house heat needs all of flow and both temps")
C("cfea60edf4", "behind a mixing valve the replayed step takes the metered house heat", lambda: house_learners("manual"))
C("cfea60edf4", "with no mixing valve (the default) the replayed step takes the metered house heat", lambda: house_learners(None))

# ---- rooms
C("e8429f9b69", "room list takes thermostats and temperature sensors, several", lambda: (
    {"climate", "sensor"} <= domains(c.CONF_ROOM_TEMPERATURE_ENTITIES) and sel(c.CONF_ROOM_TEMPERATURE_ENTITIES).get("multiple") is True), "value")
C("e596efc98a", "with no rooms listed nothing is read and no lift applies", lambda: (
    not EC.from_mapping({}).room_temperature_entities and rooms.summarize([]) is None))


def spread_sensor():
    rs = rooms.summarize([rooms.RoomReading("climate.a", 20.0), rooms.RoomReading("climate.b", 22.5)])
    ent = sensor.RoomSpreadSensor.__new__(sensor.RoomSpreadSensor)
    ent._data = lambda: {"rooms": {"spread": rs.spread_c, "coldest_entity": rs.coldest_entity, "warmest_entity": rs.warmest_entity}}
    ent.coordinator = NS(data=ent._data())
    return ent._payload_number() == 2.5 and ent.extra_state_attributes["coldest_entity"] == "climate.a"


C("0fa7e7bd21", "the Room Temperature Spread sensor shows the size and which room", spread_sensor)

# ---- pump page
R("d57989657b", "b3", "O/entities_pump/dd/no_cooling_circuit", "on: Cooling -> Heating, Cooling + DHW -> Heating + DHW")


def cooling_repair(declared):
    h = FakeHass({"select.m": FakeState("Cooling", attributes={"options": ["Heating", "Cooling"]})})
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_NO_COOLING_CIRCUIT: declared}, mode="auto",
             entry_released=False, entry_id="x")
    from heatpump_optimizer import supply_hold
    got = []
    with mock.patch.object(supply_hold.issues, "set_issue", lambda *a, **k: got.append(a[1])), \
            mock.patch.object(supply_hold.issues, "clear_issue", lambda *a, **k: None):
        supply_hold.note_cooling(pa.ArbiterState(), inp, None, asks_heat=True)
    return got


C("a4fb9f58f7", "option off: a cooling mode raises a repair and is not rewritten", lambda: (
    len(cooling_repair(False)) == 1 and cooling_repair(True) == []))


def switch_by_plan():
    plan = NS(heat_pump_on_schedule=[False], power_schedule=[0.0], dhw_power_schedule=[0.0])
    boosts = NS(full_block=lambda n: False, active=lambda ch, n: False)
    out = []
    for mode in c.PUMP_DUTY_MODES:
        inp = NS(cycle_duty=None, config={c.CONF_PUMP_DUTY_MODE: mode}, mode="auto", plan_stale=False, plan=plan, action={})
        with mock.patch.object(pa, "plan_step_index", lambda p, n: 0):
            off = pa.step_supply(inp, boosts, NOW)
            plan.heat_pump_on_schedule = [True]
            on = pa.step_supply(inp, boosts, NOW)
            plan.heat_pump_on_schedule = [False]
        out.append((off, on))
    return out == [(False, True)] * 3


C("a6ffcdc1a3", "under Off, Observe and Control the on/off switch follows the plan", switch_by_plan)


def silent_inputs(**kw):
    cfg = {c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.q", c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", **kw}
    return NS(config=cfg, mode="auto")


def silent_target(hour, **kw):
    held = NS(active=lambda ch, n: False)
    with mock.patch.object(pa.boost, "held_for", lambda co_: held):
        return pa._silent_target(None, silent_inputs(**kw), NOW.replace(hour=hour))


C("1b451fa0d9", "switch-type capacity-limited entity with silent windows: on inside, off outside; a sensor is not ours", lambda: (
    silent_target(23) is True and silent_target(12) is False
    and silent_target(23, **{c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.q"}) is None))


def written_back(age_s, mode="control"):
    """Does a pass send the value again when a person moved the entity away from the arbiter's record?"""
    held = pa.ArbiterState()
    held.written["mode"] = ("heat", NOW - timedelta(seconds=age_s))
    hass = FakeHass({"select.m": FakeState("Cooling", attributes={"options": ["Heating", "Cooling"]})})
    inp = NS(hass=hass, config={c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_PUMP_DUTY_MODE: mode}, entry_id="x",
             mode="auto", draw=None)
    with mock.patch.object(pa, "state_for", lambda co_: held):
        pa.hold(NS(arbiter_inputs=lambda: inp, hass=hass), NOW)
    return "mode" not in held.written


C("469f1b201e", "a change seen after the 20 s grace is queued for rewrite; within it not", lambda: written_back(25) and not written_back(5))
C("469f1b201e", "the rewrite is at once: grace is seconds, not the 5 minute retry", lambda: pa.ECHO_GRACE_S <= 60.0, "value")


def own_charge_leg(observed_duty, age_min, leg_observed=False):
    rec = duty_switch._Record(None, None)
    since = NOW - timedelta(minutes=age_min)
    if leg_observed:
        rec.leg, rec.leg_observed = (pa.pump_mode.MODE_DHW, since, None), True
    rule = duty_legs.LegRule("dhw", None, dhw_min=20.0)
    step = ((("space", 15.0),),)
    return duty_switch._kept_leg(rec, "space", NOW, rule, step, NOW, (observed_duty, since), 0.0)


C("020e798e74", "a pump-started hot-water charge is kept until the shortest leg has passed, then the heating write goes", lambda: (
    own_charge_leg("dhw", 5) == "dhw" and own_charge_leg("dhw", 25) == "space"))
C("020e798e74", "the kept charge ends as soon as the sensor leaves hot water", lambda: (
    own_charge_leg("dhw", 5, True) == "dhw" and own_charge_leg("space", 5, True) == "space"
    and own_charge_leg("idle", 5, True) == "space"))

C("02432c40ff", "empty/unreadable hysteresis leaves the configured lift", lambda: (
    (lambda cfg: tm.start_flow_min_lift_k(cfg, None) == 7.0)({c.CONF_FLOW_MIN_LIFT_K: 7.0})
    and inputs.read_temperature_delta_k(FakeHass({"sensor.h": FakeState("unavailable")}), "sensor.h") is None))


def hyst_plan():
    p = TP.from_config({c.CONF_DHW_SETPOINT: 55.0, c.CONF_DHW_LEGIONELLA_TEMP: 65.0})
    st = tm.ThermalState(dhw_start_hysteresis_k=5.0, dhw_setpoint_grid=None)
    below = dhw_start.dhw_start_temps(p, st, 4, 2)
    on = np.array([1.0, 0.0, 1.0, 0.0])
    warm = dhw_start.startable_steps(on, np.array([52.0, 52.0, 58.0, 58.0]), below, charge_running=False)
    kept = dhw_start.drop_unstartable(np.array([1.0, 1.0]), below[:2], lambda pl: np.array([52.0, 53.0]), charge_running=True)
    dropped = dhw_start.drop_unstartable(np.array([1.0, 1.0]), below[:2], lambda pl: np.array([52.0, 53.0]), charge_running=False)
    return below[0] == 50.0 and below[2] == 60.0 and not warm[0] and bool(warm[2]) and list(kept) == [1.0, 1.0] and list(dropped) == [0.0, 0.0]


def ledger_mark():
    row_ = {"planned": "dhw", "measured": True, "ran": False, "dhw_mode": False, "dhw_read": False, "dhw_echo": False,
            "tank": 52.0, "start_below": 50.0, "start": NOW}
    return (duty_ledger.step_verdict(row_, 52.0)["verdict"] == "not-startable"
            and duty_ledger.step_verdict({**row_, "tank": 45.0}, 45.0)["verdict"] == "idle-instead")


C("0c4f2c1ed3", "no start on a warm tank; running charge kept; disinfection judged against its temperature", hyst_plan)
C("0c4f2c1ed3", "an idle hot-water step on such a tank is booked not-startable, else idle-instead", ledger_mark)


C("db711193b7", "empty/unreadable/0 hysteresis: every planned charge is startable", lambda: (
    all(tm.dhw_start_below_c(55.0, v) is None for v in (None, 0.0))
    and bool(dhw_start.startable_steps(np.ones(2), np.array([90.0, 90.0]), None, charge_running=False).all())))

R("e760e22bdf", "b1", "C/user_sensors/dd/heat_pump_fault_entity", "suspends after 10 min on, not before")


def backup_heat_counts():
    el = pump_signals.PumpElectricHeat(backup_heater=True, dhw_booster=None, capacity_limited=None, dhw_booster_started=False)
    rd = inputs.entry_reader(FakeHass({"binary_sensor.b": FakeState("on")}),
                             EC.from_mapping({c.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: "binary_sensor.b"}), now=lambda: NOW)
    sig = pump_signals.read(rd)
    return el.compressor_draw_distorted and sig.freeze_reason is None


C("4445441722", "backup heater on: no learner freeze (house learners keep running)", backup_heat_counts)
C("79d2721182", "the duty sensor is optional: unmapped reads no duty", lambda: (
    pump_signals.read_duty(inputs.entry_reader(FakeHass(), EC.from_mapping({}), now=lambda: NOW)) == (None, None)))


def capped_power():
    def carve(**flags):
        el = pump_signals.PumpElectricHeat(**{"backup_heater": None, "dhw_booster": None, "capacity_limited": None,
                                              "dhw_booster_started": False, **flags})
        return pump_signals.resistive_carve_out(el, latched=True, immersion_element=False, actual_kw=8.0, threshold_kw=5.0, hours=1.0)
    return carve(capacity_limited=True) == carve() and carve(dhw_booster=True) != carve()


C("b6eb7637be", "a capped compressor's metered power is not carved out of cost/heat accounting", capped_power)
def bias_learns():
    from heatpump_optimizer import flow_lift
    b = flow_lift.FlowCurveBias()
    for _ in range(30):
        b.observe(45.0, 35.0)
    return 8.0 < b.bias_k <= 10.01


C("68d16fdd70", "supply readings above the curve learn a positive offset", bias_learns)


def supply_changes_dhw():
    base = {c.CONF_DHW_TANK_VOLUME: 200.0}
    a, b = TP.from_config(base), TP.from_config({**base, c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s"})
    ma, mb = tm.ThermalModel(a), tm.ThermalModel(b)
    return b.charge_offset_dhw_k > a.charge_offset_dhw_k and mb.marginal_cop(0.0, "dhw", store_temp=50.0) < ma.marginal_cop(0.0, "dhw", store_temp=50.0)


C("3f64bcff59", "assigning the supply sensor lowers the planned hot-water COP", supply_changes_dhw)


def fallback_setpoint(bias):
    """Control duty, flow set-point, plan not in charge, Price-the-lift OFF: what the arbiter writes."""
    p = dataclasses.replace(TP.from_config({c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s"}), flow_curve_bias=bias)
    assert p.flow_curve_cop is False
    inp = NS(mode="auto", thermal=tm.ThermalModel(p), params=p, state=NS(outdoor_temperature=-15.0),
             config={c.CONF_SPACE_SETPOINT_UNIT: "flow", c.CONF_PUMP_DUTY_MODE: "control"}, hass=FakeHass())
    with mock.patch.object(pa, "_combi_heat_stop_c", lambda i: None), mock.patch.object(pa, "_bounded", lambda i, s, v, *a, **k: v), \
            mock.patch.object(pa, "_space_limit_c", lambda i: None), mock.patch.object(pa, "_heat_ceiling_c", lambda i: 55.0):
        return pa._flow_target(inp, None, NOW)


C("88cb3e8807", "option off: the learned offset changes nothing the integration writes or prices", lambda: (
    fallback_setpoint(0.0) == fallback_setpoint(20.0)))

# ---- hot water tank


def draw(litres, **kw):
    return TP.from_config({c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_DHW_DAILY_CONSUMPTION: litres, **kw}).dhw_draw_power


C("aaa739a9a0.1", "more daily litres means more energy drawn, which the plan must store for", lambda: abs(draw(300) - 3 * draw(100)) < 1e-9 and draw(100) > 0)


def season(day):
    return TP.from_config({c.CONF_DHW_INLET_TEMP: 8.0, c.CONF_DHW_INLET_SEASONAL_AMPLITUDE: 4.0}).seasonal_inlet_temp(day)


C("88288a2394", "coldest around day 60, warmest about half a year later, swinging by the amplitude", lambda: (
    abs(season(60) - 4.0) < 1e-6 and abs(season(242) - 12.0) < 0.01 and min(range(365), key=season) == 60))
C("ca1b8dfb81", "the configured inlet temperature is the yearly mean", lambda: bool(abs(np.mean([season(d) for d in range(365)]) - 8.0) < 0.01))
C("99101f0d68", "drain recovery scales the heat drawn by the fraction returned", lambda: (
    abs(draw(100, **{c.CONF_GREYWATER_RECOVERY: 0.4}) - 0.6 * draw(100)) < 1e-9))


def hand_on_off():
    calls, st = [], {"v": "off"}

    async def svc(dom, name, data, blocking=True):
        calls.append(name)
        st["v"] = "on" if name == "turn_on" else "off"

    s = disinfection.DisinfectionSwitch({c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d",
                                         c.CONF_DHW_DISINFECTION_MODE: "control"}, svc, lambda e: st["v"])
    rd = NS(read_bool=lambda *a, **k: NS(ok=True, flag=st["v"] == "on", problem=None))

    async def go():
        s.observe(rd)
        await s.turn_on(dhw_blocked=False)
        st["v"] = "off"
        s.observe(rd)
        st["v"] = "on"  # the person's hand, mid-cycle
        s.observe(rd)
        await s.release(NOW)

    run(go())
    return st["v"] == "off" and calls[-1] == "turn_off"


C("997ea1763d", "a switch turned on by hand during the optimizer's cycle is turned off when it ends", hand_on_off)
C("832a1aab17", "the slot takes switches and helper toggles", lambda: {"switch", "input_boolean"} <= domains(c.CONF_DHW_DISINFECTION_SWITCH_ENTITY), "value")
R("88cb6d1093", "b3", "O/hot_water_tank/§/disinfection/dd/dhw_elastic_legionella_enabled", "14d interval, 5d gap: early on cheap price from day 5 (9 days early)")
R("88cb6d1093", "b3", "O/hot_water_tank/§/disinfection/dd/dhw_elastic_legionella_enabled", "deadline honoured regardless of price")


def credit(free, minutes):
    """Feed a hot tank each minute to the observer; whether a cycle was credited."""
    g = legionella.LegionellaGuard.__new__(legionella.LegionellaGuard)
    p = TP.from_config({c.CONF_DHW_TANK_VOLUME: 200.0})
    g._params, g._config = (lambda: p), {c.CONF_DHW_FREE_DISINFECTION_ENABLED: free}
    g.hold_minutes, g.hold_last, g._seen, g.last_cycle = 0.0, None, None, None
    g.store = NS(async_wait_for_read=mock.AsyncMock())
    g.clear_unreachable_issue = g.clear_unverified_issue = g.check_overdue = lambda: None
    g.async_save = mock.AsyncMock()
    t = [NOW]
    with mock.patch.object(legionella.dt_util, "now", lambda: t[0]):
        for i in range(minutes + 1):
            t[0] = NOW + timedelta(minutes=i)
            run(g.async_track(float(p.dhw_legionella_temp)))
    return g.last_cycle is not None


C("15f9245f24", "any heat getting the tank hot is credited: at once with the option off, after 20 min with it on", lambda: (
    credit(False, 0) and not credit(True, 10) and credit(True, 25)))


def heavy_day():
    stats = NS(count=lambda l: 20, quantile=lambda l, q: 6.0 if q == 0.9 else 2.0)
    got = dhw_learning.quantile_window_targets(stats, ["a"])
    return got == {"a": (6.0, 20)}


C("fa26b60334", "the window target is the learned 90th-percentile (heavy day) energy, not the average", heavy_day)

# ---- hot water pumps / grid connection
C("c49dd76530", "the VVC slot takes a switch", lambda: "switch" in domains(c.CONF_VVC_PUMP_ENTITY), "value")


def fuse_says():
    res = NS(power_schedule=[0.5, 0.5], dhw_power_schedule=None, predictive_info={})
    plan_breach.publish_causes(res, np.array([0.4, 0.9]), None, plan_breach.Limits(
        np.array([0.5, 0.5]), np.array([plan_breach.REASON_IDLE_FUSE] * 2), None, 4.0, None))
    got = plan_breach.breach_of({"mode": "auto", "predictive_info": res.predictive_info}, "space")
    return got == {"floor_breach_c": 0.9, "floor_breach_causes": [plan_breach.REASON_IDLE_FUSE]}


C("12f2e7096a", "a fuse cap under which the floor is missed publishes the shortfall and its cause", fuse_says)
R("b57a010901", "b3", "O/grid_connection/dd/peak_guard_enabled", "offered with hot water or a heat-curve output only")
C("3e4eceecb3", "silent-mode windows use the hot water time-frame format", lambda: (
    len(dhw_schedule.parse_windows("22:00-06:00")) >= 1 and quiet_windows.inside_silent("22:00-06:00", "", NOW.replace(hour=23)) is True
    and quiet_windows.inside_silent("22:00-06:00", "", NOW) is False))
R("d08c40fed6", "b3", "O/grid_connection/dd/silent_mode_windows", "cap only inside the window; empty plans without")


def share():
    from heatpump_optimizer import silent_mode
    got = silent_mode.compose(None, {c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", c.CONF_SILENT_MODE_FRACTION: 0.75},
                              datetime(2026, 1, 15, 23, tzinfo=UTC), 2, 0.25, 4.0)
    return list(got) == [3.0, 3.0]


C("b7538b2e01", "inside the window the cap is the share times maximum electrical power", share)

# ---- grid fees
C("3050ebfb68", "every catalog product is Swedish and dated", lambda: (
    bool(grid_fee.SWEDEN_CATALOG) and all(p.get("dated") for p in grid_fee.SWEDEN_CATALOG.values())), "value")
R("2fd745c9f1", "b4", "O/grid_fees/dd/dso_product", "an unchanged product rewrites nothing; unknown writes nothing")


def fee(mode, **kw):
    return grid_fee.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: mode, **kw})


C("12d21d6e36", "rules mode follows the schedule; entity mode follows the reading", lambda: (
    abs(fee(grid_fee.MODE_RULES, grid_fee_rules="06:00-22:00 = 0.25").current_fee(NOW, 9.0) - 0.25) < 1e-9
    and abs(fee(grid_fee.MODE_ENTITY, grid_fee_entity="sensor.f").current_fee(NOW, 0.7) - 0.7) < 1e-9))
C("8781aff043", "one rule per line; the example parses and applies in its season and hours", lambda: (
    (lambda s: abs(s.current_fee(datetime(2026, 1, 15, 12, tzinfo=UTC)) - 0.25) < 1e-9
     and s.current_fee(datetime(2026, 6, 15, 12, tzinfo=UTC)) == 0.0
     and s.current_fee(datetime(2026, 1, 15, 23, tzinfo=UTC)) == 0.0)(fee(grid_fee.MODE_RULES, grid_fee_rules="Nov-Mar Mon-Fri 06:00-22:00 = 0.25"))
    and len(fee(grid_fee.MODE_RULES, grid_fee_rules="= 0.1\nSat = 0.2").rules) == 2))
R("f109180f70", "b4", "O/grid_fees/dd/grid_fee_entity", "the sensor value is added to every planned hour")
R("7969d80e03", "b4", "O/grid_fees/dd/contract_fixed_price", "the month's kWh is priced at the fixed price")
C("7969d80e03", "the Contract Comparison sensor carries the comparison block as attributes", lambda: (
    (lambda e: e.extra_state_attributes.get("fixed_sek") == 15.0)(
        (lambda e: (setattr(e, "_evidence_attributes", lambda *a: {"fixed_sek": 15.0} if a[0] == "contract_comparison" else {}), e)[1])(
            sensor.ContractComparisonSensor.__new__(sensor.ContractComparisonSensor)))))

# ---- scenario
C("154bc9fda1.1", "comparison is off by default and books nothing until enabled", lambda: (
    EC.from_mapping({}).scenario_savings_enabled is False and scenario_savings.resolve_live_price(
        EC.from_mapping({}), "SEK", 1.0, None, 0.0, 0.0, NOW, owner=cf.HeatPumpOptimizerConfigFlow()) == (None, "ok")))
C("a02b81a5b6.1", "a settled interval books a counterfactual price beside the realized one only when enabled", lambda: (
    (lambda on: scenario_savings.resolve_live_price(EC.from_mapping({c.CONF_SCENARIO_SAVINGS_ENABLED: on,
     c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_TEMPLATE, c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_FLAT,
     c.CONF_SCENARIO_FLAT_PRICE: 0.9}), "SEK", 1.0, None, 0.0, 0.0, NOW, owner=cf.HeatPumpOptimizerConfigFlow())[0])(True) == 0.9))
C("6961d0255e.1", "source offers built-in template and external integration", lambda: (
    {c.SCENARIO_SOURCE_TEMPLATE, c.SCENARIO_SOURCE_EXTERNAL} <= set(sel(c.CONF_SCENARIO_SOURCE)["options"])), "value")


def entity_price(source, template=None):
    state = FakeState("1.5", attributes={"today": [1.5] * 24, "unit_of_measurement": "SEK/kWh",
                                         "raw_today": [{"start": NOW.replace(hour=h).isoformat(), "value": 1.5} for h in range(24)],
                                         "prices": [{"starts_at": NOW.replace(hour=h).isoformat(), "total": 1.5} for h in range(24)]})
    cfg = {c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: source, c.CONF_SCENARIO_FLAT_PRICE: 0.9}
    if template:
        cfg[c.CONF_SCENARIO_TEMPLATE] = template
    return scenario_savings.resolve_live_price(EC.from_mapping(cfg), "SEK", 9.0, state, 1.0, 0.0, NOW, owner=cf.HeatPumpOptimizerConfigFlow())


C("5ea18da665.1", "the price sensor is read for the sensor template and external integration, not for the flat one", lambda: (
    entity_price(c.SCENARIO_SOURCE_TEMPLATE, c.SCENARIO_TEMPLATE_ENTITY)[0] == 1.5 and entity_price(c.SCENARIO_SOURCE_EXTERNAL)[0] == 1.5
    and entity_price(c.SCENARIO_SOURCE_TEMPLATE, c.SCENARIO_TEMPLATE_FLAT)[0] == 0.9))

# ---- weather learners


def forecast_rain(flag, snow_cm):
    from heatpump_optimizer import open_meteo

    def overlay(client, hum, snowfall, *a):
        snowfall[:] = [snow_cm] * len(snowfall)

    _h, _e, coord = cc._seed_coordinator("minimal", {c.CONF_PRECIP_TYPE_ENABLED: flag})
    coord._weather_forecast = [{**r, "precipitation": 2.0} for r in coord._weather_forecast]
    with mock.patch.object(co, "overlay_humidity_snow", overlay), mock.patch.object(co.dt_util, "now", lambda *a: cc.NOW):
        return float(coord._forecast_arrays(cc.NOW).precipitation[0])


C("5c7dfac20d", "off: snowy forecast enters as rain; on: it does not", lambda: forecast_rain(False, 3.0) > 1.9 and forecast_rain(True, 3.0) < 0.1)
C("5c7dfac20d", "rain raises modelled heat loss, so the plan heats for it", lambda: (
    (lambda m: m.effective_heat_loss_coefficient(0.2, 0.0, 2.0) > m.effective_heat_loss_coefficient(0.2, 0.0, 0.0))(tm.ThermalModel(TP.from_config({})))))


def overlay_none():
    class Empty:
        available = False
        def humidity_for(self, *a): return None
        def snowfall_for(self, *a): return None
    from heatpump_optimizer import open_meteo
    snow = [0.0] * 4
    open_meteo.overlay_humidity_snow(Empty(), [50.0] * 4, snow, NOW, timedelta(minutes=15), 0)
    return snow == [0.0] * 4


C("88b420ee48", "snowfall comes only from the Open-Meteo client: none without its data", lambda: overlay_none() and forecast_rain(True, 0.0) > 1.9)


def capacity():
    m = tm.ThermalModel(TP.from_config({c.CONF_HEAT_PUMP_MAX_POWER: 4.0}))
    env = {-4: [m.compute_cop(-12.0) * 3.0, 99]}
    o = NS(_config=EC.from_mapping({c.CONF_CAPACITY_CURVE_ENABLED: True}), _thermal_params=m.params)
    stub = NS(_ctx=o, _learned=NS(capacity_envelope=env), _thermal_model=m)
    caps = co.HeatPumpOptimizerCoordinator._capacity_caps(stub, np.array([-11.0, 5.0]))
    return bool(caps is not None and abs(caps[0] - 3.0) < 0.01 and caps[1] == 4.0)


C("d1887c22d6", "a learned envelope caps the plan at the delivered heat in that temperature bucket", capacity)


def envelope_learns():
    from heatpump_optimizer import thermal_learning as tl
    p = TP.from_config({c.CONF_HEAT_PUMP_MAX_POWER: 4.0})
    m = tm.ThermalModel(p)
    lr = NS(capacity_envelope={}, _ports=NS(
        config=lambda: EC.from_mapping({c.CONF_CAPACITY_CURVE_ENABLED: True}), params=lambda: p, model=lambda: m,
        state=lambda: tm.ThermalState(outdoor_temperature=-12.0), measured_power=lambda: 4.0, commanded_power=lambda: 4.0))
    tl.ThermalLearning._fold_capacity(lr, 2.0, 7.5)
    return list(lr.capacity_envelope) == [-4] and lr.capacity_envelope[-4][0] > 0


C("d1887c22d6", "the envelope learns the heat delivered, per outdoor-temperature bucket", envelope_learns)

# ---- thermal model zones
TZ = "O/thermal_model_zones/§/"


def any_zone_value():
    return all(ec.two_zone_from_config({k: 1.0}) for k in ec.TWO_ZONE_FIELDS) and not ec.two_zone_from_config({})


C("610661d0ce", "automatic: any saved zone value turns two-zone on, and no value turns it off", lambda: (
    any_zone_value() and ec.two_zone_from_config({k: 0.0 for k in ec.TWO_ZONE_FIELDS})))


def step(cfg, power=2.0, n=8, outdoor=-5.0, solar=0.0, **state):
    m = tm.ThermalModel(TP.from_config(cfg))
    st = tm.ThermalState(**state)
    for _ in range(n):
        st = m.simulate_step(st, power, outdoor, solar_radiation=solar, dt_hours=0.25)
    return st


ON = {c.CONF_TWO_ZONE_MODE: "on"}


def drift(k):
    st = step({**ON, c.CONF_INTER_ZONE_TRANSFER: k}, power=0.0, outdoor=20.0, upper_floor_temperature=18.0,
              lower_floor_temperature=24.0, slab_temperature=24.0, room_temperature=18.0)
    return st.lower_floor_temperature - st.upper_floor_temperature


C("b76b9aac7a.1", "the setting sets how much heat moves between the floors", lambda: drift(1.0) < drift(0.1))
C("f13ce42165.1", "a higher value: a warm floor warms the other more", lambda: (
    (lambda up: up(1.0) > up(0.1))(lambda k: step({**ON, c.CONF_INTER_ZONE_TRANSFER: k}, power=0.0, outdoor=20.0,
     upper_floor_temperature=18.0, room_temperature=18.0, lower_floor_temperature=24.0, slab_temperature=24.0).upper_floor_temperature)))


def single_ignores(key, a, b):
    off = {c.CONF_TWO_ZONE_MODE: "off"}
    return step({**off, key: a}).room_temperature == step({**off, key: b}).room_temperature


def zoned_uses(key, a, b):
    x, y = step({**ON, key: a}), step({**ON, key: b})
    return (x.upper_floor_temperature, x.lower_floor_temperature) != (y.upper_floor_temperature, y.lower_floor_temperature)


for _uid, _key, _a, _b in (("06c4ddad7b.5", c.CONF_LOWER_FLOOR_HEAT_LOSS, 0.05, 0.4),
                           ("06c4ddad7b.6", c.CONF_LOWER_FLOOR_THERMAL_MASS, 4.0, 15.0),
                           ("06c4ddad7b.7", c.CONF_UPPER_FLOOR_HEAT_LOSS, 0.05, 0.4),
                           ("06c4ddad7b.8", c.CONF_UPPER_FLOOR_THERMAL_MASS, 2.0, 12.0)):
    C(_uid, "changes a two-zone simulation and not a single-zone one",
      lambda k=_key, a=_a, b=_b: single_ignores(k, a, b) and zoned_uses(k, a, b))


def loss_drop(key, field, v):
    return -getattr(step({**ON, key: v, c.CONF_INTER_ZONE_TRANSFER: 0.05}, power=0.0, outdoor=-15.0, n=4), field)


C("9a15eb4148.1", "lower-floor loss coefficient: larger loses heat faster", lambda: (
    loss_drop(c.CONF_LOWER_FLOOR_HEAT_LOSS, "lower_floor_temperature", 0.4) > loss_drop(c.CONF_LOWER_FLOOR_HEAT_LOSS, "lower_floor_temperature", 0.05)))
C("68bbb8746a.1", "upper-floor loss coefficient: larger loses heat faster", lambda: (
    loss_drop(c.CONF_UPPER_FLOOR_HEAT_LOSS, "upper_floor_temperature", 0.4) > loss_drop(c.CONF_UPPER_FLOOR_HEAT_LOSS, "upper_floor_temperature", 0.05)))
C("7eb641bbe2.1", "lower floor: more mass per degree cools slower, and heat reaches it through a slab", lambda: (
    loss_drop(c.CONF_LOWER_FLOOR_THERMAL_MASS, "lower_floor_temperature", 20.0) < loss_drop(c.CONF_LOWER_FLOOR_THERMAL_MASS, "lower_floor_temperature", 4.0)
    and step(ON, n=1).slab_temperature != step(ON, n=1, power=0.0).slab_temperature))
C("331f6fa977.1", "upper floor: more mass per degree cools slower, and heat reaches it directly", lambda: (
    loss_drop(c.CONF_UPPER_FLOOR_THERMAL_MASS, "upper_floor_temperature", 20.0) < loss_drop(c.CONF_UPPER_FLOOR_THERMAL_MASS, "upper_floor_temperature", 2.0)
    and step(ON, n=1).upper_floor_temperature > step(ON, n=1, power=0.0).upper_floor_temperature))
C("d6649d6d35.1", "default upper mass is below the slab's and the upper zone responds faster to heat", lambda: (
    c.DEFAULT_UPPER_FLOOR_THERMAL_MASS < c.DEFAULT_SLAB_THERMAL_MASS and (lambda on, off: (
        on.upper_floor_temperature - off.upper_floor_temperature) > (on.lower_floor_temperature - off.lower_floor_temperature))(step(ON, n=2), step(ON, n=2, power=0.0))))


def solar(v):
    return tm.ThermalModel(TP.from_config({c.CONF_SOLAR_ORIENTATION_FACTOR: v, c.CONF_WINDOW_AREA: 15.0})).compute_solar_gain(500.0)


C("133dc6d6a5.1", "the orientation factor scales the solar gain of the windows", lambda: abs(solar(0.5) - 0.5 * solar(1.0)) < 1e-9 and solar(1.0) > 0)
C("ecf6e0a120.1", "1.0 is the full gain and lowering it lowers the gain", lambda: solar(1.0) > solar(0.6) > solar(0.2) and row(c.CONF_SOLAR_ORIENTATION_FACTOR).widget.config["max"] == 1.0)


def area(r):
    p = TP.from_config({**ON, c.CONF_UPPER_FLOOR_AREA_RATIO: r})
    return {z.group_id if hasattr(z, "group_id") else i: z.area_share for i, z in enumerate(zone_groups.legacy_zone_groups(p))}


C("12499569b3.1", "the ratio is the upper floor's share of floor area", lambda: abs(list(area(0.7).values())[0] - 0.7) < 1e-9)
C("1e8700b887.1", "0.5 gives two equal floor shares", lambda: len(set(round(v, 9) for v in area(0.5).values())) == 1 and len(area(0.5)) == 2)

# ---- modbus pre-fill
PF = "O/modbus_prefill/"


def prefill_mapped():
    empty = device_prefill.resolve_with_fallback([])
    return not empty.roles and not modbus_prefill.infer(modbus_prefill.snapshot(FakeHass().states.get, modbus_prefill.candidates("zz")), {})


C("8872a6b1b5", "nothing is read when no source maps: unknown prefix and empty device give no suggestions", prefill_mapped)


def rec(eid, platform="unknown_brand", key=None, name="Outdoor temperature", unit="°C", dc="temperature"):
    return device_prefill.EntityRecord(platform=platform, unique_id=eid, entity_id=eid, original_name=name, translation_key=key,
                                       device_class=dc, unit=unit, state_class=None)


def disclaim(recs):
    return device_prefill.disclaimer(device_prefill.resolve_with_fallback(recs), {})


C("17d18ef69b.1", "a role read from a name is listed under name_matched", lambda: (
    "sensor.p_outdoor_temperature" in disclaim([rec("sensor.p_outdoor_temperature")])["name_matched"]))
C("04f6af7c26", "suggestions come from names/definitions, needing no reading of the unit", lambda: (
    bool(device_prefill.resolve_with_fallback([rec("sensor.p_outdoor_temperature")]).roles)))
def published():
    table, signature, sep = device_prefill._SOURCES["tuya_heat_pump"]
    pairs = {("sensor", "fault_description")} | {pair for group in signature for pair in group}
    return disclaim([rec(f"{d}.p_{k}", platform="tuya_heat_pump", name=k, unit=None, dc=None) for d, k in pairs])


C("fba7933b54.1", "a role read from a published definition is listed under its source", lambda: (
    (lambda d: "tuya_heat_pump" in d["matched_sources"] and "sensor.p_fault_description" not in d["name_matched"])(published())))


def found_text():
    out = {f"sensor.hp_outdoor_air_temperature": FakeState("3", unit="°C")}
    n = modbus_prefill.notes(modbus_prefill.snapshot(FakeHass(out).states.get, modbus_prefill.candidates("hp")))
    return n["found"] == "1"


C("58d9bef27f.1", "the page reports how many entities were read", found_text)


def windows_on():
    upd = cf.dhw_windows_save_updates({c.CONF_DHW_WINDOWS: "06:00-08:00"}, {c.CONF_DHW_ENABLED: False}, explicit=True)
    return upd.get(c.CONF_DHW_ENABLED) is True


C("e8926e37b0", "saving a hot water time frame turns hot water planning on", windows_on)


def fault_suggest(cur):
    key = c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES
    got = modbus_prefill.infer({key: ("sensor.fd", "OK")}, cur)
    return got.get(key)


C("d41c5ae946.1", "the fault description sensor is suggested only while the slot is empty", lambda: (
    fault_suggest({}) == ["sensor.fd"] and fault_suggest({c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.x"]}) is None))


def kept_for_diag():
    log = fault_log.Log(0)
    fault_log.note(log, 100, "E12")
    fault_log.note(log, 160, None)
    entry = FakeEntry(data={}, entry_id="fl")
    fault_log._RECORDS[entry] = NS(log=log, entities=["sensor.fd"])
    v = fault_log.diagnostics_view(entry)
    e = v["episodes"][0]
    return e["code"] == "E12" and e["seconds"] == 60 and bool(e["start"] and e["end"]) and "fault_log" in [row_[0] for row_ in diagnostics._VIEWS]


C("a772085c8a.1", "each fault's code, start and end are in the diagnostics download section", kept_for_diag)

# ---- factory reset
FR = "O/factory_reset/D"
R("2b99eee362", "b4", FR, "listed wiring is kept, settings and tank volumes are dropped")
R("2b99eee362", "b4", FR, "learned COP, hot water, defrost, curve, comfort, accuracy, room source are voided")
R("f54fe98e80", "b4", FR, "listed wiring is kept, settings and tank volumes are dropped")
R("dda99d9ff7", "b4", FR, "reset takes an undo snapshot first, keeps mode and ledger, reloads the entry")
R("b5451dc261", "b4", FR, "reset takes an undo snapshot first, keeps mode and ledger, reloads the entry")
C("3408527ab2", "scope offers settings, learned values and both", lambda: (
    len(next(v for k, v in cf._FACTORY_RESET_SCHEMA.schema.items() if str(k) == "scope").config["options"]) == 3), "value")

# ---- assistant
R("75f29820d8", "b4", "O/assistant/dd/ai_task_entity", "the chosen AI Task entity receives exactly the shown text")


def shower(flow):
    o = NS(_ctx=NS(_thermal_params=TP.from_config({c.CONF_DHW_TANK_VOLUME: 200.0, "dhw_enabled": True}),
                   _current_state=NS(dhw_shown=lambda d: 55.0), _config=NS(shower_flow_lpm=flow)))
    return co.HeatPumpOptimizerCoordinator._dhw_mixed_water(o)


C("27fde3e455.1", "shower flow changes only the shower minutes on the mixed-water figure", lambda: (
    shower(6.0)["litres_40c"] == shower(12.0)["litres_40c"] and abs(shower(6.0)["shower_minutes"] - 2 * shower(12.0)["shower_minutes"]) < 0.2
    and TP.from_config({c.CONF_SHOWER_FLOW_LPM: 30.0}) == TP.from_config({c.CONF_SHOWER_FLOW_LPM: 6.0})))
C("97c19c65a0.1", "circulation starts the lead minutes before a time frame", lambda: (
    (lambda ps_, w: ps_.vvc_should_run(NOW.replace(hour=5, minute=45), w, 30)[0] and not ps_.vvc_should_run(NOW.replace(hour=5, minute=15), w, 30)[0])(
        __import__("heatpump_optimizer.pump_schedule", fromlist=["x"]), dhw_schedule.parse_windows("06:00-08:00"))))


def ext_active(min_rise):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, min_rise_c_per_h=min_rise))
    for i in range(6):
        st = d.update(eh.ExternalHeatObservation(now=NOW + timedelta(minutes=30 * i), dhw_temp=30 + 1.0 * i, measured_power_kw=0.0))
    return st.active


C("81454671c9.1", "a higher minimum rise stops a slower warming from triggering", lambda: ext_active(1.5) and not ext_active(3.0))

# ---- zone groups


def editor(stored=None):
    f, entry = fl._make_flow("options", stored={"tibber_token": "x", **(stored or {})})
    return f, entry


def a_zone(label="a"):
    return {zone_flow.FIELD_LABEL: label, zone_flow.FIELD_EMITTER: "direct", zone_flow.FIELD_AREA: 30.0, zone_flow.FIELD_LOSS: 1.0}


def stored_two():
    answers = (zone_flow.ZoneAnswer(label="a"), zone_flow.ZoneAnswer(label="b"))
    return zone_flow.build_groups(answers, {}, TP.from_config({}))


def remove_all():
    f, entry = editor({c.CONF_ZONE_GROUPS: stored_two()})
    run(f.async_step_zone_groups(None))
    got = {}

    async def fin(self, write, ui):
        got.update(write)
        return {"type": "menu"}

    with mock.patch.object(zone_flow._OptionsEditor, "finish", fin):
        run(f.async_step_zone_groups({zone_flow.FIELD_PICK: zone_flow.PICK_CLEAR}))
    return got == {c.CONF_ZONE_GROUPS: None}


C("31a0400ba4.1", "removing all zones clears the stored list (back to one/two-zone)", remove_all)


def nothing_until_save():
    f, entry = editor()
    run(f.async_step_zone_groups(None))
    run(f.async_step_zone_groups({zone_flow.FIELD_PICK: zone_flow.PICK_ADD}))
    run(f.async_step_zone_group(a_zone()))
    return not entry.options and not f.hass.config_entries.updated


C("1ee23ca079.1", "adding a zone writes nothing before the save choice", nothing_until_save)


def built(**second):
    ans = (zone_flow.ZoneAnswer(label="a", area_m2=40.0), zone_flow.ZoneAnswer(label="b", area_m2=20.0, **second))
    return zone_flow.build_groups(ans, {}, TP.from_config({}))


def scaled(k):
    ans = tuple(zone_flow.ZoneAnswer(label=n, area_m2=a * k) for n, a in (("a", 40.0), ("b", 20.0)))
    return zone_flow.build_groups(ans, {}, TP.from_config({}))


def nums(groups, key):
    arr = zone_groups.zone_arrays(zone_groups.deserialize_zone_groups(groups))
    got = arr.c_air if key == "c_air" else getattr(arr, key)
    return [round(float(v), 6) for v in got]


C("dea1ac71aa.1", "scaling every area leaves area and loss shares unchanged", lambda: (
    nums(scaled(1), "c_air") == nums(scaled(3), "c_air") and nums(scaled(1), "ua_share") == nums(scaled(3), "ua_share")))
C("de5f573d3a.1", "only area proportions count in what the model loads", lambda: all(
    nums(scaled(1), k) == nums(scaled(3), k) for k in ("c_air", "ua_share", "emitter_share", "solar_share")))
C("5ddc1f3291.1", "a zone with no emitter gets no emitter share of the heat", lambda: built(emitter=zone_flow.EMITTER_NONE)[1]["emitter_share"] == 0.0
  and built()[1]["emitter_share"] > 0)
C("e7024cdf53.1", "loss factor is per square metre: 1 loses in proportion to area, 1.5 half as much again", lambda: (
    (lambda one, odd: abs(one[0] / one[1] - 2.0) < 1e-3 and abs(odd[0] / odd[1] - 2.0 / 1.5) < 1e-3)(
        nums(built(), "ua_share"), nums(built(loss_factor=1.5), "ua_share"))))
R("66469dadbd", "b4", "O/setup_check/D", "submit writes nothing and opens the pages concerned")


# ---- options errors
def token(verdict):
    async def v(h, t):
        return verdict

    with mock.patch.object(cf, "validate_tibber_token", v):
        return run(cf.tibber_token_error(FakeHass(), "t"))


C("67dc82218c.1", "a token Tibber refuses yields this error", lambda: token("invalid_auth") == "invalid_tibber_token" and token("ok") is None)
C("13ac0d178c.1", "an unreachable Tibber yields cannot_connect", lambda: token("cannot_connect") == "cannot_connect")


def price_err(state):
    states = {"sensor.p": state} if state is not None else {}
    return cf.price_entity_error(FakeHass(states), {c.CONF_PRICE_ENTITY: "sensor.p"}, {})


C("90527973b4.1", "a missing or unavailable price sensor is refused as empty", lambda: (
    price_err(None) == "price_entity_empty" and price_err(FakeState("unavailable")) == "price_entity_empty"))
C("1a3202cb8a.1", "a sensor with no price series is refused", lambda: price_err(FakeState("1.0")) == "price_entity_no_series")
C("8ace939746.1", "comma-separated 24 h frames parse; other text refused", lambda: (
    len(dhw_schedule.parse_windows("06:00-08:30, 17:00-22:00")) == 2 and dhw_schedule.spec_problem("6am-8am") is not None))
C("7b1b5c03ad.1", "a frame under the stated minimum is refused, at it accepted", lambda: (
    dhw_schedule.spec_problem("06:00-06:10") == "dhw_window_too_short" and dhw_schedule.spec_problem("06:00-06:15") is None))
C("784d516ebe.1", "an off-grid start is first in force at the next quarter; on-grid from its quarter", lambda: (
    (lambda w, q: not dhw_schedule.hour_in_windows(6.0, w) and dhw_schedule.hour_in_windows(6.25, w) and dhw_schedule.hour_in_windows(6.0, q))(
        dhw_schedule.parse_windows("06:10-07:00"), dhw_schedule.parse_windows("06:00-07:00"))))


def off_blocks():
    got = quiet_windows.step_actions(datetime(2026, 1, 15, 12, tzinfo=UTC), 2, 0.25, None, "11:00-14:00")
    return [int(v) for v in got] == [quiet_windows.ACTION_OFF] * 2


C("bdacf064e3", "steps inside an off window are planned off", off_blocks)
R("bdacf064e3", "b4", "options/error/dhw_windows_overlap_off", "an overlap with an off window is refused, a clear one accepted")
R("0ce80e2986", "b4", "options/error/freq_control_needs_number", "control without a number entity refused")
R("b6bf7ad398", "b4", "options/error/freq_control_needs_modulating", "an on/off compressor cannot be frequency controlled")


def named_place_exists():
    step_ = json.loads((Path(c.__file__).parent / "strings.json").read_text())["options"]["step"]
    titles = {p.get("title") for p in step_.values()} | {v for p in step_.values() for v in p.get("menu_options", {}).values()}
    return "House and heating system" in titles


C("b6bf7ad398", "the menu or page the text names, House and heating system, exists", named_place_exists, "value")
C("2083b28774", "an empty or reversed range teaches the map nothing and is refused", lambda: (
    freq_decile(50.0, 60, 60) == [] and freq_decile(50.0, 80, 40) == []
    and cf._freq_range_errors({cf._FREQ_RANGE[0][0]: 80, cf._FREQ_RANGE[1][0]: 40}, {}) != {}))
C("5e26391ac9", "the probes the flow error asks for are set on the heat pump page and clear it", lambda: (
    {row(c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY).step, row(c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY).step} == {"entities_pump"}
    and not flow_meter.needs_probes({k: "sensor.x" for k in flow_meter.FLOW_HEAT_KEYS}, {})
    and not flow_meter.needs_probes({}, {})))
R("bfc2a323e0", "b4", "options/error/cop_entity_needs_power", "COP sensor needs power meter or heat meter")
R("9598c4ed3d", "b4", "options/error/house_flow_meter_needs_probes", "house flow sensor needs both house probes")
R("fa2895f667", "b4", "options/error/house_flow_meter_direct_slab", "refused where a circuit bypasses the valve")


def short_silent():
    from heatpump_optimizer import silent_mode
    got = silent_mode.compose(None, {c.CONF_SILENT_MODE_WINDOWS: "06:05-06:10"}, datetime(2026, 1, 15, 6, tzinfo=UTC), 4, 0.25, 4.0)
    return got is None and dhw_schedule.MIN_WINDOW_MINUTES == 15


C("7222e27e51.1", "a frame shorter than a plan step can fall between steps and cap nothing", short_silent)


def start_warning(minimum):
    from heatpump_optimizer import setpoint_check
    got = {}
    p = TP.from_config({c.CONF_DHW_SETPOINT: 55.0, c.CONF_DHW_MIN_TEMP: minimum, c.CONF_DHW_TANK_VOLUME: 200.0})
    cfg = {c.CONF_DHW_HYSTERESIS_ENTITY: "sensor.h"}
    with mock.patch.object(setpoint_check, "set_issue", lambda h, i, on, **k: got.update(on=on)):
        setpoint_check._dhw_start(FakeHass({"sensor.h": FakeState("10", unit="K")}), cfg,
                                  dataclasses.replace(p, dhw_enabled=True))
    return got["on"]


C("c29ac6dc6a", "a hot-water minimum above target minus hysteresis raises the warning, below it not",
  lambda: start_warning(48.0) is True and start_warning(40.0) is False)

SIL = {c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", c.CONF_HEAT_PUMP_MIN_POWER: 3.0, c.CONF_HEAT_PUMP_MAX_POWER: 4.0,
       c.CONF_COMPRESSOR_MODULATION: "on_off"}


def sil_err(**kw):
    return set(cf._silent_schedule_errors({**SIL, **kw}, {}).values())


C("2989a10797.1", "fraction 1.0 with a schedule is refused; a lower one or no schedule is accepted", lambda: (
    sil_err(**{c.CONF_SILENT_MODE_FRACTION: 1.0}) == {"silent_mode_fraction_uncapped"}
    and not sil_err(**{c.CONF_SILENT_MODE_FRACTION: 0.8})
    and not sil_err(**{c.CONF_SILENT_MODE_FRACTION: 1.0, c.CONF_SILENT_MODE_WINDOWS: ""})))
C("14d6104462.1", "under-floor refusal clears by more power, a lower minimum, or no schedule", lambda: (
    sil_err(**{c.CONF_SILENT_MODE_FRACTION: 0.6}) == {"silent_mode_under_floor"}
    and not sil_err(**{c.CONF_SILENT_MODE_FRACTION: 0.8})
    and not sil_err(**{c.CONF_SILENT_MODE_FRACTION: 0.6, c.CONF_HEAT_PUMP_MIN_POWER: 2.0})
    and not sil_err(**{c.CONF_SILENT_MODE_FRACTION: 0.6, c.CONF_SILENT_MODE_WINDOWS: ""})))


def disinf(**submit):
    return run(cf.HeatPumpOptimizerOptionsFlow._disinfection_errors(None, submit, {}))


C("1ef9853beb", "control without a switch is refused; a switch or observe clears it", lambda: (
    disinf(**{c.CONF_DHW_DISINFECTION_MODE: "control"}) != {}
    and not disinf(**{c.CONF_DHW_DISINFECTION_MODE: "control", c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.a"})
    and not disinf(**{c.CONF_DHW_DISINFECTION_MODE: "observe"})))
C("4ddaac89b6", "the example rule parses, two lines are two rules, other text is refused", lambda: (
    grid_fee.spec_problem("Nov-Mar Mon-Fri 06:00-22:00 = 0.25", "SEK") is None
    and len(grid_fee.parse_rules("= 0.1\nSat = 0.2")) == 2 and grid_fee.spec_problem("hello", "SEK") == "invalid_grid_fee_rules"))
R("37ca8f3b49", "b4", "options/error/cop_map_invalid", "space, tab, semicolon parse; other text refused")
C("04ac4f219f", "a negative rate is refused, zero accepted", lambda: (
    grid_fee.spec_problem("= -0.1", "SEK") == "grid_fee_rules_negative" and grid_fee.spec_problem("= 0", "SEK") is None))
C("3e08ff13ab", "25 is refused for SEK and EUR, a tens-of-units fee accepted for HUF and JPY, 0.25 fine", lambda: (
    all(grid_fee.spec_problem("= 25", x) == "grid_fee_rules_implausible" for x in ("SEK", "EUR"))
    and grid_fee.spec_problem("= 0.25", "SEK") is None and all(grid_fee.spec_problem("= 30", x) is None for x in ("HUF", "JPY"))))
C("0ef8ad7584", "unreadable month text is refused, ranges accepted", lambda: (
    not grid_fee.valid_months_spec("xx") and grid_fee.valid_months_spec("Nov-Mar")))
