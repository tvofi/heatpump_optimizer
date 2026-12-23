"""Group C: docs/how-it-works.md and docs/heat-curve.md."""
import asyncio, copy, json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from lib import claim

H = "docs/how-it-works.md"
K = "docs/heat-curve.md"
T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def _coord(cfg):
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    hass, entry, coord = cc._seed_coordinator("minimal", cfg)
    calls = []
    orig = hass.services.async_call
    async def rec(domain, service, data=None, *a, **k):
        calls.append((domain, service, data))
        return None
    hass.services.async_call = rec
    return hass, entry, coord, calls


def _unfreeze():
    from homeassistant.util import dt as dt_util
    dt_util.freeze(None)


def _published_in_mode(mode):
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set"})
    try:
        coord._mode = mode
        coord.adopt_action(coord._fixed_mode_action())
        asyncio.run(coord.async_publish_current_action("cycle"))
        return [d["payload"] for dom, s, d in calls if dom == "mqtt"]
    finally:
        _unfreeze()


@claim(K, "comfort commands +4 °C (or your maximum, if that is lower), boost commands your maximum, off your minimum",
       (["4"], ["20"], ["-20"]), "coordinator:async_publish_current_action")
def fixed_modes_commanded():
    from heatpump_optimizer import const as c
    return tuple(_published_in_mode(m) for m in (c.MODE_COMFORT, c.MODE_BOOST, c.MODE_OFF))


@claim(K, "each interval, the effective displace moves a fraction `interval / time constant` of the remaining distance",
       round(30 / 90, 3), "coordinator:_update_current_state at optimization_interval=30, tau=1.5 h")
def lag_fraction_per_interval():
    hass, entry, coord, calls = _coord({"optimization_interval": 30, "ecl110_pid_time_constant_hours": 1.5,
                                        "ecl110_displace_set_topic": "x/set"})
    try:
        coord.adopt_action({"mode": "idle", "heat_pump_on": False, "displace_value": 12.0})
        asyncio.run(coord._update_current_state())
        return round(coord._ctx._current_state.ecl110_effective_displace / 12.0, 3)
    finally:
        _unfreeze()


@claim(H, "So activation needs several consecutive confirmations, release is quicker", True,
       "external_heat:ExternalHeatDetector.update (samples to activate vs samples to release)")
def release_quicker():
    from heatpump_optimizer.external_heat import ExternalHeatDetector, ExternalHeatConfig, ExternalHeatObservation
    d = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
    t, temp, on_n, off_n = T0, 40.0, 0, 0
    def obs():
        return ExternalHeatObservation(now=t, dhw_temp=temp, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0)
    d.update(obs())
    while not d.state.active:
        t += timedelta(minutes=30); temp += 3.0; d.update(obs()); on_n += 1
    while d.state.active:
        t += timedelta(minutes=30); d.update(obs()); off_n += 1
    print("external heat: samples to activate", on_n, "to release", off_n, "suppressing after release", d.suppressing)
    return off_n < on_n


@claim(H, ["A buffer starts at 5 K and a hot-water tank at 10 K, or 5 K for a combi store",
           "Without a supply sensor both offsets are 0"], ((5.0, 10.0), (5.0, 5.0), (0.0, 0.0), (0.0, 10.0)),
       "flow_lift:charge_offset_priors")
def charge_priors():
    from heatpump_optimizer.flow_lift import charge_offset_priors as p
    return p(True, False, None), p(True, True, None), p(False, False, None), p(False, False, 60.0)


@claim(H, "optimizer learns the offset as the median of supply minus store over recent charging intervals", (7.0, 10.0),
       "flow_lift:ChargeOffset")
def charge_median():
    from heatpump_optimizer.flow_lift import ChargeOffset
    a = ChargeOffset(15.0)
    for d in (4, 6, 7, 8, 14):
        a.observe(30 + d, 30)
    b = ChargeOffset(15.0); b.observe(40, 30 + 9)
    return a.offset_k(5.0), b.offset_k(10.0)


@claim(H, "Outside a legionella cycle the tank is never planned above `min(70 °C, setpoint)`", (55.0, 70.0, 60.0, 70.0),
       "thermal_model:ThermalParameters.dhw_max_temp/dhw_hard_max_temp")
def dhw_ceiling():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    a, b = P(dhw_setpoint=55.0), P(dhw_setpoint=75.0)
    c = P(dhw_setpoint=55.0, dhw_enabled=True, dhw_legionella_temp=60.0, dhw_legionella_enabled=True)
    d = P(dhw_setpoint=55.0, dhw_enabled=True, dhw_legionella_temp=75.0, dhw_legionella_enabled=True)
    return a.dhw_max_temp, b.dhw_max_temp, c.dhw_hard_max_temp, d.dhw_hard_max_temp


@claim(H, ["upper mass 3 kWh/°C, lower 8 kWh/°C", "Single-zone defaults are a 10 kWh/°C house at"],
       (3.0, 8.0, 0.08, 0.07, 0.5, 0.4, 35.0, 10.0, 0.15), "thermal_model:ThermalParameters.from_config({})")
def zone_defaults():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({})
    return (p.upper_floor_thermal_mass, p.lower_floor_thermal_mass, p.upper_floor_heat_loss, p.lower_floor_heat_loss,
            p.inter_zone_transfer, p.radiator_power_fraction, p.buffer_tank_volume, p.room_thermal_mass, p.heat_loss_coefficient)


@claim(H, "When two-zone parameters are not configured the model falls back to single-zone", (False, True),
       "thermal_model:ThermalParameters.from_config two_zone_enabled")
def two_zone_fallback():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    return P.from_config({}).two_zone_enabled, P.from_config({"upper_floor_thermal_mass": 3.0}).two_zone_enabled


@claim(H, "hot water is planned when any one of a DHW temperature sensor, a tank", (True, True, True, False, False),
       "thermal_model:dhw_enabled_from_config")
def dhw_enable_inference():
    from heatpump_optimizer.thermal_model import dhw_enabled_from_config as e
    return (e({"dhw_temp_entity": "sensor.a"}), e({"dhw_tank_volume": 200}), e({"dhw_windows": "06:00-08:00"}), e({}),
            e({"dhw_enabled": False, "dhw_tank_volume": 200}))


@claim(H, "**Wind** (default 0.03, i.e. +3% per m/s)", (0.03, 1.15), "thermal_model:ThermalParameters.from_config")
def wind_rain():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({}); return p.wind_sensitivity, p.rain_heat_loss_multiplier


@claim(H, "Defaults: 10 m² glazing, orientation factor 0.7 (south-facing bias), SHGC 0.7", (10.0, 0.7, 0.7, 0.4),
       "thermal_model:ThermalParameters.from_config")
def solar_defaults():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({}); return p.window_area, p.solar_orientation_factor, p.solar_heat_gain_coefficient, p.solar_upper_fraction


@claim(H, "A tank below **100 litres** is not treated as a store at all", (False, True), "const:BUFFER_STORE_MIN_VOLUME via ThermalModel")
def buffer_store_min():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    name = [n for n in dir(P) if "buffer" in n and ("store" in n)]
    f = lambda v: bool(P(buffer_tank_volume=v, mixing_valve_mode="manual").buffer_is_store)
    return f(99.0), f(100.0)


@claim(H, "(default 45 °C), so hot water is always available", (45.0, 55.0, 10.0, 0.3), "thermal_model:ThermalParameters.from_config")
def dhw_defaults():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({}); return p.dhw_min_temp, p.dhw_setpoint, p.dhw_inlet_temp, p.dhw_cooling_rate


@claim(H, "a periodic disinfection cycle", (True, 7.0, 60.0, 20.0, 5.0, False), "const defaults")
def legionella_defaults():
    from heatpump_optimizer import const as c
    return (c.DEFAULT_DHW_LEGIONELLA_ENABLED, c.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS, c.DEFAULT_DHW_LEGIONELLA_TEMP,
            c.DHW_LEGIONELLA_HOLD_MINUTES, c.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, c.DEFAULT_DHW_ELASTIC_LEGIONELLA_ENABLED)


@claim(H, "with a lead (default 20 minutes)", (True, False, True, True, 20), "pump_schedule:vvc_should_run")
def vvc():
    from heatpump_optimizer import pump_schedule as s, const as c
    w = [(6.0, 8.0)]
    at = lambda h, m, ws=w: s.vvc_should_run(datetime(2026, 1, 15, h, m), ws, 20)[0]
    return at(5, 45), at(5, 30), at(7, 0), at(12, 0, None), c.DEFAULT_VVC_LEAD_MINUTES


@claim(H, "with hot water off or no frames it is left on", True, "pump_schedule:vvc_should_run on a schedule with no frame today")
def vvc_no_frames_left_on():
    from heatpump_optimizer.pump_schedule import vvc_should_run_at
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({"dhw_windows": "", "dhw_tank_volume": 200})
    return vvc_should_run_at(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc), p, 20)[0]


@claim(H, "forced on whenever heat is planned, the heat curve is being driven, any room", (True, True, True, True, True, False),
       "pump_schedule:space_pump_should_run")
def space_pump():
    from heatpump_optimizer.pump_schedule import space_pump_should_run as f
    def r(**kw):
        a = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[21.0], floor_temp=19.0, outdoor_temp=5.0)
        a.update(kw); return f(**a)[0]
    return r(plan_heat_now=True), r(plan_heat_next=True), r(curve_driven=True), r(zone_temps=[19.25]), r(outdoor_temp=-1.0), r()


@claim(H, "keeps the switch", (True, 2.0, 1.0), "const/frost_hold defaults")
def frost_defaults():
    from heatpump_optimizer import const as c, frost_hold as f
    return c.DEFAULT_FROST_HOLD, c.DEFAULT_FROST_HOLD_BELOW_C, f.CLEAR_K


@claim(H, "The hold ends once the reading is 1 K above the threshold", (True, True, False, True), "frost_hold:_active")
def frost_latch():
    from heatpump_optimizer import frost_hold as f
    from heatpump_optimizer.pump_arbiter import ArbiterState
    st = ArbiterState(); cfg = {"heat_pump_switch_entity": "switch.p"}
    g = lambda t: f._active(st, NS(config=cfg, outdoor_c=t))
    return g(1.9), g(2.9), g(3.0), g(None)


@claim(H, "Two\n  agreeing readings engage it and two clear ones release it", (False, True, True, False, False),
       "power_guard:GuardState.update")
def peak_guard():
    from heatpump_optimizer.power_guard import GuardState
    g = GuardState(); out = []
    g.update(T0, "w", 1, 5, 0.5, floor_hold=False)
    for v in (9, 9, 1, 1):
        g.update(T0, "w", v, 5, 0.5, floor_hold=False); out.append(g.suppressing)
    g.update(T0, "w", 9, 5, 0.5, floor_hold=False); g.update(T0, "w", 9, 5, 0.5, floor_hold=False)
    g.update(T0, "w", 9, 5, 0.5, floor_hold=True); out.append(g.suppressing)
    return tuple(out)


@claim(K, "it publishes the plan's displace minus 2 °C", ["3", "5"], "coordinator:async_publish_current_action")
def peak_nudge():
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set"})
    try:
        coord.adopt_action({"mode": "idle", "heat_pump_on": True, "displace_value": 5.0})
        for s in (True, False):
            coord._peak_guard.suppressing = s
            asyncio.run(coord.async_publish_current_action("x"))
        return [d["payload"] for dom, sv, d in calls if dom == "mqtt"]
    finally:
        _unfreeze()


@claim(K, "clamps the result to your\nconfigured range, and rounds to a whole number", ["10", "4", "-10"],
       "coordinator:async_publish_ecl110_command")
def clamp_round():
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set", "ecl110_displace_max": 10, "ecl110_displace_min": -10})
    try:
        for v in (17.0, 3.6, -30.0):
            asyncio.run(coord.async_publish_ecl110_command(v, True))
        return [d["payload"] for dom, sv, d in calls if dom == "mqtt"]
    finally:
        _unfreeze()


@claim(K, '"type": "ecl110_control"', (("source", "reason", "timestamp", "command", "context"), ("type", "heat_pump_on", "displace"),
       ("price", "mode", "pre_heat_urgency")), "heat_curve:ecl110_legacy_payload")
def legacy_payload():
    from heatpump_optimizer.heat_curve import ecl110_legacy_payload
    p = ecl110_legacy_payload("scheduled_update", True, 4, {})
    return tuple(p), tuple(p["command"]), tuple(p["context"])


@claim(K, "Both shapes are accepted: a", ((4.0, None), (4.0, 3.0), (4.0, None)), "coordinator:_parse_ecl110_state")
def status_shapes():
    from heatpump_optimizer.coordinator import _parse_ecl110_state as p
    w = (-20, 20)
    return p("4", w), p(json.dumps({"displace": 4, "effective_displace": 3}), w), p(json.dumps({"command": {"displace": 4}}), w)


@claim(K, ["| `ecl110_mqtt_qos` | 1 |", "| `ecl110_displace_min` | −20 °C |", "| `ecl110_displace_max` | +20 °C |",
           "| `ecl110_pid_time_constant_hours` | 1.5 h |"], (1, False, -20.0, 20.0, 1.5), "entry_config:EntryConfig.from_mapping({})")
def ecl_defaults():
    from heatpump_optimizer.entry_config import EntryConfig as E
    e = E.from_mapping({})
    return e.ecl110_mqtt_qos, e.ecl110_mqtt_retain, e.ecl110_displace_min, e.ecl110_displace_max, e.ecl110_pid_time_constant_hours


@claim(K, "All fourteen settings live on the options page", (14, 8, 3, 3), "config_flow heat_curve page rows")
def fourteen():
    from heatpump_optimizer import config_flow as cf
    rows = [f for f in cf._OPTION_FIELDS if f.step == "heat_curve"]
    base = [f for f in rows if f.key.startswith("ecl110")]
    pers = [f for f in rows if getattr(f, "when", None) is cf._heat_curve_persistent]
    return len(rows), len(base), len(rows) - len(base) - len(pers), len(pers)


@claim(K, "bounded to\n±**Largest offset written to the entity** (default 3 K, 0.5 to 5 K)", (3.0, (0.5, 5.0), 3.0, (0.5, 5.0), 12, 60, (15, 360), (0, 48)), "const")
def band_consts():
    from heatpump_optimizer import const as c
    return (c.DEFAULT_HEAT_CURVE_OFFSET_BAND_K, c.HEAT_CURVE_OFFSET_BAND_RANGE_K, c.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K,
            c.HEAT_CURVE_PERSISTENT_BAND_RANGE_K, c.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY,
            c.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, c.HEAT_CURVE_PERSISTENT_MIN_DWELL_RANGE_MINUTES,
            c.HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE)


@claim(K, "°F times 9/5; any other unit is refused", (3.0, 5.4, None, None, None), "heat_curve:offset_target")
def offset_units():
    from heatpump_optimizer.heat_curve import offset_target as f
    r = lambda u, lo=-10, hi=10: NS(value=0.0, unit=u, lo=lo, hi=hi)
    return (f(r("K"), 9, 3)[0], round(f(r("°F"), 9, 3)[0], 2), f(r("%"), 1, 3)[0], f(r("K", 20, 70), 1, 3)[0], f(None, 1, 3)[0])


@claim(K, "writes in 24 hours (96 at the default 30", 96, "heat_curve:write_cap_per_day")
def cap96():
    from heatpump_optimizer.heat_curve import write_cap_per_day
    from heatpump_optimizer.entry_config import EntryConfig as E
    return write_cap_per_day(E.from_mapping({}))


@claim(K, "a reading that still differs\nwithin 90 s proves nothing", ("in grace", None, "gave up", "holds"), "heat_curve:_decide")
def grace():
    from heatpump_optimizer import heat_curve as h
    s = h.HeatCurveState(written=2.0, written_at=0.0)
    a = h._decide(s, 2.0, 0.0, 0.25, 60.0); b = h._decide(s, 2.0, 0.0, 0.25, 100.0)
    s.written_at = 100.0
    return a, b, h._decide(s, 2.0, 0.0, 0.25, 200.0), h._decide(s, 2.0, 2.1, 0.25, 201.0)


@claim(K, "0 writes nothing at all, and\nneither does 1", (False, False, True), "heat_curve:_write_persistent_target")
def budget01():
    from heatpump_optimizer import heat_curve as h
    out = []
    for budget in (0, 1, 2):
        hass, entry, coord, calls = _coord({})
        try:
            cfg = NS(heat_curve_displace_entity="number.x", heat_curve_persistent_min_dwell_minutes=60,
                     heat_curve_persistent_writes_per_day=budget)
            async def yes(*a, **k): return True
            o = (h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step)
            h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = yes, yes, yes, (lambda *a: 0.5)
            try:
                out.append(asyncio.run(h._write_persistent_target(hass, entry, cfg, {}, 20.0, 22.0, "ours")))
            finally:
                h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = o
        finally:
            _unfreeze()
    return tuple(out)


@claim(K, "raising F from 22 to 23 °C raises the target", (1.15, 1.25, 1.35, 27.12, 27.59), "arithmetic of the quoted formula")
def lux():
    f = lambda F, T, E=30: F + (E - 20) * (F - T) / (20 - (T - F) / 2)
    return tuple(round(f(23, t) - f(22, t), 2) for t in (-10, 6, 15)) + (round(f(22, 8.25), 2), round(f(22, 6.5), 2))


@claim(K, "A step is ON when the\n  power the plan books for it, space plus hot water together, is above 0.1 kW", (False, True, True),
       "thermal_model:planned_draw_runs")
def on_rule():
    from heatpump_optimizer.thermal_model import planned_draw_runs as f
    return f(0.05, 0.04), f(0.06, 0.05), f(0.11, 0.0)


@claim(H, ["six hours for the indoor, tank, floor-return and", "180 minutes for outdoor; 30 for a power meter that polls"],
       (360, 360, 360, 360, 180, 30, float("inf"), 60, 60, 60), "const:INPUT_MAX_AGE_MINUTES")
def ages():
    from heatpump_optimizer import const as c
    m, o = c.INPUT_MAX_AGE_MINUTES, c.INPUT_ON_CHANGE_MAX_AGE_MINUTES
    g = lambda k: m.get(getattr(c, k))
    return (g("CONF_INDOOR_TEMP_ENTITY"), g("CONF_DHW_TEMP_ENTITY"), g("CONF_FLOOR_RETURN_TEMP_ENTITY"), g("CONF_LOWER_FLOOR_TEMP_ENTITY"),
            g("CONF_OUTDOOR_TEMP_ENTITY"), g("CONF_POWER_ENTITY"), o[c.CONF_POWER_ENTITY],
            g("CONF_VALVE_OUTLET_TEMP_ENTITY"), g("CONF_WOOD_TANK_TOP_ENTITY"), g("CONF_WOOD_TANK_BOTTOM_ENTITY"))


@claim(H, "Watts, kilowatts and megawatts are all accepted and normalised", (1.5, 1.5, 1500.0, None), "inputs:normalize_power_kw")
def units():
    from heatpump_optimizer.inputs import normalize_power_kw as n
    return n(1500, "W"), n(1.5, "kW"), n(1.5, "MW"), n(1, "bogus")


@claim(H, "The learned `cop_scale` multiplies the nameplate", (0.5, 1.6, 0.3, 0.3), "const")
def cop_bounds():
    from heatpump_optimizer import const as c
    return c.COP_SCALE_MIN, c.COP_SCALE_MAX, c.COP_TRACKING_ERROR_GATE, c.SOLAR_APERTURE_MIN


@claim(H, "Its\nupper clamp is 1.0", (0.55, 1.0, 1.5, 0.0, 5.0), "defrost constants")
def defrost():
    from heatpump_optimizer import defrost as d
    return d.DERATE_MIN, d.DERATE_MAX, d.DEFROST_LOSS_MULTIPLIER, d.FROST_BAND_MIN_C, d.FROST_BAND_MAX_C


@claim(H, "the last 8 kept", (8, 7.0, 5, 1.5), "snapshots/drift constants")
def snaps():
    from heatpump_optimizer import snapshots as s, drift as d
    return s.RING_SIZE, s.SNAPSHOT_INTERVAL_DAYS, s.BIAS_TRIP_DAYS, d.STAT_CAP_FACTOR


@claim(H, "Capped at\n  0.8 °C", (0.8, 1.0, False, 0.8, 0.75), "const")
def margins():
    from heatpump_optimizer import const as c
    return c.CONFIDENCE_MARGIN_CAP_C, c.OPEN_WINDOW_RELAX_C, c.DEFAULT_OPEN_WINDOW_RELAX_ENABLED, c.MOLD_SURFACE_RH_LIMIT, c.DEFAULT_THERMAL_BRIDGE_FRSI


@claim(H, "Below five observed days the shape is\n  blended toward flat", (5, 0.2, 3.0), "price_model constants")
def shape():
    from heatpump_optimizer import price_model as p
    return p.SHAPE_CONFIDENCE_DAYS, p.SHAPE_MIN, p.SHAPE_MAX


@claim(H, "A time-of-use rule above a plausibility bound (10 SEK/kWh", (True, False), "grid_fee:spec_problem")
def fee_bound():
    from heatpump_optimizer.grid_fee import spec_problem as f
    return f("06:00-22:00 = 10.5", "SEK") is not None, f("06:00-22:00 = 9.5", "SEK") is not None


@claim(H, "A gap of more than 90\nminutes", (90.0, 2.0, 45.0), "const outage")
def outage():
    from heatpump_optimizer import const as c
    return c.OUTAGE_GAP_MINUTES, c.OUTAGE_RECOVERY_HOURS, c.OUTAGE_DHW_DELAY_MINUTES


@claim(H, "hot water held only at its away minimum (20 °C unless you change", (20.0, 16.0, 1.0, 24.0), "away/const")
def away_consts():
    from heatpump_optimizer import away as a, const as c
    return c.DEFAULT_AWAY_DHW_MIN_TEMP, c.DEFAULT_AWAY_TEMPERATURE, a.RECOVERY_MARGIN_HOURS, a.MAX_RECOVERY_HOURS


@claim(H, "a person is `not_home` when away, a", (True, False, True), "away:interpret_presence")
def presence():
    from heatpump_optimizer.away import interpret_presence as p
    return p("not_home", "person.a"), p("home", "person.a"), p("on", "input_boolean.h")


@claim(H, "the ramp begins a full estimated recovery\nduration plus an hour's margin", (True, False), "away:resolve")
def recovery_start():
    from heatpump_optimizer import away as a
    async def est(t): return 5.0
    def go(h):
        s = asyncio.run(a.resolve(a.AwayConfig(presence_entity="person.a"), now=T0, presence_raw="not_home", presence_attributes={},
                                  return_raw=(T0 + timedelta(hours=h)).isoformat(), comfort_temp=21.0, estimate_recovery=est))
        return s.recovery_active
    return go(5.9), go(6.2)


@claim(H, ["| 5 (default) | 19.4 °C |", "and `comfort_weight`"], (5.0, 30, 20), "const")
def weights():
    from heatpump_optimizer import const as c
    return c.DEFAULT_COMFORT_WEIGHT, c.DEFAULT_OPTIMIZATION_INTERVAL, c.MANUAL_PLAN_WINDOW_HOURS


@claim(H, "told in prose, in English, Swedish, German, Finnish, Norwegian Bokmål or", ["da", "de", "en", "fi", "nb", "sv"], "narrative strings")
def langs():
    from heatpump_optimizer import narrative as n
    for v in vars(n).values():
        if isinstance(v, dict) and "nb" in v and "en" in v:
            return sorted(v)


@claim(H, "One tile is refreshed per scheduled", (30, 6.0, 3), "price_tiles constants")
def tiles():
    from heatpump_optimizer import price_tiles as p
    return p.HORIZON_DAYS, p.STEADY_REFRESH_HOURS, len(p.TILE_NAMES)


@claim(H, ["**Learning Measure Power Response**", "the longest step of at most two hours"], (7.0, 30.0, 8.0, 5, 12, 45.0, 2, 48, 10.0),
       "sysid/draw_range constants")
def sysid_consts():
    from heatpump_optimizer import sysid as s, draw_range as d
    return (s.PROBE_DAYS_UNLEARNED, s.PROBE_DAYS_LEARNED, s.SWEEP_MIN_BAND_K, len(s.SWEEP_FRACTIONS), d.CEILING_MIN_SAMPLES,
            d.CEILING_LAPSE_DAYS, d.CEILING_OVERDRAWS, d.MIN_SAMPLES, d.LOW_PERCENTILE)


@claim(H, "readies the tank for the 90th-percentile day", (0.05, 3.0, False), "const")
def dhw_learn():
    from heatpump_optimizer import const as c
    return c.DHW_COOLING_RATE_MIN, c.DHW_COOLING_RATE_MAX, c.DEFAULT_DHW_QUANTILE_TARGETS_ENABLED


@claim(H, "Leave the field empty and the frames are derived from the", (True, True), "dhw_planner:_effective_dhw_windows")
def learned_windows():
    from heatpump_optimizer.thermal_model import ThermalParameters as P, ThermalModel
    from heatpump_optimizer.dhw_planner import DhwPlanner
    cls = next(v for k, v in vars(__import__("heatpump_optimizer.dhw_planner", fromlist=["x"])).items()
               if isinstance(v, type) and "_effective_dhw_windows" in vars(v))
    p = P.from_config({"dhw_windows": "", "dhw_tank_volume": 200})
    o = object.__new__(cls)
    try:
        o.model = ThermalModel(p)
    except AttributeError:
        o.__dict__["model"] = ThermalModel(p)
    w, learned = cls._effective_dhw_windows(o)
    return learned, w != [(0.0, 24.0)]




@claim(K, "off your minimum.", True, "coordinator:async_publish_ecl110_command + async_set_mode('off') with curve entity and topic")
def off_commands_minimum_on_wire():
    from heatpump_optimizer import const as c
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set"})
    try:
        coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 6.0})
        asyncio.run(coord.async_publish_current_action("cycle"))
        asyncio.run(coord.async_set_mode(c.MODE_OFF, refresh=False))
        coord.adopt_action(coord._fixed_mode_action())
        asyncio.run(coord.async_publish_current_action("cycle"))
        sent = [d["payload"] for dom, s, d in calls if dom == "mqtt"]
        print("off: mqtt payloads", sent, "action displace", coord._current_action["displace_value"],
              "sensor cmd", coord._ecl110_current_displace)
        return "-20" in sent
    finally:
        _unfreeze()


@claim(K, "each interval, the effective displace moves a fraction", (0.167, 0.306, 0.167), "two cycles; and optimization_interval=60")
def lag_two_cycles():
    out = []
    for iv, n in ((30, 1), (30, 2), (60, 1)):
        hass, entry, coord, calls = _coord({"optimization_interval": iv, "ecl110_pid_time_constant_hours": 1.5,
                                            "ecl110_displace_set_topic": "x/set"})
        try:
            coord.adopt_action({"mode": "idle", "heat_pump_on": False, "displace_value": 12.0})
            for _ in range(n):
                asyncio.run(coord._update_current_state())
            out.append(round(coord._ctx._current_state.ecl110_effective_displace / 12.0, 3))
        finally:
            _unfreeze()
    print("effective fraction (30min x1, 30min x2, 60min x1)", out)
    return tuple(out)


@claim(H, "Three of\nthem freeze the learners", (True, True, True, False, 0), "pump_signals:read freeze_reason per slot (offline, fault, cooling, defrost, unavailable)")
def three_freeze():
    from harness import FakeHass, FakeState
    from heatpump_optimizer import pump_signals as ps, const as c
    from heatpump_optimizer.inputs import entry_reader
    cfg = {c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_HEAT_PUMP_DEFROST_ENTITY: "binary_sensor.d",
           c.CONF_HEAT_PUMP_ONLINE_ENTITY: "binary_sensor.o", c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    def run(mode="Heating", d="off", o="on", f="off"):
        hass = FakeHass()
        hass.states.set("select.m", FakeState(mode, attributes={"options": ["Heating", "Cooling"]}))
        for e, v in (("binary_sensor.d", d), ("binary_sensor.o", o), ("binary_sensor.f", f)):
            hass.states.set(e, FakeState(v))
        from heatpump_optimizer.entry_config import EntryConfig
        return ps.read(entry_reader(hass, EntryConfig.from_mapping(cfg))).freeze_reason
    return (run(o="off") is not None, run(f="on") is not None, run(mode="Cooling") is not None, run(d="on") is not None,
            sum(run(**k) is not None for k in ({"o": "unavailable"}, {"f": "unavailable"}, {"mode": "xyz"})))


@claim(H, "The mold-safe temperature rises with indoor humidity and falls", (True, True), "thermal_model:mold_safe_room_floor")
def mold_monotone():
    import inspect
    from heatpump_optimizer.thermal_model import mold_safe_room_floor as f
    a = f(21.0, 40.0, -5.0, 0.75); b = f(21.0, 55.0, -5.0, 0.75); c = f(21.0, 55.0, 5.0, 0.75)
    return b > a, b > c


@claim(H, "A frame may also carry a day selector", (True, True, True), "dhw_schedule:parse_windows/parse_weekly_windows")
def windows_grammar():
    from heatpump_optimizer import dhw_schedule as s
    return (bool(s.parse_windows("22:00-02:00")), bool(s.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")),
            bool(s.parse_windows("06:00-08:30, 17:00-22:00")))


@claim(H, ["against a **40 °C", "the enthalpy removed stays exactly nominal all the way down to 40 °C"], (1.0, 1.0, 0.667), "thermal_model:dhw_draw_scale")
def draw_scale():
    from heatpump_optimizer.thermal_model import dhw_draw_scale as f
    return tuple(round(float(f(t, 10.0)), 3) for t in (55.0, 40.0, 30.0))


@claim(H, "the draw and the\nplan's ask must both reach 80 % of the configured minimum power", ("duty_floor", "duty_floor"),
       "accuracy:MeasuredCop.judge_floor with a filled DrawRange (min 2.0 kW; draw 1.3 kW = 65 %)")
def cop_floor_capped():
    from heatpump_optimizer.accuracy import MeasuredCop
    from heatpump_optimizer.draw_range import DrawRange, power_floor_kw
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P(min_electrical_power=2.0, max_electrical_power=6.0)
    fresh = MeasuredCop.judge_floor(2.0, 1.3, p, None)
    d = DrawRange()
    for i in range(60):
        d.observe(1.2 + 0.001 * i, 2.0, 2.0, 6.0)
    print("cop floor fresh", p.flow_lift_power_floor_kw, "with window", round(power_floor_kw(d, p), 3), MeasuredCop.judge_floor(2.0, 1.3, p, d))
    return fresh, MeasuredCop.judge_floor(2.0, 1.3, p, d)


@claim(H, "(with no minimum\nconfigured, 30 % of the maximum), and never less than 0.2 kW", (1.8, 0.2, 1.6),
       "thermal_model:flow_lift_power_floor_kw")
def cop_floor_formula():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    f = lambda lo, hi: round(P(min_electrical_power=lo, max_electrical_power=hi).flow_lift_power_floor_kw, 3)
    return f(0.0, 6.0), f(0.1, 6.0), f(2.0, 6.0)


@claim(H, "Frames accept 24-hour times separated by commas", True, "dhw_schedule:parse_windows overnight wrap")
def wrap():
    from heatpump_optimizer import dhw_schedule as s
    w = s.parse_windows("22:00-02:00")
    return s.hour_in_windows(23.0, w) and s.hour_in_windows(1.0, w) and not s.hour_in_windows(12.0, w)


@claim(H, ["The optimizer requests **`shortwave_radiation`**", "| `api.open-meteo.com/v1/forecast` |", "| `satellite-api.open-meteo.com/v1/archive` |"],
       (True, True, True), "open_meteo module constants")
def om():
    from heatpump_optimizer import open_meteo as o
    vals = " ".join(str(v) for v in vars(o).values() if isinstance(v, (str, tuple, list, dict)))
    return ("shortwave_radiation" in vals and "direct_radiation" not in vals.replace("__doc__", ""),
            "api.open-meteo.com/v1/forecast" in vals, "satellite-api.open-meteo.com/v1/archive" in vals)


@claim(H, "Recovery starts deliberately early", True, "away:resolve recovery flag beyond margin")
def rec_early():
    from heatpump_optimizer import away as a
    async def est(t): return 10.0
    s = asyncio.run(a.resolve(a.AwayConfig(presence_entity="person.a"), now=T0, presence_raw="not_home", presence_attributes={},
                              return_raw=(T0 + timedelta(hours=10.5)).isoformat(), comfort_temp=21.0, estimate_recovery=est))
    return s.recovery_active


@claim(H, ["Comfort bounds are soft, not hard", "| `grid_cost(P_space + P_dhw)` |"], (5.0, 1.0), "const comfort/price weight")
def cw():
    from heatpump_optimizer import const as c
    return c.DEFAULT_COMFORT_WEIGHT, c.DEFAULT_PRICE_WEIGHT


@claim(H, "Every optimization interval (30 minutes by default)", (30, 24, 0.25), "optimizer:OptimizationConfig defaults")
def horizon():
    from heatpump_optimizer import const as c
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    o = O()
    return c.DEFAULT_OPTIMIZATION_INTERVAL, o.horizon_hours, o.dt_hours


@claim(H, "It defaults to **zero**", (0.0, 100000, 0.0, False), "const")
def cyc():
    from heatpump_optimizer import const as c
    return c.DEFAULT_CYCLING_COST, c.DEFAULT_COMPRESSOR_RATED_STARTS, c.DEFAULT_COMPRESSOR_REPLACEMENT_COST, c.DEFAULT_WEAR_AUTOTUNE_ENABLED


@claim(H, "It is off on a fresh install", (False, False, False, False, False, False), "const opt-in defaults")
def optins():
    from heatpump_optimizer import const as c
    return (c.DEFAULT_SYSID_ENABLED, c.DEFAULT_PEAK_GUARD_ENABLED, c.DEFAULT_OUTAGE_RECOVERY_ENABLED,
            c.DEFAULT_EXTERNAL_HEAT_ENABLED, c.DEFAULT_MOLD_GUARD_ENABLED, c.DEFAULT_CONFIDENCE_MARGINS_ENABLED)


@claim(H, "(default 0.3 °C/h) and converted to a UA value", (0.3, 6.0), "const")
def cool_default():
    from heatpump_optimizer import const as c
    return c.DEFAULT_DHW_COOLING_RATE, c.DHW_COOLING_MAX_SAMPLE_HOURS if hasattr(c, "DHW_COOLING_MAX_SAMPLE_HOURS") else c.DEFAULT_BUFFER_COOLING_RATE


def _en():
    from lib import ROOT
    return json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())


def _names(*want):
    have = {x.get("name") for v in _en()["entity"].values() for x in v.values()}
    return tuple(w in have for w in want)


for _q, _n in [
    ("**Input\nProblem** binary sensor", ("Input Problem",)),
    ("sensor stays on, with `block_ignored: true`", ("External Heat Block Override", "External Heat Source")),
    ("with the learned value,", ("DHW Temperature",)),
    ("Watch **DHW Heavy Day Demand**", ("DHW Heavy Day Demand",)),
    ("**DHW Mixed Water** translates tank temperature", ("DHW Mixed Water", "DHW Setpoint\n  Advisor".replace("\n  ", " "))),
    ("**Cost Power Headroom** publishes", ("Cost Power Headroom",)),
    ("**Recommended Power** is what the optimizer", ("Recommended Power", "Measured Power")),
    ("surfaces as the **Open Window Detected** binary sensor", ("Open Window Detected",)),
    ("| **Plan Narrative** sensor |", ("Plan Narrative",)),
    ("| **Cost Contract Comparison** sensor |", ("Cost Contract Comparison",)),
    ("| **Plan Optimization Score** sensor |", ("Plan Optimization Score",)),
    ("**Prediction Accuracy Diagnose Last Interval** button", ("Prediction Accuracy Diagnose Last Interval",)),
    ("**Mold Floor Breach** sensor's", ("Mold Floor Breach",)),
    ("Two sensors report the displace", ()),
    ("**Learning Reset Heat Loss** button", ("Learning Reset Heat Loss",)),
    ("**Learning Model Status** sensor publishes the maximum", ("Learning Model Status",)),
]:
    if _n:
        claim(H, _q, (True,) * len(_n), "translations/en.json entity names")((lambda n: (lambda: _names(*n)))(_n))
        pass


@claim(H, ["`heatpump_optimizer.restore_learned_snapshot` service is the manual override", "`reset_heat_loss_learners` service return"], (True, True, True), "services registered")
def svcs():
    import r12_d6_coordinator_claims as cc
    got = cc.inspect_or_call_services()["services"]
    return ("restore_learned_snapshot" in got, "reset_heat_loss_learners" in got, "set_away" in got)


@claim(H, "With only a top probe the bulk temperature is\ntaken as a few degrees below", (35.0, 45.0, 2.0), "external_heat:wood_mean_temperature, forecast horizon")
def wood_top():
    from heatpump_optimizer.external_heat import wood_mean_temperature as f
    from heatpump_optimizer import const as c
    return f(40.0, None), f(50.0, 40.0), c.EXTERNAL_HEAT_FORECAST_MAX_HOURS


@claim(H, "A drift alarm", (False, True), "snapshots:SnapshotRing.observe_bias")
def drift_days():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing(); out = []
    for i in range(5):
        r.observe_bias(T0 + timedelta(days=i), 0.8, True); out.append(r.alarmed)
    return out[3], out[4]


@claim(H, "**It never displaces real data.**", ([1.0, 2.0, 3.0], [True, True, True]), "price_model:extend_price_series")
def prior_real():
    from heatpump_optimizer.price_model import extend_price_series, PriceShapeModel
    p, m, sg = extend_price_series([1.0, 2.0, 3.0], 3, [T0 + timedelta(hours=i) for i in range(3)], PriceShapeModel())
    return p.tolist(), m.tolist()


@claim(H, "A holiday temperature below your minimum lowers the planned floor", (15.0, 19.0, 15.0), "away:delivered_floor_c / holiday_setback")
def holiday_floor():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    o = O(min_temp=19.0, holiday_comfort_day=15.0, holiday_comfort_night=15.0)
    g = lambda hol: a.delivered_floor_c(o, None, T0, frozenset({T0.date()} if hol else []), 0.0, lambda x: None)
    off = a.AwayState(active=True, target_temperature=17.0)
    b = O(min_temp=19.0, holiday_comfort_day=15.0, holiday_comfort_night=15.0)
    return g(True), g(False), a.solve_bands(O(min_temp=19.0), NS(dhw_min_temp=45, dhw_idle_min_temp=20), a.AwayState(active=True, target_temperature=15.0))[0]["min_temp"]




@claim(H, "T_slab = 0.7", 17.8, "thermal_model:update_slab_from_return_temp(18, model 15)")
def slab_merge():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    st = ThermalState(); st.slab_temperature = 15.0
    ThermalModel(ThermalParameters()).update_slab_from_return_temp(st, 18.0)
    return round(st.slab_temperature, 2)


@claim(H, "halves modelled solar gain for two days after heavy snowfall", (0.5, 2.0, True, True, False), "const + coordinator:_update_snow_memory")
def snow():
    from heatpump_optimizer import const as c
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    o = NS(_ctx=NS(_config=NS(snow_roof_factor_enabled=True)), _snow_accum_cm=0.0, _snow_accum_last=T0, _last_heavy_snow=None)
    up = lambda t, r: C._update_snow_memory(o, t, np.array([r]))
    a = up(T0 + timedelta(hours=2), 1.5)
    b = up(T0 + timedelta(hours=40), 0.0)
    d = up(T0 + timedelta(hours=51), 0.0)
    return c.SNOW_ROOF_DAMPING, c.SNOW_ROOF_DAYS, a, b, d


@claim(H, "window may not overlap a hot-water demand frame on the same day", ("hot_water", None), "quiet_windows:overlap_problem")
def quiet():
    from heatpump_optimizer.quiet_windows import overlap_problem as f
    a = f(None, "07:00-08:00", "06:00-08:30")
    b = f("07:00-08:00", None, "06:00-08:30")
    return (a.kind if a else None), b


@claim(H, "`min(fuse, billed threshold) − current draw`", (5.5, 0.0), "coordinator:_power_headroom")
def headroom():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    def run(house):
        o = NS(_fuse_kw=lambda: 11.0, _capacity_tariff=lambda: NS(enabled=True), _peak_tracker=NS(threshold_kw=lambda t: 8.0),
               _measured_house_power=house, _measured_power=None, _current_action={}, _optimization_result=None)
        return C._power_headroom(o)["headroom_kw"]
    return run(2.5), run(9.0)


@claim(H, "that cannot duty-cycle and prices no start is planned at a start price of 0.1", 0.1, "optimizer:CLAMPED_DEFAULT_START_PRICE")
def start01():
    from heatpump_optimizer import optimizer as o
    return o.CLAMPED_DEFAULT_START_PRICE


@claim(H, "and single weekdays can", True, "dhw_schedule:windows_for_day")
def daysel():
    from heatpump_optimizer import dhw_schedule as s
    w = s.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")
    return s.windows_for_day(w, 0, []) == [(6.0, 8.5)] and s.windows_for_day(w, 6, []) == [(8.0, 9.5)]


@claim(H, "midnight and stepped by the window length, which is what makes 90- and", ("00:00", "01:30", "02:00"),
       "tariff:_window_starts for 90 and 120 min")
def anchoring():
    from heatpump_optimizer import tariff as t
    f = lambda start, w: t._window_starts(start, w, 1)[0].strftime("%H:%M")
    base = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    return f(base + timedelta(minutes=89), 90), f(base + timedelta(minutes=91), 90), f(base + timedelta(minutes=179), 120)


@claim(H, "time-of-use rules like `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`", (0.25, 0.0, 0.0), "grid_fee:GridFeeSchedule")
def fee_rule():
    from heatpump_optimizer import grid_fee as g, const as c
    s = g.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "Nov-Mar Mon-Fri 06:00-22:00 = 0.25"})
    f = lambda d: s.current_fee(d)
    return f(datetime(2026, 1, 15, 12)), f(datetime(2026, 1, 17, 12)), f(datetime(2026, 6, 15, 12))


@claim(H, "refused with the message that system identification is turned off", True, "translations exception")
def sysid_msg():
    return "System identification is turned off" in _en()["exceptions"]["system_identification_disabled"]["message"]


def _rolling():
    from lib import ROOT
    return (ROOT / "tests/rolling.py").read_text()


@claim(H, ["comfort holds to **under 3 degree-hours**", "the house never runs away (stays inside 5", "daily cost is stable, not escalating",
           "the indoor temperature settles rather than drifting", "consecutive plans do not contradict each other", "the learner takes samples (more than 10",
           "it **never overshoots more than 0.15", "it converges rather than oscillating", "and a model that is **already correct is left alone**", "heat than its configuration says"],
       (True,) * 9, "tests/rolling.py asserted thresholds (source-tree fact)")
def rolling():
    t = _rolling()
    return tuple(x in t for x in ("violation < 3.0", "< 35.0", "< 1.6", "settle_step < 0.5", "p_max * 0.5", "int(samples[-1]) > 10",
                                  "TRUE_ERROR + 0.15", "< 0.05", "- 1.0) < 0.12"))


@claim(H, "Only the first step is ever acted on", True, "pump_arbiter:supply_tick at +15 min on one 30-min plan (displace published per step)")
def second_step_acted():
    import functools
    from heatpump_optimizer import pump_arbiter as pa, boost
    from heatpump_optimizer.optimizer import OptimizationResult as R, HeatPumpOptimizer
    import r12_d6_coordinator_claims as cc
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set", "optimization_interval": 30})
    try:
        n = 8
        ts = [cc.NOW + timedelta(minutes=15 * i) for i in range(n)]
        res = R(power_schedule=[1.0, 4.0] + [1.0] * 6, room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[22.0] * n,
                timestamps=ts, prices=[1.0] * n, predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0,
                savings_percentage=0.0, optimal_setpoints=[21.0] * n, status="optimal",
                displace_schedule=[3.0, 9.0] + [3.0] * 6)
        coord._optimization_result = res
        coord._last_successful_solve = cc.NOW if hasattr(coord, "_last_successful_solve") else None
        coord._cut_action()
        asyncio.run(coord.async_publish_current_action("cycle"))
        held = pa.state_for(coord)
        wiring = pa.SupplyWiring(coord.arbiter_inputs, boost.held_for(coord), coord._write_supply, coord._cut_action,
                                 functools.partial(coord._async_step_tail, True))
        from homeassistant.util import dt as dt_util
        dt_util.freeze(cc.NOW + timedelta(minutes=15))
        asyncio.run(pa.supply_tick(held, wiring, cc.NOW + timedelta(minutes=15)))
        sent = [d["payload"] for dom, s, d in calls if dom == "mqtt"]
        print("payloads across one plan:", sent)
        return len(set(sent)) == 1
    finally:
        _unfreeze()


@claim(H, ["the sum of its top-k excesses", "**The cost is the top-k excess, not the single largest.**"], 3, "const:DEFAULT_PEAK_TARIFF_COUNT")
def topk():
    from heatpump_optimizer import const as c
    return c.DEFAULT_PEAK_TARIFF_COUNT


@claim(H, "return the learned scale and the lower\nfloor loss ratio to 1.0", (1.0, 1.0), "coordinator:async_reset_heat_loss_learners")
def reset():
    hass, entry, coord, calls = _coord({})
    try:
        coord._house_heat_loss_scale = 1.7
        coord._lower_floor_loss_ratio = 1.4
        asyncio.run(coord.async_reset_heat_loss_learners())
        return coord._house_heat_loss_scale, coord._lower_floor_loss_ratio
    finally:
        _unfreeze()


@claim(H, ["the two tanks cost the\n  same per kWh at the same water temperature", "A tank below the reference flow"], (True, True), "thermal_model:marginal_cop")
def marginal():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
    m = ThermalModel(P(mixing_valve_mode="manual", cop_flow_carnot=True))
    a = abs(m.marginal_cop(0, "dhw", 50) - m.marginal_cop(0, "buffer", 50)) < 1e-9
    b = m.marginal_cop(0, "dhw", 30) <= m.marginal_cop(0, "room") + 1e-9
    return a, b


@claim(H, "installs with\nno throttling valve return the plain curve bit for bit", True, "thermal_model:marginal_cop")
def nogate():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
    m = ThermalModel(P.from_config({}))
    return all(m.marginal_cop(t, "buffer", 55.0) == m.marginal_cop(t, "slab") for t in (-15, 0, 7))


@claim(H, ["The\n**Heating system and heat storage** option offers four modes", "**Heating system and heat storage** option offers four"], 4, "const:CONF_MIXING_VALVE_MODE options")
def valve_modes():
    from heatpump_optimizer import config_flow as cf, const as c
    f = next(x for x in cf._OPTION_FIELDS if x.key == c.CONF_MIXING_VALVE_MODE)
    w = f.widget
    cfg = getattr(w, "config", None)
    return len(cfg["options"])




def _displace_sensor(cfg):
    from heatpump_optimizer import sensor
    hass, entry, coord, calls = _coord(cfg)
    try:
        coord.data = coord._build_data_dict()
        out = []
        for cls in (sensor.ECL110DisplaceSensor, sensor.ECL110EffectiveDisplaceSensor):
            e = cls(coord, entry)
            out += [bool(e.entity_registry_enabled_default), bool(e.available), str(e.entity_category).split(".")[-1].lower()]
        return tuple(out)
    finally:
        _unfreeze()


@claim(K, ["Two sensors report the displace", "with none stored they are **unavailable and disabled by default**"],
       (False, False, "diagnostic", False, False, "diagnostic"), "sensor:ECL110DisplaceSensor with nothing stored")
def sensors_none():
    got = _displace_sensor({})
    return tuple("diagnostic" if isinstance(x, str) and "diagnostic" in x else x for x in got)


@claim(K, "configured at setup they are enabled", (True, True), "sensor enabled_default with a topic")
def sensors_topic():
    got = _displace_sensor({"ecl110_displace_set_topic": "x/set"})
    return got[0], got[3]


@claim(K, ["| Heat-Curve Displace | °C |", "| Heat-Curve Effective Displace | °C |"], (True, True), "translations entity names")
def sensor_names():
    return _names("Heat-Curve Displace", "Heat-Curve Effective Displace")


@claim(K, "the MQTT topics are\npublished first and are never affected", ("mqtt", "number"), "heat_curve:publish order")
def mqtt_first():
    from homeassistant.util import dt as dt_util
    from harness import FakeState
    hass, entry, coord, calls = _coord({"ecl110_displace_set_topic": "x/set", "heat_curve_displace_entity": "number.o"})
    try:
        hass.states.set("number.o", FakeState("0", attributes={"min": -5, "max": 5, "step": 0.5}))
        asyncio.run(coord.async_publish_ecl110_command(2.0, True))
        print("publish order", [(d, s) for d, s, _ in calls])
        return tuple(d for d, s, x in calls if d in ("mqtt", "number"))[:2]
    finally:
        _unfreeze()


@claim(K, ["| `ecl110_displace_set_topic` | *(empty)* |", "| `ecl110_command_topic` | *(empty)* |", "| `ecl110_state_topic` | *(empty)* |"],
       ("", "", ""), "entry_config defaults")
def topics_empty():
    from heatpump_optimizer.entry_config import EntryConfig as E
    e = E.from_mapping({})
    return e.ecl110_displace_set_topic, e.ecl110_command_topic, e.ecl110_state_topic
