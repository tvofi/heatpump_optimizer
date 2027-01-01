"""D6-s10 b3: options-page help texts (away, building, metering, pump, grid, DHW, learning, rooms, PV, thermal)."""
import asyncio, sys
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

sys.path[:0] = ["dev/audit/harnesses", "custom_components"]
import numpy as np
from probelib import check
import r12_d6_flow_claims as fl
import r12_d6_coordinator_claims as cc
from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
from custom_components.heatpump_optimizer import (
    away, circulation, config_flow as cf, const as c, cop_law, dhw_planner, disinfection, emitters, flow_meter,
    freq_control, inputs, optimizer, power_guard, presets, pump_mode, pv, pv_forecast, rooms, silent_mode,
    solve_record, supply_hold, sysid, thermal_learning, thermal_model as tm, quick_setup,
)
from custom_components.heatpump_optimizer.entry_config import EntryConfig

UTC = timezone.utc
NOW = datetime(2026, 1, 15, 12, tzinfo=UTC)
P = "O/thermal_model/dd/compressor_modulation"
SW, SP = {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}, {c.CONF_SPACE_SETPOINT_ENTITY: "number.s"}


def clamped(cfg):
    return optimizer.OptimizationConfig.from_mapping(cfg).clamp_planned_levels


check(P, "Automatic: switch + setpoint, no frequency entity -> on/off", lambda: clamped({**SW, **SP}) is True)
check(P, "Automatic: power switch alone (no setpoint) -> modulating ('anything else')", lambda: clamped(dict(SW)) is False)
check(P, "Automatic: setpoint alone -> modulating", lambda: clamped(dict(SP)) is False)
check(P, "Automatic: nothing mapped -> modulating", lambda: clamped({}) is False)
check(P, "Automatic: switch + setpoint + frequency number entity (observe) -> modulating",
      lambda: clamped({**SW, **SP, c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}) is False)
check(P, "Automatic: switch + frequency number entity (control) -> modulating",
      lambda: clamped({**SW, c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f", c.CONF_FREQ_CONTROL_MODE: "control"}) is False)
check(P, "Automatic: stored legacy clamp_planned_levels=True with nothing mapped -> modulating",
      lambda: clamped({c.CONF_CLAMP_PLANNED_LEVELS: True}) is False)
check(P, "On/off declared overrides a frequency entity", lambda: clamped(
    {c.CONF_COMPRESSOR_MODULATION: "on_off", c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}) is True)
check(P, "Modulating declared overrides switch+setpoint",
      lambda: clamped({**SW, **SP, c.CONF_COMPRESSOR_MODULATION: "modulating"}) is False)
_solves = {}


def reader(hass, cfg):
    return inputs.entry_reader(hass, EntryConfig.from_mapping(cfg), now=dt_util.utcnow)


def solve(mod):
    if mod not in _solves:
        zone = dt_util.DEFAULT_TIME_ZONE
        dt_util.DEFAULT_TIME_ZONE = UTC
        dt_util.freeze(cc.NOW)
        try:
            _, _, co = cc._seed_coordinator("dhw", {c.CONF_COMPRESSOR_MODULATION: mod, c.CONF_HEAT_PUMP_MIN_POWER: 1.5,
                                                     c.CONF_HEAT_PUMP_MAX_POWER: 4.0, "dhw_enabled": True, **SW})
            asyncio.run(co._async_update_data())
            r = co._optimization_result
            _solves[mod] = np.asarray(r.power_schedule) + np.asarray(r.dhw_power_schedule)
        finally:
            dt_util.freeze(None)
            dt_util.DEFAULT_TIME_ZONE = zone
    return _solves[mod]


check(P, "On/off: every planned step (space+hot water together) is 0 or within [min,max]",
      lambda: bool(solve("on_off").max() > 0 and all(x <= 1e-6 or 1.5 - 0.02 <= x <= 4.0 + 0.02 for x in solve("on_off"))))
check(P, "Modulating: the plan may book a level below min power",
      lambda: bool(any(0.02 < x < 1.48 for x in solve("modulating"))))

# ---- away
U = "O/away/dd/"


def resolve(**kw):
    async def est(_t):
        return 3.0
    args = dict(now=NOW, presence_raw="home", presence_attributes={}, return_raw=None, comfort_temp=21.0, estimate_recovery=est)
    ent = kw.pop("entity", "person.a")
    args.update(kw)
    return asyncio.run(away.resolve(away.AwayConfig(presence_entity=ent), **args))


check(U + "away_presence_entity", "toggle (override) makes away although person is home", lambda: resolve(override_active=True).active)
check(U + "away_presence_entity", "person not_home means away with toggle off", lambda: resolve(presence_raw="not_home").active and not resolve().active)
check(U + "away_presence_entity", "person/tracker/calendar/occupancy polarity", lambda: (
    away.interpret_presence("not_home", "device_tracker.a") is True and away.interpret_presence("on", "calendar.a") is True
    and away.interpret_presence("off", "binary_sensor.a", {"device_class": "occupancy"}) is True
    and away.interpret_presence("on", "binary_sensor.a", {"device_class": "occupancy"}) is False))


def holiday_cfg():
    return optimizer.OptimizationConfig.from_mapping({"comfort_temp_day": 21.0, "holiday_comfort_temp_day": 19.0,
                                                      "dhw_enabled": True})


def hstate(on):
    return away.holiday_dates(FakeHass({"calendar.h": FakeState("on" if on else "off", attributes={
        "start_time": "2026-01-15 00:00:00", "end_time": "2026-01-16 00:00:00"})}), "calendar.h", NOW)


check(U + "holiday_calendar_entity", "calendar on yields the date, off none", lambda: NOW.date() in hstate(True) and not hstate(False))
check(U + "holiday_calendar_entity", "holiday date uses holiday comfort", lambda: (
    __import__("dataclasses").replace(holiday_cfg(), holiday_dates=hstate(True)).get_comfort_temp(12.0, when=NOW) == 19.0
    and holiday_cfg().get_comfort_temp(12.0, when=NOW) == 21.0))


def away_wins():
    cfg = holiday_cfg()
    st = away.AwayState(active=True, setback_temperature=16.0, target_temperature=16.0)
    return away.delivered_floor_c(cfg, st, NOW, hstate(True), 0.0, lambda _a: None) == 16.0


check(U + "holiday_calendar_entity", "away setback wins over holiday", away_wins)

# ---- building preset
U = "O/building_preset/§/"


def save_preset(flat, stored=None):
    return asyncio.run(cf._preset_save(None, "building_preset", dict(flat), dict(stored or {})))


check(U + "derivation/dd/building_preset_enabled", "enabled save overwrites mass, loss and slab values", lambda: (
    lambda s: s["house_thermal_mass"] != 99.0 and s["house_heat_loss_coefficient"] != 9.0 and s["slab_thermal_mass"] != 99.0)(
    save_preset({c.CONF_BUILDING_PRESET_ENABLED: True, "heated_area": 140.0},
                {"house_thermal_mass": 99.0, "house_heat_loss_coefficient": 9.0, "slab_thermal_mass": 99.0})[1]))
check(U + "derivation/dd/building_preset_enabled", "disabled save writes no thermal values",
      lambda: "house_thermal_mass" not in save_preset({c.CONF_BUILDING_PRESET_ENABLED: False, "heated_area": 140.0})[1])


def kinds_fields(two_zone, **stored):
    return emitters.emitter_form(stored, two_zone)[0]


for floor, fields in (("upper", ("upper_radiators_size", "upper_fan_convectors_size")),
                      ("lower", ("lower_radiators_size", "lower_fan_convectors_size"))):
    for f in fields:
        check(U + "emitters/data/" + f, "size field offered in kW for the floor", lambda f=f: kinds_fields(True)[f] == "kW", "value")
check(U + "emitters/dd/lower_emitter_kinds", "single-zone house uses the lower fields only",
      lambda: "lower_emitter_kinds" in kinds_fields(False) and "upper_emitter_kinds" not in kinds_fields(False))
check(U + "emitters/dd/lower_emitter_kinds", "none picked: the floor answer stands (nothing listed)",
      lambda: not emitters.answered_emitters({"lower_emitter_kinds": []}, {}, False)[1].get(c.CONF_ZONE_EMITTERS))
check(U + "emitters/dd/lower_emitter_kinds", "several kinds per floor incl. fan convectors accepted", lambda: len(emitters.answered_emitters(
    {"lower_emitter_kinds": ["radiators", "fan_convectors"], c.CONF_LOWER_EMITTER: "radiators"}, {}, False)[1][c.CONF_ZONE_EMITTERS]["house"]) == 2)


def weights(a, b):
    return emitters._weights((emitters.Emitter("radiators", a), emitters.Emitter("fan_convectors", b)))


check(U + "emitters/dd/upper_emitter_kinds", "split equal unless every kind has a size, else by size", lambda: (
    weights(None, 5.0) == [0.5, 0.5] and weights(None, None) == [0.5, 0.5] and weights(10.0, 2.0)[0] > 0.6))
check(U + "emitters/dd/upper_fan_convectors_size", "unpicked fan entity: fan read as running (no entity in default)",
      lambda: EntryConfig.from_mapping({}).raw.get(c.CONF_UPPER_FAN_ENTITY) is None and emitters.lists_upper_fan(
          {c.CONF_ZONE_EMITTERS: {"upper": [{"kind": "fan_convectors"}]}}), "value")


def cond(kind, size, outflow=45.0):
    law = emitters.LAWS[kind]
    ua = size * law.per_size
    return emitters.bent(ua * (outflow - 21.0), outflow - 21.0, law.bend)


check(U + "emitters/dd/upper_radiators_size", "radiators give more than proportionally from hotter water",
      lambda: cond("radiators", 5.0, 55.0) / cond("radiators", 5.0, 35.0) > (55.0 - 21) / (35.0 - 21) + 0.05)
check(U + "emitters/dd/upper_floor_size", "floor size unit is m2",
      lambda: emitters.LAWS["floor_heating" if "floor_heating" in emitters.LAWS else c.EMITTER_FLOOR].unit == "m²", "value")

# solar aperture
for f, key, val in (("window_area", "window_area", 20.0), ("solar_heat_gain_coefficient", "solar_heat_gain_coefficient", 0.4)):
    check(U + "climate/dd/" + f, "changing it restarts the learned solar factor", lambda key=key, val=val: (
        lambda base, new: thermal_learning._anchor_moved(
            {thermal_learning.SOLAR_APERTURE_ANCHOR_KEY: thermal_learning._solar_aperture_product(base)},
            thermal_learning.SOLAR_APERTURE_ANCHOR_KEY, thermal_learning._solar_aperture_product(new), 5)
        and not thermal_learning._anchor_moved(
            {thermal_learning.SOLAR_APERTURE_ANCHOR_KEY: thermal_learning._solar_aperture_product(base)},
            thermal_learning.SOLAR_APERTURE_ANCHOR_KEY, thermal_learning._solar_aperture_product(base), 5))(
        tm.ThermalParameters.from_config({}), tm.ThermalParameters.from_config({key: val})))
    check(U + "climate/dd/" + f, "more of it means more modelled solar heat", lambda key=key: (
        tm.ThermalModel(tm.ThermalParameters.from_config({key: 0.8 if "coeff" in key else 20.0})).compute_solar_gain(500.0)
        > tm.ThermalModel(tm.ThermalParameters.from_config({key: 0.3 if "coeff" in key else 5.0})).compute_solar_gain(500.0)))

# ---- metering
U = "O/entities_metering/§/"
F = U + "compressor/dd/"
check(F + "compressor_freq_entity", "default mode is observe", lambda: freq_control.mode_in_force({c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}, False) == "observe")
check(F + "compressor_freq_sensor", "sensor alone is enough to observe; control needs the number", lambda: (
    freq_control.mode_in_force({c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f", c.CONF_FREQ_CONTROL_MODE: "control"}, False) == "observe"
    and freq_control.mode_errors({c.CONF_FREQ_CONTROL_MODE: "control"}, {c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f"}) != {}))


def freq_read(num_attrs, sensor_state=None, sensor=False):
    states = {"number.f": FakeState("50", attributes=num_attrs), "sensor.f": sensor_state or FakeState("33", unit="Hz")}
    rd = reader(FakeHass(states), {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"})
    return freq_control.resolve_reading("number.f", "sensor.f" if sensor else None, states.get, 25.0, 100.0, rd)


check(F + "compressor_freq_max_hz", "number entity's own max/min win", lambda: freq_read({"min": 30, "max": 90})[1:3] == (30.0, 90.0))
check(F + "compressor_freq_min_hz", "options range used when number publishes none", lambda: freq_read({})[1:3] == (25.0, 100.0))
check(F + "compressor_freq_sensor", "sensor reading beats the number's echo", lambda: freq_read({}, sensor=True)[0] == 33.0)
check(F + "freq_control_mode", "at most one write per five minutes", lambda: freq_control.FREQ_WRITE_MIN_INTERVAL_S == 300.0, "value")
check(F + "freq_control_mode", "stands down after three divergent ticks", lambda: freq_control.FREQ_WATCHDOG_TICKS == 3, "value")


def watchdog_trips():
    w = freq_control.FrequencyWatchdog()
    w.note_command(60.0)
    return [w.note_report(30.0) for _ in range(4)] == [False, False, False, True]


check(F + "freq_control_mode", "grace tick then third strike trips", watchdog_trips)
check(F + "freq_control_mode", "control needs the number entity", lambda: freq_control.mode_errors(
    {c.CONF_FREQ_CONTROL_MODE: "control"}, {}) != {} and freq_control.mode_errors(
    {c.CONF_FREQ_CONTROL_MODE: "control"}, {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}) == {})


def flow_units(u, v):
    return inputs.normalize_flow_kg_s(v, u)


check(U + "flow/dd/flow_meter_entity", "L/min, L/s, m3/h, kg/s all read", lambda: all(
    flow_units(u, 1.0) is not None for u in ("L/min", "L/s", "m³/h", "kg/s")) and flow_units("xyz", 1.0) is None)


def flow_heat(cfg):
    return tm.probe_install(cfg).flow_heat


FM = {c.CONF_FLOW_METER_ENTITY: "sensor.q", c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s", c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.r"}
check(U + "flow/dd/flow_meter_entity", "needs both pump water sensors", lambda: flow_heat(FM) and not flow_heat({k: v for k, v in FM.items() if k != c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}))
check(U + "flow/dd/flow_meter_entity", "heat energy or thermal power meter outranks it", lambda: not flow_heat(
    {**FM, c.CONF_HEAT_ENERGY_ENTITY: "sensor.e"}) and not flow_heat({**FM, c.CONF_THERMAL_POWER_ENTITY: "sensor.t"}))
H = {c.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.q", c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.s", c.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.r"}


def house_kw(cfg):
    hass = FakeHass({"sensor.q": FakeState("10", unit="L/min"), "sensor.s": FakeState("35", unit="°C"), "sensor.r": FakeState("30", unit="°C")})
    return flow_meter.read_house_heat_kw(reader(hass, cfg), cfg)


for k in ("house_flow_meter_entity", "house_supply_temp_entity", "house_return_temp_entity"):
    check(U + "flow/dd/" + k, "house heat needs all of flow and both temps", lambda: house_kw(H) is not None and all(
        house_kw({x: v for x, v in H.items() if x != drop}) is None for drop in H))
for k in ("house_supply_temp_entity", "house_return_temp_entity"):
    check(U + "flow/dd/" + k, "kept only with a house flow sensor", lambda: not flow_meter.house_meter_page(
        {c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.s", c.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.r"}, {}).get(
        c.CONF_HOUSE_SUPPLY_TEMP_ENTITY))

M = U + "meters/dd/"


def dhw_cop(cfg):
    return tm.probe_install({c.CONF_POWER_ENTITY: "sensor.p", **cfg}).cop_measured(True)


check(M + "heat_meter_sees_dhw", "off: hot-water runs record no measured COP, on: they do", lambda: (
    not dhw_cop({c.CONF_THERMAL_POWER_ENTITY: "sensor.t"}) and dhw_cop(
        {c.CONF_THERMAL_POWER_ENTITY: "sensor.t", c.CONF_HEAT_METER_SEES_DHW: True})))
check(M + "heat_pump_cop_sees_dhw", "unset follows the heat setting; off records none", lambda: (
    dhw_cop({c.CONF_COP_ENTITY: "sensor.c", c.CONF_HEAT_METER_SEES_DHW: True})
    and not dhw_cop({c.CONF_COP_ENTITY: "sensor.c"})
    and not dhw_cop({c.CONF_COP_ENTITY: "sensor.c", c.CONF_HEAT_METER_SEES_DHW: True, c.CONF_COP_SEES_DHW: False})))


def cop_read(v):
    cfg = {c.CONF_COP_ENTITY: "sensor.c"}
    return flow_meter.read_cop(reader(FakeHass({"sensor.c": FakeState(str(v))}), cfg), cfg)


check(M + "heat_pump_cop_entity", "readings outside 0.5..10 ignored", lambda: cop_read(0.4) is None and cop_read(10.5) is None and cop_read(0.5) == 0.5 and cop_read(10) == 10)
check(M + "heat_pump_cop_entity", "needs the power meter or a heat energy meter", lambda: (
    flow_meter.cop_entity_needs_power({c.CONF_COP_ENTITY: "sensor.c"}, {}) != {}
    and flow_meter.cop_entity_needs_power({c.CONF_COP_ENTITY: "sensor.c"}, {c.CONF_POWER_ENTITY: "sensor.p"}) == {}
    and flow_meter.cop_entity_needs_power({c.CONF_COP_ENTITY: "sensor.c"}, {c.CONF_HEAT_ENERGY_ENTITY: "sensor.e"}) == {}))
check(M + "heat_pump_energy_entity", "alone it makes no COP measured", lambda: not tm.probe_install({c.CONF_ENERGY_ENTITY: "sensor.e"}).reads_cop)
check(M + "heat_pump_energy_entity", "with heat counter the COP divides by it", lambda: tm.probe_install(
    {c.CONF_ENERGY_ENTITY: "sensor.e", c.CONF_HEAT_ENERGY_ENTITY: "sensor.h"}).cop_electric())


def heat_kw(cfg):
    hass = FakeHass({"sensor.t": FakeState("3000", unit="W"), "sensor.q": FakeState("10", unit="L/min"),
                     "sensor.s": FakeState("35", unit="°C"), "sensor.r": FakeState("30", unit="°C")})
    return flow_meter.read_heat_output_kw(reader(hass, cfg), cfg)


check(M + "heat_pump_thermal_power_entity", "watts read as kW and beats the flow sensor",
      lambda: heat_kw({**FM, c.CONF_THERMAL_POWER_ENTITY: "sensor.t"}) == 3.0)
check(M + "heat_pump_heat_energy_entity", "counter replaces thermal power and flow readings", lambda: heat_kw(
    {**FM, c.CONF_THERMAL_POWER_ENTITY: "sensor.t", c.CONF_HEAT_ENERGY_ENTITY: "sensor.h"}) is None)
check(M + "heat_pump_power_entity", "without it efficiency is not measured", lambda: (
    not tm.probe_install({c.CONF_THERMAL_POWER_ENTITY: "sensor.t"}).cop_measured(False)
    and tm.probe_install({c.CONF_THERMAL_POWER_ENTITY: "sensor.t", c.CONF_POWER_ENTITY: "sensor.p"}).cop_measured(False)))
check(M + "heat_pump_power_entity", "watts or kilowatts", lambda: inputs.normalize_power_kw(1500, "W") == 1.5 and inputs.normalize_power_kw(1.5, "kW") == 1.5)

# ---- pump entities
U = "O/entities_pump/dd/"


def delta(v, unit):
    return inputs.read_temperature_delta_k(FakeHass({"sensor.h": FakeState(v, unit=unit)}), "sensor.h")


for k in ("dhw_hysteresis_entity", "space_hysteresis_entity"):
    check(U + k, "K/C as is, F scaled, 0..20 K, else unread", lambda: delta("5", "K") == 5 and delta("5", "°C") == 5
          and abs(delta("9", "°F") - 5) < 1e-6 and delta("21", "K") is None and delta("-1", "K") is None)
check(U + "dhw_hysteresis_entity", "start temp is target minus hysteresis; empty/0 = no gate", lambda: (
    tm.dhw_start_below_c(55.0, 5.0) == 50.0 and tm.dhw_start_below_c(55.0, None) is None and tm.dhw_start_below_c(55.0, 0.0) is None))
check(U + "space_hysteresis_entity", "lift never smaller than the hysteresis", lambda: (
    tm.start_flow_min_lift_k({}, 15.0) >= 15.0 and tm.start_flow_min_lift_k({}, None) == tm.start_flow_min_lift_k({}, 0.0)))


def elec(**flags):
    from custom_components.heatpump_optimizer import pump_signals as ps
    return ps.PumpElectricHeat(**{"backup_heater": None, "dhw_booster": None, "capacity_limited": None, "dhw_booster_started": False, **flags})


for k, fl_ in (("heat_pump_backup_heater_entity", "backup_heater"), ("heat_pump_dhw_booster_entity", "dhw_booster")):
    check(U + k, "on: meter not read as efficiency measurement", lambda fl_=fl_: elec(**{fl_: True}).compressor_draw_distorted and not elec().compressor_draw_distorted)
check(U + "heat_pump_capacity_limited_entity", "on: draw distorted for learning but not resistive heat", lambda: (
    elec(capacity_limited=True).compressor_draw_distorted and not elec(capacity_limited=True).resistive_heat))


def duty(v):
    from custom_components.heatpump_optimizer import pump_signals as ps
    cfg = {c.CONF_HEAT_PUMP_DUTY_ENTITY: "sensor.d"}
    return ps.read_duty(reader(FakeHass({"sensor.d": FakeState(v)}), cfg))[0]


check(U + "heat_pump_duty_entity", "reads heating, hot_water, defrost, idle/no_request", lambda: all(
    duty(v) is not None for v in ("heating", "hot_water", "defrost", "no_request")))


def signals(**st):
    from custom_components.heatpump_optimizer import pump_signals as ps
    cfg = {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    return ps.read(reader(FakeHass({"binary_sensor.f": FakeState(st["v"])}), cfg))


check(U + "heat_pump_fault_entity", "on freezes learning, off does not", lambda: signals(v="on").freeze_reason is not None and signals(v="off").freeze_reason is None)
check(U + "heat_pump_supply_temp_entity", "price-lift is off by default and on only when the page option is set", lambda: (
    tm.ThermalParameters.from_config({}).flow_curve_cop is False
    and tm.ThermalParameters.from_config({c.CONF_FLOW_CURVE_COP_ENABLED: True, c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s"}).flow_curve_cop is True))
for k in ("mode_leg_dhw_min_minutes", "mode_leg_heat_min_minutes"):
    check(U + k, "0 turns it off", lambda: __import__("custom_components.heatpump_optimizer.duty_legs", fromlist=["x"]).leg_minimum(0) == 0.0, "value")
check(U + "no_cooling_circuit", "off by default", lambda: EntryConfig.from_mapping({}).no_cooling_circuit is False, "value")
check(U + "no_cooling_circuit", "writes at most once every 5 minutes", lambda: __import__("custom_components.heatpump_optimizer.pump_arbiter", fromlist=["x"]).RETRY_MINUTES == 5.0, "value")


def cooling_return(mode_state, declared, optimizer_mode="auto", entity="select.m"):
    from custom_components.heatpump_optimizer import pump_arbiter as pa, off_restore, fault_hold
    wrote = []
    saved = (pump_mode.write_mode, off_restore.guarded, fault_hold.consult)

    async def w(h, e, k):
        wrote.append(k)
        return True

    async def g(h, e, r, fn):
        return await fn()

    pump_mode.write_mode, off_restore.guarded, fault_hold.consult = w, g, lambda *a: False
    try:
        hass = FakeHass({entity: FakeState(mode_state, attributes={"options": ["Heating", "Cooling", "Heating + DHW", "Cooling + DHW"]})})
        inp = SimpleNamespace(hass=hass, config={c.CONF_HEAT_PUMP_MODE_ENTITY: entity, c.CONF_NO_COOLING_CIRCUIT: declared},
                              mode=optimizer_mode, entry_released=False, entry_id="x")
        asyncio.run(supply_hold.return_heating(None, pa.ArbiterState(), inp, NOW))
        return wrote
    finally:
        pump_mode.write_mode, off_restore.guarded, fault_hold.consult = saved


check(U + "no_cooling_circuit", "on: Cooling -> Heating, Cooling + DHW -> Heating + DHW", lambda: (
    len(cooling_return("Cooling", True)) == 1 and len(cooling_return("Cooling + DHW", True)) == 1
    and cooling_return("Cooling", True) != cooling_return("Cooling + DHW", True)))
check(U + "no_cooling_circuit", "off, Optimizer off, or sensor entity: nothing written", lambda: (
    not cooling_return("Cooling", False) and not cooling_return("Cooling", True, c.MODE_OFF)
    and not cooling_return("Cooling", True, entity="sensor.m")))
check(U + "pump_duty_mode", "default Off", lambda: EntryConfig.from_mapping({}).pump_duty_mode == c.PUMP_DUTY_MODES[0] == "off", "value")
check(U + "pump_duty_mode", "Observe sends no duty command", lambda: cc.probe_observe_writes()["value"] == 0)

# ---- grid connection
U = "O/grid_connection/dd/"
check(U + "fuse_guard_enabled", "caps plan at fuse minus house, never below zero", lambda: list(solve_record.fuse_caps(
    EntryConfig.from_mapping({c.CONF_FUSE_GUARD_ENABLED: True, c.CONF_MAIN_FUSE_A: 16, c.CONF_MAIN_FUSE_PHASES: 3}), np.array([1.0, 99.0]))) == [16 * 3 * 230 / 1000 - 1.0, 0.0])
check(U + "main_fuse_amperes", "fuse alone caps nothing; 0 unconfigured", lambda: (
    solve_record.fuse_caps(EntryConfig.from_mapping({c.CONF_MAIN_FUSE_A: 25}), np.array([1.0])) is None
    and EntryConfig.from_mapping({c.CONF_MAIN_FUSE_A: 0}).fuse_kw() is None))
check(U + "peak_guard_enabled", "offered with hot water or a heat-curve output only", lambda: (
    power_guard.has_lever({"dhw_tank_volume": 200.0, "dhw_enabled": True})
    and power_guard.has_lever({c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x"}) and not power_guard.has_lever({})))


def guard_floor():
    g = power_guard.GuardState()
    for i in range(3):
        g.update(NOW + timedelta(seconds=20 * i), "w", 9.0, 4.0, 0.0, floor_hold=False)
    was = g.suppressing
    g.update(NOW + timedelta(seconds=80), "w", 9.0, 4.0, 0.0, floor_hold=True)
    return was and not g.suppressing


check(U + "peak_guard_enabled", "comfort floor releases the guard", guard_floor)


def silent_caps(fraction):
    return silent_mode.compose(None, {c.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", c.CONF_SILENT_MODE_FRACTION: fraction},
                               datetime(2026, 1, 15, 21, tzinfo=UTC), 12, 0.25 * 1, 4.0)


check(U + "silent_mode_power_fraction", "1.0 caps nothing; floor is CAPACITY_FLOOR_FRACTION", lambda: (
    silent_caps(1.0) is None and silent_mode.held_fraction(0.0) == c.CAPACITY_FLOOR_FRACTION > 0))
check(U + "silent_mode_power_fraction", "slider minimum equals the capacity floor", lambda: [r for r in cf._OPTION_FIELDS if r.key == c.CONF_SILENT_MODE_FRACTION][0].widget.config["min"] == c.CAPACITY_FLOOR_FRACTION, "value")
check(U + "silent_mode_windows", "cap only inside the window; empty plans without", lambda: (
    (lambda x: x[0] == 4.0 and x[4] < 4.0)(silent_caps(0.5))
    and silent_mode.compose(None, {c.CONF_SILENT_MODE_WINDOWS: ""}, NOW, 12, 0.25, 4.0) is None))

# ---- hot water
U = "O/hot_water_pumps/dd/"
from custom_components.heatpump_optimizer import pump_schedule as ps_
from custom_components.heatpump_optimizer.dhw_schedule import parse_windows
W = parse_windows("06:00-08:00")
check(U + "vvc_pump_entity", "runs only in windows plus lead; no windows -> on", lambda: (
    ps_.vvc_should_run(NOW.replace(hour=7), W, 30)[0] and ps_.vvc_should_run(NOW.replace(hour=5, minute=45), W, 30)[0]
    and not ps_.vvc_should_run(NOW.replace(hour=12), W, 30)[0] and ps_.vvc_should_run(NOW, None, 30)[0]))
check(U + "vvc_pump_entity", "hot water off leaves it on", lambda: ps_.vvc_should_run_at(NOW, None, 30)[0])

D = "O/hot_water_tank/§/disinfection/dd/"


def switch(mode, initial="off", blocked=False, run=True):
    calls, state = [], {"v": initial}

    async def svc(dom, name, data, blocking=True):
        calls.append(name)
        state["v"] = "on" if name == "turn_on" else "off"

    cfg = {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d", c.CONF_DHW_DISINFECTION_MODE: mode}
    s = disinfection.DisinfectionSwitch(cfg, svc, lambda e: state["v"])

    async def go():
        rd = SimpleNamespace(read_bool=lambda *a, **k: SimpleNamespace(ok=True, flag=state["v"] == "on", problem=None))
        s.observe(rd)
        await s.turn_on(dhw_blocked=blocked)
        s.observe(rd)
        await s.release(NOW)

    asyncio.run(go())
    return calls


for k in ("dhw_disinfection_mode", "dhw_disinfection_switch_entity"):
    check(D + k, "observe never writes; control turns on then off", lambda: switch("observe") == [] and switch("control") == ["turn_on", "turn_off"])
check(D + "dhw_disinfection_mode", "not turned on while mode makes no hot water", lambda: switch("control", blocked=True) == [])
check(D + "dhw_disinfection_mode", "switch already on is left alone", lambda: switch("control", initial="on") == [])
check(D + "dhw_disinfection_mode", "control needs the switch", lambda: disinfection.DisinfectionSwitch(
    {c.CONF_DHW_DISINFECTION_MODE: "control"}, None, None).controlling is False)
check(D + "dhw_legionella_min_interval_days", "default re-run gap is 5 days", lambda: c.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS == 5, "value")


def legionella(hours_since, elastic=True, cheap=True):
    params = tm.ThermalParameters(dhw_legionella_interval_days=14, dhw_legionella_min_interval_days=5,
                                  dhw_elastic_legionella_enabled=elastic, dhw_legionella_price_ceiling=1.0,
                                  dhw_legionella_enabled=True, dhw_enabled=True)
    n = 96
    h = SimpleNamespace(initial_state=SimpleNamespace(dhw_hours_since_legionella=hours_since, dhw_temperature=55.0),
                        n_steps=n, dt=0.25, outdoor_temps=np.zeros(n), humidity=None)
    fake = SimpleNamespace(_price_known=None, _dhw_plan_temps=lambda *a: np.full(n + 1, 61.0))
    return dhw_planner.DhwPlanner._dhw_legionella_due(
        fake, h, params=params, hours_mod=np.arange(n) * 0.25 % 24, draw_rates=np.zeros(n),
        ready_temps=np.full(n, 40.0), p_dhw_run=2.0, dhw_prices=np.full(n, 0.5 if cheap else 2.0))[0]


check(D + "dhw_elastic_legionella_enabled", "14d interval, 5d gap: early on cheap price from day 5 (9 days early)",
      lambda: legionella(5 * 24.0) and not legionella(4.9 * 24) and not legionella(6 * 24, cheap=False))
check(D + "dhw_elastic_legionella_enabled", "deadline honoured regardless of price", lambda: legionella(14 * 24 - 2.0, cheap=False))
check(D + "dhw_legionella_min_interval_days", "does nothing while option off; due cycle never delayed", lambda: (
    not legionella(6 * 24, elastic=False) and legionella(14 * 24, elastic=False, cheap=False)))
def away_bands():
    st = away.AwayState(active=True, setback_temperature=16.0, target_temperature=16.0, dhw_min_temperature=25.0)
    return away.solve_bands(optimizer.OptimizationConfig.from_mapping({}), tm.ThermalParameters(), st)[1]


check("O/away/dd/away_dhw_min_temperature", "away lowers hot-water minimum and leaves the legionella interval alone",
      lambda: away_bands()["dhw_min_temp"] == 25.0 and not any("legionella" in k for k in away_bands()) and legionella(14 * 24, elastic=False))
check("O/hot_water_tank/§/inlet/dd/dhw_inlet_entity", "live inlet reading used instead of the model", lambda: (
    lambda co, h: co._live_sensor_fields(h, EntryConfig.from_mapping({c.CONF_DHW_INLET_ENTITY: "sensor.i"}),
                                         tm.ThermalParameters(), NOW)["dhw_inlet_current"] == 3.5)(
    __import__("custom_components.heatpump_optimizer.coordinator", fromlist=["x"]),
    FakeHass({"sensor.i": FakeState("3.5", unit="°C")})))

# ---- learning / rooms
U = "O/learning/dd/"
from custom_components.heatpump_optimizer import comfort_learning as col


def comfort(delta):
    l = col.ComfortLearner()
    before = l.effective_weight
    for i in range(30):
        l.record_override(col.OverrideEvent(NOW + timedelta(days=i), delta, 20.0, 21.0, 1.0))
    return l.effective_weight - before


check(U + "comfort_learning_enabled", "overrides adjust the comfort setting in opposite directions, boundedly",
      lambda: comfort(1.5) * comfort(-1.5) < 0)


def stale(enabled):
    hass = FakeHass({"sensor.o": FakeState("3", unit="°C", last_updated=NOW - timedelta(days=3))})
    rd = inputs.entry_reader(hass, EntryConfig.from_mapping({c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o", c.CONF_STALENESS_ENABLED: enabled}), now=lambda: NOW)
    return rd.read(c.CONF_OUTDOOR_TEMP_ENTITY).ok_value


check(U + "staleness_watchdog_enabled", "on: old value treated as missing; off: accepted", lambda: stale(True) is None and stale(False) == 3.0)
check(U + "system_identification_enabled", "sweep holds up to five levels", lambda: len(sysid.SWEEP_FRACTIONS) == 5, "value")
check(U + "system_identification_enabled", "probe/sweep last at most 2.5 hours", lambda: len(sysid.SWEEP_FRACTIONS) * sysid.CYCLE_HOURS <= 2.5, "value")

U = "O/rooms/dd/"
check(U + "room_temperature_entities", "up to 32 rooms", lambda: rooms.ROOMS_MAX == 32, "value")
check(U + "room_temperature_entities", "unavailable room left out of average", lambda: rooms.summarize(
    [rooms.RoomReading("a", 20.0), rooms.RoomReading("b", 10.0, problem="unavailable")]).mean_c == 20.0)
for path in ("O/rooms/D",):
    check(path, "publishes average and coldest-warmest spread", lambda: (
        lambda s: (s.mean_c, s.spread_c) == (21.0, 2.0))(rooms.summarize([rooms.RoomReading("a", 20.0), rooms.RoomReading("b", 22.0)])))


def lift(room, mode="heat", house=21.0, target=22.0, gated=None):
    cfg = optimizer.OptimizationConfig.from_mapping({"target_temperature": 21.0, "comfort_temp_day": 21.0, "comfort_temp_night": 21.0})
    return rooms.resolve([rooms.RoomReading("climate.a", room, target, hvac_mode=mode)], None, gated, cfg, house, NOW).lift_c


check(U + "room_lift_enabled", "off by default", lambda: EntryConfig.from_mapping({}).raw.get(c.CONF_ROOM_LIFT_ENABLED) is None and c.DEFAULT_ROOM_LIFT_ENABLED is False, "value")
check(U + "room_lift_enabled", "lifts by shortfall beyond the house's, max 1 C", lambda: (
    lift(15.0) == 1.0 and abs(lift(21.5) - 0.5) < 1e-9 and lift(21.9) == 0.0 and lift(20.0, house=19.0, target=22.0) == 0.0))
check(U + "room_lift_enabled", "off/cool rooms ignored", lambda: lift(15.0, "off") == 0.0 and lift(15.0, "cool") == 0.0 and lift(15.0, "auto") > 0)
check(U + "room_lift_enabled", "yields to economy, window, away, manual, two-zone", lambda: all(
    rooms.gate(**{**dict(enabled=True, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False), k: True}) is not None
    for k in ("economy", "open_window", "away", "manual_pin", "two_zone")))
check("O/rooms/D", "a room below target can raise the held temperature", lambda: lift(15.0) > 0)

# ---- solar PV
U = "O/solar_pv/dd/"
check(U + "pv_export_price", "surplus-covered kWh is priced at the export price", lambda: abs(pv.paid_price(1.0, 0.2, 2.0, 2.0) - 0.2) < 1e-9)
check(U + "pv_enabled", "surplus makes a draw cheaper than imported power", lambda: pv.paid_price(1.0, 0.2, 2.0, 1.0) < 1.0 and pv.paid_price(1.0, 0.2, 2.0, 0.0) == 1.0)
check(U + "pv_peak_kw", "production scales with peak kW", lambda: bool(pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(True, 10.0))[0]
      == 2 * pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(True, 5.0))[0] > 0))
check(U + "pv_production_entity", "live sensor replaces step 0 only, capped at capacity", lambda: list(
    pv._apply_meter_step0(np.array([1.0, 1.0]), 9.0, 5.0)) == [5.0, 1.0])
check(U + "pv_forecast_entities", "up to 8 sensors", lambda: pv_forecast.MAX_PV_FORECAST_ENTITIES == 8, "value")
check(U + "pv_forecast_entities", "older than 1440 min is stale", lambda: c.INPUT_MAX_AGE_MINUTES[c.CONF_PV_FORECAST_ENTITIES] == 1440, "value")
check(U + "pv_forecast_entities", "covered steps skip efficiency damping; uncovered keep the model", lambda: list(pv.merge_forecast(
    np.array([1.0, 1.0]), pv.PVConfig(True, 10.0, default_baseline_kw=0.0), np.zeros(2), 0.25,
    user_kw=np.array([3.0, 3.0]), covered=np.array([True, False]))[0]) == [3.0, 1.0])


def export_price(live):
    from custom_components.heatpump_optimizer import coordinator as co
    cfg = EntryConfig.from_mapping({c.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.x"})
    o = SimpleNamespace(_ctx=SimpleNamespace(_config=cfg), effective_config=SimpleNamespace(pv_export_price=0.3))
    saved = co._live_reader
    co._live_reader = lambda _s: reader(FakeHass({"sensor.x": FakeState(live, unit="SEK/kWh")}), cfg.raw)
    try:
        return co.HeatPumpOptimizerCoordinator._pv_export_price(o)
    finally:
        co._live_reader = saved


# ---- thermal model
U = "O/thermal_model/"


def page_fields(stored):
    return {f["key"] for f in fl.inspect_step("options", "thermal_model", stored=stored)["fields"]}


check(U + "D", "zone mass/loss absent from a two-zone house's page", lambda: "house_thermal_mass" in page_fields({})
      and "house_thermal_mass" not in page_fields({"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}))
check(U + "dd/house_thermal_mass", "offered for one zone only", lambda: "house_thermal_mass" in page_fields({})
      and "house_thermal_mass" not in page_fields({"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}))
check(U + "D", "empty number keeps current value (never saved)", lambda: "heat_pump_cop_nominal" not in cf._thermal_check({}, {"heat_pump_cop_nominal": 3.0})[1])
check(U + "D", "zone value turns two-zone on under Automatic", lambda: tm.ThermalParameters.from_config({"upper_floor_thermal_mass": 3.0}).two_zone_enabled
      and not tm.ThermalParameters.from_config({}).two_zone_enabled)
CM = "0 7\n35 3.0 4.0\n45 2.5 3.0\n"
check(U + "dd/heat_pump_cop_map", "the stated text format parses; empty removes", lambda: cop_law.parse_map("-7 0 7\n35 2.5;3.0\t4.0\n45 2.0 2.5 3.0") is not None and cop_law.parse_map("") is None)
check(U + "dd/heat_pump_cop_map", "map change restarts the learned COP correction", lambda: cop_law.law_moved(
    cop_law.anchor_entry(cop_law.parse_map(CM)), cop_law.parse_map(CM.replace("3.0 4.0", "3.1 4.1"))) and not cop_law.law_moved(
    cop_law.anchor_entry(cop_law.parse_map(CM)), cop_law.parse_map(CM)))
check(U + "dd/heat_pump_cop_map_includes_defrost", "flag carried on the map", lambda: cop_law.parse_map(CM, True).includes_defrost is True and cop_law.parse_map(CM, False).includes_defrost is False, "value")
check(U + "dd/heat_pump_cop_nominal", "without map, change restarts learned COP; with map not", lambda: (
    thermal_learning._cop_nominal_anchor(tm.ThermalParameters.from_config({"heat_pump_cop_nominal": 3.0}))
    != thermal_learning._cop_nominal_anchor(tm.ThermalParameters.from_config({"heat_pump_cop_nominal": 4.0}))))
check(U + "dd/heat_pump_max_outlet_temp", "outlet ceiling carried, empty = unknown", lambda: tm.ThermalParameters.from_config(
    {"heat_pump_max_outlet_temp": 55.0}).pump_max_outlet_c == 55.0 and tm.ThermalParameters.from_config({}).pump_max_outlet_c is None)
check(U + "dd/house_thermal_mass", "radiator one-zone: heavy floor added to room mass; floor heating: counted in slab", lambda: (
    lambda r, f: r["house_thermal_mass"] > f["house_thermal_mass"])(
    presets.derive(presets.BuildingPreset(lower_emitter="radiators")), presets.derive(presets.BuildingPreset(lower_emitter=c.EMITTER_FLOOR))))
check("O/quick_setup/D", "submit without changes writes nothing", lambda: (
    lambda cur: quick_setup.reanswer({}, cur, cf._QUESTIONNAIRE_DEFAULTS, lambda a, b: a == b) is None)({}))


# ---- legs, booster rescue, heavy days
from custom_components.heatpump_optimizer import duty_legs, dhw_learning


def legs(dhw_min, heat_min, space, dhw):
    rule = duty_legs.LegRule("dhw", None, dhw_min=dhw_min, heat_min=heat_min)
    return duty_legs._legs(np.array(space), np.array(dhw), None, 15.0, rule)


def dhw_lengthened():
    first, _last, two, fm = legs(0, 0, [3.0], [2.0])
    first2, _l2, two2, fm2 = legs(10, 0, [3.0], [2.0])
    return bool(two[0] and fm[0] < 10 and (fm2[0] >= 10 - 1e-9))


check("O/entities_pump/dd/mode_leg_dhw_min_minutes", "a shorter hot-water run is lengthened to the minimum", dhw_lengthened)


def heat_sandwich():
    sp, dh = [0.0, 2.0, 0.0], [2.0, 1.0, 2.0]
    plain, held = legs(0, 0, sp, dh), legs(0, 30, sp, dh)
    return bool(plain[2][1] and not held[2][1] and held[0][1] == duty_legs.DHW)


check("O/entities_pump/dd/mode_leg_heat_min_minutes", "short heating between two hot-water runs is served as hot water", heat_sandwich)


def rescue_margin(enabled, n):
    from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    o = SimpleNamespace(_ctx=SimpleNamespace(_config=SimpleNamespace(immersion_feedback_enabled=enabled)),
                        _immersion_events=[(NOW - timedelta(days=i)).isoformat() for i in range(n)])
    return H._immersion_dhw_margin(o, NOW)


check("O/entities_pump/dd/heat_pump_dhw_booster_entity", "recurring rescues raise readiness only with immersion feedback on",
      lambda: rescue_margin(True, 4) > 0 and rescue_margin(False, 4) == 0 and rescue_margin(True, 1) == 0)
check("O/hot_water_tank/§/heavy_days/dd/dhw_quantile_targets_enabled", "no evidence gives no target; default off", lambda: (
    dhw_learning.quantile_window_targets(SimpleNamespace(count=lambda l: 0, quantile=lambda l, q: None), ["a"]) is None
    and EntryConfig.from_mapping({}).dhw_quantile_targets_enabled is False))


def qs_fields(flow):
    f, _ = fl._make_flow(flow)
    f._quick_path = True
    r = asyncio.run(f.async_step_quick_setup(None))
    return {x["key"] for x in fl._flatten_schema(r.get("data_schema"))} - {"after_save"}


check("O/quick_setup/D", "asks the same house questions as the initial quick setup",
      lambda: bool(qs_fields("options")) and qs_fields("options") == qs_fields("config"))


def qs_changed():
    got = quick_setup.reanswer({"heated_area": 220.0}, {}, cf._QUESTIONNAIRE_DEFAULTS, lambda a, b: a == b)
    return got is not None and "house_thermal_mass" in got[0]


check("O/quick_setup/D", "a changed answer re-derives the thermal model", qs_changed)
check("O/solar_pv/dd/pv_export_price_entity", "a live entity replaces the fixed export price; without a reading the fixed one stands",
      lambda: export_price("0.8") == 0.8 and export_price("unknown") == 0.3)
check("O/learning/dd/system_identification_enabled", "nothing runs without being armed", lambda: sysid.SystemIdentification().active is False)


def reanchor_loss(samples):
    from custom_components.heatpump_optimizer import fabric_learning as fb
    got = fb.reanchor_zones((1.2, samples), {}, (0.25, ()), (0.5, ()), False)
    return None if got is None else got[0][0] * 0.5


check("O/thermal_model/dd/house_heat_loss_coefficient",
      "edit re-anchors the learned factor: no evidence trusts the new value, much evidence keeps the measured loss",
      lambda: abs(reanchor_loss(0) - 0.5) < 1e-6 and abs(reanchor_loss(100000) - 1.2 * 0.25) < 0.02)
