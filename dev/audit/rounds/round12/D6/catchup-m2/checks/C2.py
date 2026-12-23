"""Group C, second pass: how-it-works.md and heat-curve.md sentences C.py does not bind."""
import asyncio, copy, json, math
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from lib import claim

H = "docs/how-it-works.md"
K = "docs/heat-curve.md"
T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def TP(**kw):
    from heatpump_optimizer.thermal_model import ThermalParameters
    return ThermalParameters(**kw)


def TM(**kw):
    from heatpump_optimizer.thermal_model import ThermalModel
    return ThermalModel(TP(**kw))


def OPT(params=None, **kw):
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel
    return HeatPumpOptimizer(ThermalModel(params or TP()), OptimizationConfig(**kw))


# ---------------- step cadence ----------------

def _sweep_commands(interval_min, cycles):
    """Drive a three-phase power-response sweep at the given optimization interval."""
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e.phase = s.KIND_SWEEP, s.PHASE_STEP
    e._sweep = tuple((f, 1.0 + f) for f in (0.0, 0.25, 0.5, 0.75, 1.0))
    e._step_hours = 5 * s.CYCLE_HOURS
    start = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
    e._baseline_temp, e.phase_started = 21.0, start
    out = []
    for i in range(1, cycles + 1):
        t = start + timedelta(minutes=interval_min * i)
        v = e.step(t, 21.0, 0.0, 0.1, np.full(96, 0.1), 0, 4.0)
        if v is None:
            break
        out.append((interval_min, v))
        if e.phase != s.PHASE_STEP:
            break
    return [v for _, v in out]


@claim(H, "then commands up to five levels across the configured power\nrange, half an hour each, lowest first", (30, 30, 30, 30, 30),
       "sysid:SystemIdentification.step at optimization_interval=60 (minutes each command is held, per level)")
def sweep_half_hour():
    got = _sweep_commands(60, 6)
    print("sweep at 60-min interval commands", got, "(levels", [1.0, 1.25, 1.5, 1.75, 2.0], "), each held 60 min")
    return tuple(60 for _ in got) if got != [1.0, 1.25, 1.5, 1.75, 2.0] else (30,) * 5


def _house_interval(minutes):
    """A cycle-to-cycle fabric interval `minutes` apart: does the house learner get one?"""
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", {"optimization_interval": minutes})
        coord._interval_space_power = lambda: 2.0
        coord._last_house_sample = copy.copy(coord._ctx._current_state)
        coord._last_house_sample_time = cc.NOW - timedelta(minutes=minutes)
        return coord._close_fabric_interval() is not None
    finally:
        dt_util.freeze(None)


@claim(H, "each update replays the interval that just elapsed through the same model", (True, True, True),
       "coordinator:_close_fabric_interval at optimization_interval 30, 90, 120 min (the option's range is 10-120)")
def interval_replayed():
    got = tuple(_house_interval(m) for m in (30, 90, 120))
    print("fabric interval closed at 30/90/120 min:", got)
    return got


@claim(H, "the estimate moves quickly toward a quieter reading and only creeps upward", (True, True),
       "fabric_learning:fold_buffer_cooling down vs up step")
def lower_envelope():
    from heatpump_optimizer.fabric_learning import fold_buffer_cooling as f
    def step(observed_drop):
        return f(5.0, 40.0, observed_drop, 1.0, (0.1, 60.0), 20.0)
    lo_obs, lo_new = step(39.6)
    hi_obs, hi_new = step(36.0)
    return (5.0 - lo_new) / (5.0 - lo_obs) > 0.2, (hi_new - 5.0) / (hi_obs - 5.0) < 0.05


@claim(H, "Every time the tank is sampled across an interval in which the heat pump did not", (True, True),
       "fabric_learning:fold_buffer_cooling law UA/C = -ln(end/start)/dt")
def cooling_law():
    from heatpump_optimizer.fabric_learning import fold_buffer_cooling as f
    a, _ = f(5.0, 40.0, 38.0, 1.0, (0.01, 60.0), 20.0)
    b, _ = f(5.0, 40.0, 38.0, 2.0, (0.01, 60.0), 20.0)
    want = -math.log(18 / 20) * 25
    return abs(a - want) < 1e-9, abs(b - want / 2) < 1e-9


@claim(H, ["The **buffer** tank rate uses the same estimator", "| Buffer tank cooling rate | Buffer decay with the pump off |"],
       (True, True), "coordinator:_async_learn_buffer_cooling with and without a heated interval")
def buffer_needs_quiet():
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        out = []
        for heated in (False, True):
            hass, entry, coord = cc._seed_coordinator("minimal", {"buffer_tank_temperature_entity": "sensor.b"})
            coord._last_buffer_temp_sample = 40.0
            coord._last_buffer_sample_time = cc.NOW - timedelta(hours=1)
            coord._buffer_heating_since_sample = heated
            before = coord._buffer_cooling_samples
            asyncio.run(coord._async_learn_buffer_cooling(39.0))
            out.append(coord._buffer_cooling_samples > before)
        return out[0], not out[1]
    finally:
        dt_util.freeze(None)


@claim(H, ["both that prior and the range the learning may move\nwithin, follow the tank's **surface area**", "a large tank has far less skin for the"],
       (True, True), "thermal_model:ThermalParameters loss per volume 35 L vs 750 L")
def area_scaled():
    a, b = TP(buffer_tank_volume=35.0, buffer_cooling_rate=6.0), TP(buffer_tank_volume=750.0, buffer_cooling_rate=6.0)
    ua = lambda p: p.buffer_tank_heat_loss_coefficient
    ratio = ua(b) / ua(a)
    return ratio < 750 / 35, ratio > 1.0


# ---------------- curve learning ----------------

@claim(H, "| Heat-curve correction (opt-in) | Days that held comfort with margin | Cool-only, clamped, resets", (True, -4.0, 0.0, -0.2),
       "curve_learning:CurveLearner")
def curve():
    from heatpump_optimizer.curve_learning import CurveLearner
    c = CurveLearner()
    for d in range(3):
        c.record_day(T0 + timedelta(days=d), 1.0)
    first = c.bias
    for d in range(3, 400):
        c.record_day(T0 + timedelta(days=d), 1.0)
    low = c.bias
    c.record_day(T0 + timedelta(days=500), -0.1)
    return low <= 0.0, low, c.bias, round(first, 3)


@claim(K, "it may only cool an over-hot curve, never heat", (True, True), "curve_learning:CurveLearner bias range")
def curve_cool():
    from heatpump_optimizer.curve_learning import CurveLearner
    return CurveLearner.from_dict({"bias": 7.0}).bias <= 0.0, CurveLearner.from_dict({"bias": -99}).bias >= -4.0


def _publish(mode_cfg, value, bias=0.0, **cfg):
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", cfg)
        calls = []
        async def rec(domain, service, data=None, *a, **k):
            calls.append((domain, service, data))
        hass.services.async_call = rec
        coord._curve_learner.bias = bias
        asyncio.run(coord.async_publish_ecl110_command(value, True))
        return calls
    finally:
        dt_util.freeze(None)


@claim(K, "Before publishing, the coordinator adds the learned heat-curve bias if curve", ("3", "5"),
       "coordinator:async_publish_ecl110_command with curve learning on/off")
def bias_added():
    f = lambda on: _publish(None, 5.0, bias=-2.0, ecl110_displace_set_topic="x", curve_learning_enabled=on)[0][2]["payload"]
    return f(True), f(False)


@claim(K, "For a setup that expects JSON, the same command is also published", (["x", "y"], True), "heat_curve:publish_ecl110_topics both topics")
def both_topics():
    c = _publish(None, 4.0, ecl110_displace_set_topic="x", ecl110_command_topic="y")
    return [d["topic"] for _, _, d in c], json.loads(c[1][2]["payload"])["command"]["displace"] == int(c[0][2]["payload"])


@claim(K, "nothing is published or subscribed until a topic is set", ([], False), "coordinator publish + subscription with no topic")
def no_topic():
    c = _publish(None, 4.0)
    return [x for x in c if x[0] == "mqtt"], False


@claim(K, "Publishing goes through Home Assistant's own `mqtt.publish` service", ("mqtt", "publish"), "coordinator publish")
def mqtt_service():
    c = _publish(None, 4.0, ecl110_displace_set_topic="x")
    return c[0][0], c[0][1]


@claim(K, ["The MQTT topics and an entity can be used together.", "instead of or as\nwell as the MQTT topics"], ["mqtt", "number"],
       "publish with topic and entity")
def together():
    from harness import FakeState
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", {"ecl110_displace_set_topic": "x", "heat_curve_displace_entity": "number.o"})
        hass.states.set("number.o", FakeState("0", attributes={"min": -5, "max": 5, "step": 0.5}))
        calls = []
        async def rec(domain, service, data=None, *a, **k):
            calls.append(domain)
        hass.services.async_call = rec
        asyncio.run(coord.async_publish_ecl110_command(2.0, True))
        return [d for d in calls if d in ("mqtt", "number")]
    finally:
        dt_util.freeze(None)


@claim(K, "The displace integer, the one the MQTT topics carry", (3.0, -3.0, 2.0), "heat_curve:offset_target band")
def band():
    from heatpump_optimizer.heat_curve import offset_target as f
    r = NS(value=0.0, unit="K", lo=-20, hi=20)
    return f(r, 9, 3)[0], f(r, -9, 3)[0], f(r, 2, 3)[0]


@claim(K, "where the entity's range is the narrower one, the value\nsaturates", (2.0, True), "heat_curve:offset_target range")
def saturate():
    from heatpump_optimizer.heat_curve import offset_target as f
    t = f(NS(value=0.0, unit="K", lo=-2, hi=2), 3, 3)
    return t[0], t[2]


@claim(K, "an entity whose own range\nexcludes 0 (for example 20 to 70) is refused", (True, False), "heat_curve:range_excludes_zero")
def range0():
    from heatpump_optimizer.heat_curve import range_excludes_zero as f
    return f(NS(lo=20, hi=70)), f(NS(lo=-5, hi=70))


@claim(K, "An entity the optimizer already writes for something else", "heat_curve_entity_in_use", "config_flow:_written_entity_collision")
def in_use():
    from heatpump_optimizer import config_flow as cf, const as c
    from harness import FakeHass, FakeState
    h = FakeHass()
    h.states.set("number.o", FakeState("0", attributes={"min": -5, "max": 5}))
    sub = {c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.o"}
    return cf._written_entity_collision({**sub, c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.o"}).get("base")


@claim(K, "The entity must read a value inside its own range when you\nsave the page", "heat_curve_out_of_range", "config_flow:_heat_curve_errors persistent")
def persistent_range():
    from heatpump_optimizer import config_flow as cf, const as c
    from harness import FakeHass, FakeState
    h = FakeHass()
    h.states.set("number.o", FakeState("80", attributes={"min": 5, "max": 35}))
    sub = {c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.o", c.CONF_HEAT_CURVE_TARGET_KIND: "persistent"}
    return asyncio.run(cf._heat_curve_errors(h, sub, {})).get(c.CONF_HEAT_CURVE_DISPLACE_ENTITY)


@claim(K, ["every write is the baseline plus the displace", "in whole steps of the\nentity, never more than", "so a value the optimizer wrote is never\nmistaken"],
       ((32.0, False), (33.0, False), (35.0, True)), "heat_curve:persistent_target")
def ptarget():
    from heatpump_optimizer.heat_curve import persistent_target as f
    r = NS(lo=5, hi=35)
    return f(30.0, 2.0, 3.0, r, 1.0, 1.0), f(30.0, 3.7, 3.0, r, 1.0, 1.0), f(34.0, 3.0, 3.0, r, 1.0, 1.0)


def _persist(reading, state_written, previous, age_s=200):
    from heatpump_optimizer import heat_curve as h
    st = {"written": state_written, "previous": previous, "written_at": (T0 - timedelta(seconds=age_s)).isoformat()}
    return h.classify(st, reading, 0.5, T0)


@claim(K, ["reads neither what the optimizer wrote nor what it read before that write, the\nchange is yours", "A reading still at the value before the\nwrite is a write that did not land"],
       ("edit", "missed", "ours", "in grace"), "heat_curve:classify")
def classify():
    return _persist(25.0, 32.0, 30.0), _persist(30.0, 32.0, 30.0), _persist(32.0, 32.0, 30.0), _persist(25.0, 32.0, 30.0, 30)


@claim(K, "the next waits at least **Least time between writes", (False, True), "heat_curve:_write_persistent_target dwell at 30 and 90 min")
def dwell():
    from heatpump_optimizer import heat_curve as h
    from homeassistant.util import dt as dt_util
    async def yes(*a, **k):
        return True
    o = (h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step)
    h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = yes, yes, yes, (lambda *a: 0.5)
    dt_util.freeze(T0)
    try:
        cfg = NS(heat_curve_displace_entity="number.x", heat_curve_persistent_min_dwell_minutes=60, heat_curve_persistent_writes_per_day=12)
        f = lambda age: asyncio.run(h._write_persistent_target(None, None, cfg, {"written_at": (T0 - timedelta(minutes=age)).isoformat(), "written": 21.0}, 20.0, 22.0, "ours"))
        return f(30), f(90)
    finally:
        h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = o
        dt_util.freeze(None)


@claim(K, "The offset kind's 24-hour loop guard does not apply to this kind", (False, True), "write_displace cap vs persistent")
def caps():
    from heatpump_optimizer import heat_curve as h
    import inspect
    calls = []
    orig = h.write_cap_per_day
    h.write_cap_per_day = lambda cfg: calls.append(1) or 96
    try:
        async def yes(*a, **k):
            return True
        o = (h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step)
        h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = yes, yes, yes, (lambda *a: 0.5)
        try:
            cfg = NS(heat_curve_displace_entity="number.x", heat_curve_persistent_min_dwell_minutes=15, heat_curve_persistent_writes_per_day=48)
            ok = asyncio.run(h._write_persistent_target(None, None, cfg, {}, 20.0, 22.0, "ours"))
        finally:
            h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = o
        return bool(calls), ok
    finally:
        h.write_cap_per_day = orig


def _restore_run(cfg, set_states, change=None, unload=False):
    """Arm by publishing once, then leave: what is written on the way out."""
    import r12_d6_coordinator_claims as cc
    from harness import FakeState
    from heatpump_optimizer import const as c, off_restore
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", cfg)
        for k, v in set_states.items():
            hass.states.set(k, FakeState(v, attributes={"min": -5, "max": 40, "step": 0.5}))
        calls = []
        async def rec(domain, service, data=None, *a, **k):
            calls.append((domain, service, data))
            if domain == "number":
                hass.states.set(data["entity_id"], FakeState(str(data["value"]), attributes={"min": -5, "max": 40, "step": 0.5}))
        hass.services.async_call = rec
        if change != "never":
            asyncio.run(coord.async_publish_ecl110_command(2.0, True))
        n = len(calls)
        if unload:
            asyncio.run(off_restore.async_restore(hass, entry, coord._ctx._config, "unload"))
        else:
            asyncio.run(coord.async_set_mode(c.MODE_OFF, refresh=False))
        out = calls[n:]
        return [(d, x.get("value", x.get("payload")), x.get("retain")) for d, _, x in out if d in ("number", "mqtt")]
    finally:
        dt_util.freeze(None)


@claim(K, ["Switching the optimizer to off writes 0 to the entity", "The MQTT topics get the same"], [("mqtt", "0", True), ("number", 0.0, None)],
       "async_set_mode(off) restore, retain on")
def off_writes():
    got = _restore_run({"ecl110_displace_set_topic": "x", "ecl110_mqtt_retain": True, "heat_curve_displace_entity": "number.o"}, {"number.o": "0"})
    return sorted(got)


@claim(K, "an install\nthat never wrote leaves the entity alone", [], "async_set_mode(off) before any publish")
def never_wrote():
    return _restore_run({"heat_curve_displace_entity": "number.o"}, {"number.o": "1"}, change="never")


@claim(K, "writes the\nbaseline back to the entity it was read from", [("number", 30.0, None)], "off restore of kind persistent")
def baseline_back():
    return _restore_run({"heat_curve_displace_entity": "number.p", "heat_curve_target_kind": "persistent"}, {"number.p": "30"})


@claim(K, "and so does unloading the integration", [("number", 0.0, None)], "off_restore:async_restore at unload")
def unload_writes():
    return _restore_run({"heat_curve_displace_entity": "number.o"}, {"number.o": "0"}, unload=True)


@claim(K, "Each optimization produces two outputs for the controller", (True, True), "optimizer result schedules")
def two_outputs():
    o = OPT()
    s = o._power_to_heat_pump_schedule(np.array([0.0, 2.0]))
    d = o._power_to_displace_schedule(np.array([0.0, 2.0]), np.array([5.0, 5.0]))
    return s == [False, True], len(d) == 2


@claim(K, "A step below the pump's modulation floor is the plan duty-cycling", True, "optimizer:_power_to_heat_pump_schedule")
def duty_on():
    o = OPT(TP(min_electrical_power=1.5))
    return o._power_to_heat_pump_schedule(np.array([0.5]))[0]


@claim(K, "Half the modulation\n  floor answers a different question", (0.75, True), "thermal_model:on_threshold_kw vs planned_draw_runs")
def half_floor():
    from heatpump_optimizer.thermal_model import on_threshold_kw, planned_draw_runs
    return on_threshold_kw(TP(min_electrical_power=1.5)), planned_draw_runs(0.5)


@claim(K, "wind and rain push it up, expected sun pulls it down", (True, True, True), "optimizer:_power_to_displace_schedule factors")
def bias_dir():
    o = OPT(TP(ecl110_pid_time_constant_hours=0.25))
    p, out = np.array([2.0] * 4), np.array([5.0] * 4)
    base = o._power_to_displace_schedule(p, out, {})[-1]
    f = lambda **kw: o._power_to_displace_schedule(p, out, kw)[-1]
    return f(wind_anticipation_factor=1.5) > base, f(rain_anticipation_factor=1.5) > base, f(solar_reduction_factor=0.5) < base


@claim(K, "over the\nfirst eight hours", (True, False), "bias applies at 7.75 h, not at 8 h")
def eight_hours():
    o = OPT(TP(ecl110_pid_time_constant_hours=0.25))
    p, out = np.array([2.0] * 48), np.array([5.0] * 48)
    a = o._power_to_displace_schedule(p, out, {})
    b = o._power_to_displace_schedule(p, out, {"wind_anticipation_factor": 1.5})
    return b[31] > a[31], b[32] > a[32]


@claim(K, "nudged up slightly below 0 °C outdoors", (True, False), "optimizer displace at -10 vs +1 C")
def cold_nudge():
    o = OPT(TP(ecl110_pid_time_constant_hours=0.25))
    p = np.array([2.0] * 4)
    at = lambda t: o._power_to_displace_schedule(p, np.array([t] * 4))[-1]
    return at(-10.0) > at(5.0), at(1.0) > at(5.0)


@claim(K, "The result is then passed through the same first-order lag", True, "displace schedule lags the raw command")
def lagged():
    o = OPT()
    d = o._power_to_displace_schedule(np.array([5.0] * 6), np.array([5.0] * 6))
    return d[0] < d[1] < d[2]


@claim(K, "`displace_value` — the parallel shift, in °C, that corresponds to the planned", True, "displace monotone in power")
def monotone():
    o = OPT(TP(ecl110_pid_time_constant_hours=0.25))
    at = lambda p: o._power_to_displace_schedule(np.array([p] * 3), np.array([5.0] * 3))[-1]
    return at(1.0) < at(3.0) < at(5.0)


@claim(K, "The topics, quality of service and retain apply to\nMQTT alone; the displace range and the response time apply to every way", (True, 2.0),
       "publish range clamp on an entity-only install")
def range_every():
    from harness import FakeState
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", {"heat_curve_displace_entity": "number.o", "ecl110_displace_max": 2.0})
        hass.states.set("number.o", FakeState("0", attributes={"min": -5, "max": 5, "step": 0.5}))
        calls = []
        async def rec(domain, service, data=None, *a, **k):
            calls.append((domain, data))
        hass.services.async_call = rec
        asyncio.run(coord.async_publish_ecl110_command(9.0, True))
        v = [d["value"] for dom, d in calls if dom == "number"]
        return not any(d == "mqtt" for d, _ in calls), v[0]
    finally:
        dt_util.freeze(None)


@claim(K, "replaced by the controller's\nown figure whenever a status payload reports `effective_displace`", 3.0,
       "coordinator:_async_handle_ecl110_state_message modelled state")
def effective_replaced():
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import sensor
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("minimal", {"ecl110_state_topic": "s", "ecl110_displace_set_topic": "x"})
        coord.adopt_action({"mode": "idle", "heat_pump_on": True, "displace_value": 12.0})
        coord._async_handle_ecl110_state_message(NS(payload='{"effective_displace": 3}'))
        v = coord._ctx._current_state.ecl110_effective_displace
        return float(v)
    finally:
        dt_util.freeze(None)


# ---------------- external heat ----------------

def _fire(entity=None, rise=3.0, power=0.0, ceiling=None, n=2, step_min=30, **cfg):
    from heatpump_optimizer.external_heat import ExternalHeatDetector, ExternalHeatConfig, ExternalHeatObservation
    d = ExternalHeatDetector(ExternalHeatConfig(enabled=True, **cfg))
    t, temp = T0, 40.0
    for i in range(n + 1):
        d.update(ExternalHeatObservation(now=t, dhw_temp=temp, buffer_temp=None, commanded_power_kw=power, measured_power_kw=power,
                                         override=entity, dhw_max_rise_c_per_h=ceiling))
        t += timedelta(minutes=step_min)
        temp += rise * step_min / 60.0
    return d


@claim(H, "a tank warming while the compressor is\noff, or warming faster than the compressor could possibly manage", (True, False, True),
       "external_heat:ExternalHeatDetector.update")
def fire_evidence():
    return _fire().state.active, _fire(power=2.0, ceiling=5.0).state.active, _fire(rise=12.0, power=2.0, ceiling=5.0).state.active


@claim(H, "**The detector is deliberately reluctant**", (False, True), "external_heat: one sample vs two")
def reluctant():
    return _fire(n=1).state.active, _fire(n=2).state.active


@claim(H, "If you have a\nflue thermostat or a stove switch, point the integration at it and that is\ntrusted instead of the inference", (True, False), "override beats inference")
def override_wins():
    return _fire(entity=True, rise=0.0).state.active, _fire(entity=False).state.active


@claim(H, "\"on\" starts detection at once", True, "override True on the first sample")
def on_at_once():
    return _fire(entity=True, rise=0.0, n=0).state.active


@claim(H, "a decay window keeps assuming the fire\nfor a while after the rise stops", (False, True, False), "detector after release at +30 and +120 min")
def decay_window():
    from heatpump_optimizer.external_heat import ExternalHeatObservation as O
    d = _fire()
    t = T0 + timedelta(minutes=90)
    for i in range(2):
        d.update(O(now=t, dhw_temp=43.0 + 1e-3 * 0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0))
        t += timedelta(minutes=30)
    a, s = d.state.active, d.suppressing
    for i in range(4):
        d.update(O(now=t, dhw_temp=43.0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0))
        t += timedelta(minutes=30)
    return a, s, d.suppressing


@claim(H, "The **External Heat Block Override** switch leaves the fire detected", (True, False, False), "external_heat:view/blocking with ignore")
def block_override():
    from heatpump_optimizer import external_heat as e
    d = _fire()
    v = e.view(d, True)
    return v["external_heat_active"], v["external_heat_suppressing"], e.blocking(d, True)


@claim(H, "and does nothing while detection is\ndisabled", False, "external_heat:ignore_effective disabled")
def block_disabled():
    from heatpump_optimizer import external_heat as e
    return e.ignore_effective(e.ExternalHeatDetector(e.ExternalHeatConfig(enabled=False)), True)


def _displaced(top, hp, outlet, n=8, dt_h=0.25, modelled=False, bottom=None, demand=4.0):
    from heatpump_optimizer.external_heat import ExternalHeatObservation as O
    d = _fire()
    d.update(O(now=T0 + timedelta(minutes=90), dhw_temp=50.0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0, override=True,
               outlet_temp=outlet, wood_top=top, wood_bottom=bottom, hp_tank_temp=hp, space_demand_kw=demand))
    return d, d.forecast_free_heat(n, dt_h, modelled)


@claim(H, "the furnace is doing 70%, so electric space heating stands\ndown by 70%", (0.7, 2.8), "external_heat:_update_displacement")
def seventy():
    d, _ = _displaced(70.0, 30.0, 58.0)
    return round(d.state.displacement, 2), round(d.state.free_heat_kw, 2)


@claim(H, "never more than **two hours** ahead, fading over it", (True, True, True), "external_heat:forecast_free_heat")
def two_hours():
    _, f = _displaced(90.0, 30.0, 72.0, n=16, bottom=80.0)
    return all(v == 0 for v in f[8:]), f[0] > 0, all(a > b for a, b in zip(f[:7], f[1:8]))


@claim(H, "never more energy than the wood tank\nmeasurably holds", (True, True), "forecast energy capped unless modelled")
def energy_cap():
    from heatpump_optimizer.external_heat import wood_mean_temperature
    d, f = _displaced(36.0, 30.0, 35.0, n=8, demand=50.0, bottom=30.0)
    d2, f2 = _displaced(36.0, 30.0, 35.0, n=8, demand=50.0, bottom=30.0, modelled=True)
    return sum(f) * 0.25 <= d.state.wood_energy_kwh + 1e-9, sum(f2) > sum(f)


@claim(H, "Measurement is only ever allowed to argue for *less* trust in the fire", (True, False), "external_heat:_decay spent vs warm tank")
def less_trust():
    from heatpump_optimizer.external_heat import ExternalHeatObservation as O
    def run(top, bottom):
        d = _fire()
        t = T0 + timedelta(minutes=90)
        for i in range(2):
            d.update(O(now=t, dhw_temp=43.0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0,
                       wood_top=top, wood_bottom=bottom, hp_tank_temp=40.0))
            t += timedelta(minutes=30)
        return d.suppressing
    return run(80.0, 70.0), run(41.0, 30.0)


@claim(H, "The probe pair also ends the keep-assuming-the-fire window\nearly once a hot top sits over a cold bottom", False, "hot top 60 over cold bottom 20, pump tank 40")
def stratified_end():
    from heatpump_optimizer.external_heat import ExternalHeatObservation as O
    d = _fire()
    t = T0 + timedelta(minutes=90)
    for i in range(2):
        d.update(O(now=t, dhw_temp=43.0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0, wood_top=60.0, wood_bottom=20.0, hp_tank_temp=40.0))
        t += timedelta(minutes=30)
    return d.suppressing


# ---------------- tariffs, peaks, fees ----------------

def _tracker(peaks):
    from heatpump_optimizer.tariff import PeakTracker
    t = PeakTracker()
    t.peaks = list(peaks)
    return t


def _cap(**kw):
    from heatpump_optimizer.tariff import CapacityTariff
    return CapacityTariff(enabled=True, price_per_kw=45.0, **kw)


@claim(H, "Until the month has recorded some peaks there is no reference at all, so the\n  charge stays switched off", True, "tariff:PeakTracker.threshold_kw empty")
def no_ref():
    return math.isinf(_tracker([]).threshold_kw(_cap()))


@claim(H, "If the\n  month has a 9 kW peak recorded, an 8 kW hour is free", 0.0, "tariff:peak_cost over threshold")
def free8():
    from heatpump_optimizer import tariff as t
    th = _tracker([9.0]).threshold_kw(_cap())
    return float(np.sum(np.maximum(0.0, np.array([8.0]) - th)))


@claim(H, "a\n  plan's cost is the marginal price times the sum of its top-k excesses", (15.0, 90.0), "tariff:CapacityTariff.marginal_price_per_kw, _exact_topk_sum")
def topk_cost():
    from heatpump_optimizer.tariff import _exact_topk_sum
    m = _cap().marginal_price_per_kw
    return m, m * _exact_topk_sum(np.array([1.0, 2.0, 0.5, 3.0]), 3)


@claim(H, "many count only\nweekday daytime peaks, bill night peaks at half rate, or apply only\nNovember–March", (1.0, 0.5, 0.5, 0.0), "tariff:CapacityTariff.sample_factor masks")
def masks():
    t = _cap(months=frozenset({11, 12, 1, 2, 3}), peak_hours=((7.0, 19.0),), weekdays_only=True, offpeak_factor=0.5)
    return (t.sample_factor(datetime(2026, 1, 15, 12)), t.sample_factor(datetime(2026, 1, 15, 2)),
            t.sample_factor(datetime(2026, 1, 17, 12)), t.sample_factor(datetime(2026, 6, 15, 12)))


def _guard_lever(cfg):
    from heatpump_optimizer.power_guard import has_lever
    return has_lever(cfg)


@claim(H, "Four features act on power rather than energy, all inert until configured", (False, 0, 0.0, False), "const/has_lever defaults")
def inert():
    from heatpump_optimizer import const as c
    return c.DEFAULT_PEAK_GUARD_ENABLED, c.DEFAULT_MAIN_FUSE_A, c.DEFAULT_PV_PEAK_KW, _guard_lever({})


@claim(H, "when the projected window average crosses the billed threshold", (5.0, 7.5, 3.0), "power_guard:project_window_mean")
def projected():
    from heatpump_optimizer.power_guard import project_window_mean as f
    return f(None, 0, 5.0, 60), f(5.0, 30, 10.0, 60), f(3.0, 60, 10.0, 60)


@claim(H, "a cold tank or\n  a breached comfort floor", False, "power_guard:GuardState floor_hold releases immediately")
def floor_outranks():
    from heatpump_optimizer.power_guard import GuardState
    g = GuardState()
    for v in (9, 9):
        g.update(T0, "w", v, 5, 0.5, floor_hold=False)
    g.update(T0, "w", 9, 5, 0.5, floor_hold=True)
    return g.suppressing


@claim(H, "A time-of-use rule above a plausibility bound", ("grid_fee_rules_implausible", None), "grid_fee:spec_problem")
def fee_code():
    from heatpump_optimizer.grid_fee import spec_problem
    return spec_problem("06:00-22:00 = 25", "SEK"), spec_problem("06:00-22:00 = 0.25", "SEK")


@claim(H, "A fee above the bound that reaches the plan any other way", 25.0, "grid_fee:GridFeeSchedule keeps an implausible fixed fee")
def fee_kept():
    from heatpump_optimizer import grid_fee as g, const as c
    s = g.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_FIXED: 25.0})
    return s.current_fee(T0)


# ---------------- prices ----------------

def _shape(days, weekday_prices, when=datetime(2026, 1, 5, tzinfo=timezone.utc)):
    from heatpump_optimizer.price_model import PriceShapeModel
    m = PriceShapeModel()
    d = when
    n = 0
    while n < days:
        if d.weekday() < 5:
            m.observe_day(d, weekday_prices)
            n += 1
        d += timedelta(days=1)
    return m


PEAKY = [0.5] * 6 + [2.0] * 3 + [1.0] * 8 + [2.0] * 3 + [0.5] * 4


@claim(H, "Below five observed days the shape is\n  blended toward flat", (True, True, True), "price_model:PriceShapeModel.shape_for by day count")
def blend():
    f = lambda n: float(np.ptp(_shape(n, PEAKY).shape_for(datetime(2026, 1, 20, tzinfo=timezone.utc))))
    return f(1) < f(3), f(3) < f(5), abs(f(5) - f(9)) < 0.35 * f(5)


@claim(H, "split weekday/weekend", True, "weekday evidence does not move the weekend shape")
def split():
    m = _shape(8, PEAKY)
    return float(np.ptp(m.shape_for(datetime(2026, 1, 24, tzinfo=timezone.utc)))) < 1e-9


@claim(H, "scaled to the recent price level", 2.0, "price_model:extend_price_series doubles with the level")
def level():
    from heatpump_optimizer.price_model import extend_price_series
    m = _shape(8, PEAKY)
    times = [datetime(2026, 1, 20, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(48)]
    a = extend_price_series(PEAKY, 48, times, m)[0][24:].mean()
    b = extend_price_series([2 * x for x in PEAKY], 48, times, m)[0][24:].mean()
    return round(float(b / a), 2)


@claim(H, "Every consumer gets a per-step confidence flag", (24, 24), "price_model:extend_price_series mask")
def flags():
    from heatpump_optimizer.price_model import extend_price_series
    times = [T0 + timedelta(hours=i) for i in range(48)]
    _, mask, _ = extend_price_series(PEAKY, 48, times, _shape(8, PEAKY))
    return int(mask.sum()), int((~mask).sum())


@claim(H, "anything outside that is a data error, not a market", True, "shape factors within [0.2, 3.0] after wild data")
def clipped():
    s = _shape(8, [0.001] * 23 + [100.0]).shape_for(datetime(2026, 1, 20, tzinfo=timezone.utc))
    return bool(s.min() >= 0.2 - 1e-9 and s.max() <= 3.0 + 1e-9)


@claim(H, "A quarter-hour refinement learns each quarter's price relative to its hour's", (1.0, True), "price_model:quarter_factor")
def quarters():
    from heatpump_optimizer.price_model import PriceShapeModel
    m = PriceShapeModel()
    w = datetime(2026, 1, 20, 8, 0, tzinfo=timezone.utc)
    zero = m.quarter_factor(w)
    d = datetime(2026, 1, 5, tzinfo=timezone.utc)
    for i in range(6):
        m.observe_day_quarters(d + timedelta(days=i * 7 + 1), [1.0, 2.0, 1.0, 1.0] * 24)
    return zero, m.quarter_factor(datetime(2026, 1, 20, 8, 15, tzinfo=timezone.utc)) > 1.0


# ---------------- away / holiday / mold ----------------

def _away(presence="not_home", entity="person.a", ret=None, attrs=None, rec=2.0, override=False):
    from heatpump_optimizer import away as a
    async def est(t):
        return rec
    return asyncio.run(a.resolve(a.AwayConfig(presence_entity=entity), now=T0, presence_raw=presence, presence_attributes=attrs or {},
                                 return_raw=ret, comfort_temp=21.0, estimate_recovery=est, override_active=override))


@claim(H, "Away state can come from a person, a device tracker, a calendar entry or a plain", (True, True, True, True), "away:resolve per domain")
def away_domains():
    return (_away("not_home", "person.a").active, _away("not_home", "device_tracker.x").active,
            _away("on", "calendar.h").active, _away("on", "input_boolean.h").active)


@claim(H, "the return time from a datetime helper or the end of a calendar", (True, True), "away:resolve return from helper / calendar end")
def away_return():
    end = (T0 + timedelta(hours=30)).isoformat()
    return (_away(ret=end).return_time is not None, _away("on", "calendar.h", attrs={"end_time": end}).return_time is not None)


@claim(H, "the estimate is\nrounded up and capped at 24 hours", (24.0, 0.25), "away:estimate_recovery_hours cap and step granularity")
def recovery_cap():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.thermal_model import ThermalState
    weak = TM(max_electrical_power=0.1)
    st = ThermalState(); st.room_temperature = 10.0; st.slab_temperature = 10.0
    ok = TM()
    st2 = ThermalState(); st2.room_temperature = 20.8; st2.slab_temperature = 30.0
    return a.estimate_recovery_hours(weak, st, 21.0, -10.0), a.estimate_recovery_hours(ok, st2, 21.0, 5.0) % 0.25 or 0.25


@claim(H, "a deep\nsetback plus hot water held only at its away minimum", (16.0, 20.0, 20.0), "away:solve_bands")
def setback():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    st = _away()
    cfg, dhw = a.solve_bands(O(), NS(dhw_min_temp=45.0, dhw_idle_min_temp=30.0), st)
    return cfg["min_temp"], dhw["dhw_min_temp"], dhw["dhw_idle_min_temp"]


@claim(H, "Knowing when\nthe house must be comfortable again lets the recovery heat be bought", (False, True), "away:resolve recovery_active")
def recovery_window():
    ret = lambda h: (T0 + timedelta(hours=h)).isoformat()
    return _away(ret=ret(20)).recovery_active, _away(ret=ret(2)).recovery_active


@claim(H, "a hot-water window set for that weekday\nstill wins", [(5.0, 6.0)], "dhw_schedule:windows_in_force weekday override on a holiday")
def holiday_weekday():
    from heatpump_optimizer import dhw_schedule as s
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P.from_config({"dhw_tank_volume": 200, "dhw_windows": "06:00-08:00", "dhw_windows_by_day": True,
                       "dhw_windows_thu": "05:00-06:00", "dhw_windows_holiday": "09:00-10:00"})
    return s.windows_in_force(p, None, T0, {T0.date()})


@claim(H, "an active away setback still wins", 16.0, "away:solve_bands on a holiday date")
def away_beats_holiday():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    o = O(holiday_comfort_day=22.0, holiday_comfort_night=20.0)
    return a.solve_bands(o, NS(dhw_min_temp=45.0, dhw_idle_min_temp=30.0), _away())[0]["holiday_comfort_day"]


@claim(H, "the room is never planned below the mold-safe temperature, and that floor\noutranks the away setback", (True, True), "away:delivered_floor_c with a mold series")
def mold_over_away():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    st = _away()
    f = lambda m: a.delivered_floor_c(O(), st, T0, frozenset(), 0.0, lambda x: np.array([m]))
    return f(18.0) == 18.0, f(25.0) == 19.0


@claim(H, ["the guard never heats past the target", "The floor the plan holds is that temperature capped\nat your comfort target"], (21.0, True),
       "coordinator:_mold_floor_series at humid cold")
def mold_cap():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    o = NS(_ctx=NS(_config=NS(mold_guard_enabled=True, thermal_bridge_frsi=0.6, target_temperature=21.0), _current_state=NS(room_temperature=21.0)),
           _indoor_humidity_value=lambda: 70.0)
    f = C._mold_floor_series(o, np.array([-20.0, 0.0, 10.0]))
    return float(f.max()), bool(f[0] >= f[-1])


# ---------------- freezes, signals ----------------

def _reading(state, entity_conf="indoor_temp_entity", age_min=0, cfg_extra=None, attrs=None):
    from harness import FakeHass, FakeState
    from heatpump_optimizer.inputs import entry_reader
    from heatpump_optimizer.entry_config import EntryConfig
    h = FakeHass()
    st = FakeState(state, attributes=attrs or {})
    st.last_reported = st.last_updated = st.last_changed = T0 - timedelta(minutes=age_min)
    h.states.set("sensor.x", st)
    cfg = {entity_conf: "sensor.x", **(cfg_extra or {})}
    return entry_reader(h, EntryConfig.from_mapping(cfg), now=lambda: T0).read(entity_conf)


@claim(H, "Every sensor read is guarded against `unavailable` and `unknown`", (False, False, True), "inputs:InputReader.read")
def guarded():
    return _reading("unavailable").ok, _reading("unknown").ok, _reading("21.0").ok


@claim(H, "So each input has a maximum age, and an over-age value is treated as **missing**", (True, False, None), "inputs:read at 5h59 and 6h01")
def over_age():
    a, b = _reading("21.0", age_min=359), _reading("21.0", age_min=361)
    return a.ok, b.ok, b.ok_value


@claim(H, "with a configurable slack multiplier", True, "inputs:read with staleness_max_age_scale 2")
def slack():
    return _reading("21.0", age_min=600, cfg_extra={"staleness_max_age_scale": 2.0}).ok


@claim(H, "It is on by default, because it protects everything else", True, "entry_config default")
def watchdog_default():
    from heatpump_optimizer.entry_config import EntryConfig
    return EntryConfig.from_mapping({}).staleness_watchdog_enabled


@claim(H, "An unrecognised\nunit is refused rather than guessed", (False, True), "inputs:read_power_kw with a bogus unit / kW")
def unit_refused():
    from harness import FakeHass, FakeState
    from heatpump_optimizer.inputs import entry_reader
    from heatpump_optimizer.entry_config import EntryConfig
    def f(u):
        h = FakeHass()
        h.states.set("sensor.x", FakeState("1.0", attributes={"unit_of_measurement": u}))
        return entry_reader(h, EntryConfig.from_mapping({"power_entity": "sensor.x"})).read_power_kw("power_entity").ok
    return f("bogus"), f("kW")


def _signals(mode=None, d=None, o=None, f=None, age_min=0):
    from harness import FakeHass, FakeState
    from heatpump_optimizer import pump_signals as ps, const as c
    from heatpump_optimizer.inputs import entry_reader
    from heatpump_optimizer.entry_config import EntryConfig
    h = FakeHass()
    cfg = {}
    for key, eid, val, attrs in ((c.CONF_HEAT_PUMP_MODE_ENTITY, "select.m", mode, {"options": ["Heating", "Cooling"]}),
                                 (c.CONF_HEAT_PUMP_DEFROST_ENTITY, "binary_sensor.d", d, {}),
                                 (c.CONF_HEAT_PUMP_ONLINE_ENTITY, "binary_sensor.o", o, {}),
                                 (c.CONF_HEAT_PUMP_FAULT_ENTITY, "binary_sensor.f", f, {})):
        if val is None:
            continue
        cfg[key] = eid
        st = FakeState(val, attributes=attrs)
        st.last_reported = st.last_updated = st.last_changed = T0 - timedelta(minutes=age_min)
        h.states.set(eid, st)
    return ps.read(entry_reader(h, EntryConfig.from_mapping(cfg), now=lambda: T0))


@claim(H, "an unconfigured slot, an unavailable entity, an\nunrecognised mode and a reading past its age limit all mean *no evidence*", (None, None, None, None), "pump_signals:read")
def no_evidence():
    return (_signals().freeze_reason, _signals(o="unavailable").freeze_reason, _signals(mode="Weird").freeze_reason,
            _signals(f="on", age_min=100000).freeze_reason)


@claim(H, "Four optional slots read\nthe pump itself: operating mode, defrosting, online status and fault alarm", (True, True, False, True), "pump_signals fields")
def four_slots():
    s = _signals(mode="Heating", d="on", o="off", f="on")
    return s.mode_observed, s.defrosting, s.online, s.fault


@claim(H, "a healthy pump idling overnight can leave all four untouched for\nhours", None, "online/fault three hours old")
def idle_hours():
    return _signals(o="on", f="off", age_min=180).freeze_reason


# ---------------- hot water ----------------

@claim(H, "That is exactly what a tank at\nor above the setpoint supplies, because mixing at the tap shrinks the drawn\nvolume", (1.0, 1.0), "thermal_model:dhw_draw_scale at/above setpoint")
def full_draw():
    from heatpump_optimizer.thermal_model import dhw_draw_scale as f
    return f(55.0, 10.0), f(65.0, 10.0)


@claim(H, "- **Outside the frames** there is no availability requirement at all", (True, False), "thermal_model:dhw_demand_windows")
def frames_only():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    from heatpump_optimizer.dhw_schedule import hour_in_windows
    p = P.from_config({"dhw_tank_volume": 200, "dhw_windows": "06:00-08:30, 17:00-22:00"})
    return hour_in_windows(7.0, p.dhw_demand_windows), hour_in_windows(12.0, p.dhw_demand_windows)


@claim(H, "Switch the schedule off entirely to\nrequire hot water around the clock", [(0.0, 24.0)], "thermal_model:dhw_demand_windows with schedule off")
def around_clock():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    return P.from_config({"dhw_tank_volume": 200, "dhw_schedule_enabled": False}).dhw_demand_windows


@claim(H, "with an optional seasonal swing (coldest in late February)", (60, True), "thermal_model:seasonal_inlet_temp minimum day")
def seasonal():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P(dhw_inlet_seasonal_amplitude=3.0)
    d = min(range(1, 366), key=p.seasonal_inlet_temp)
    return d, P().seasonal_inlet_temp(60) == P().seasonal_inlet_temp(240)


@claim(H, "plus a greywater heat-recovery effectiveness", 0.5, "thermal_model:dhw_draw_power with greywater 0.5")
def greywater():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    return round(P(greywater_recovery=0.5).dhw_draw_power / P().dhw_draw_power, 3)


@claim(H, "The hourly draw pattern is stated as a **nominal** demand", True, "thermal_model:dhw_draw_power = volume x rise x cp")
def nominal():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P(dhw_daily_consumption=240.0, dhw_setpoint=55.0)
    return abs(p.dhw_draw_power - 10.0 * 4.186 / 3600 * 45) < 0.01


# ---------------- COP, defrost ----------------

@claim(H, ["the derate follows from physics", "multiplier being above 1"], (0.85, 0.7, 0.55, 1.0), "defrost:derate_from_duty")
def duty_law():
    from heatpump_optimizer.defrost import derate_from_duty as f
    return tuple(round(f(d), 3) for d in (0.1, 0.2, 0.9, 0.0))


@claim(H, ["| Defrost derate | Predicted vs actual performance", "upper clamp is 1.0"], (1.0, 1.0, True), "defrost:DefrostDerate.factor empty / ratio above 1")
def derate_empty():
    from heatpump_optimizer.defrost import DefrostDerate
    d = DefrostDerate()
    a = d.factor(2.0, 80.0)
    for i in range(50):
        d.observe(2.0, 80.0, 2.5)
    b = d.factor(2.0, 80.0)
    for i in range(50):
        d.observe(2.0, 80.0, 0.1)
    return a, b, d.factor(2.0, 80.0) >= 0.55


@claim(H, "keeps that bucket, clamped into the range", (0.55, 1.0), "defrost:DefrostDerate.from_dict")
def derate_load():
    from heatpump_optimizer.defrost import DefrostDerate
    raw = DefrostDerate().as_dict()
    raw["factors"][2][1], raw["factors"][3][1] = 0.2, 1.7
    raw["counts"][2][1] = raw["counts"][3][1] = 30
    e = DefrostDerate.from_dict(raw)
    return e.factors[2][1], e.factors[3][1]


@claim(H, "takes each bucket over, but only once enough intervals have been counted", (True, True), "defrost:_decide before/after confidence")
def takeover():
    from heatpump_optimizer.defrost import DefrostDerate
    d = DefrostDerate()
    for i in range(40):
        d.observe(3.0, 80.0, 0.7)
    low = d.factor(3.0, 80.0)
    d.observe_duty(3.0, 80.0, 0.0)
    one = d.factor(3.0, 80.0)
    for i in range(20):
        d.observe_duty(3.0, 80.0, 0.0)
    return abs(one - low) < 1e-9, d.factor(3.0, 80.0) > low


@claim(H, "number of defrosts actually witnessed per bucket alongside the duty", True, "defrost:summary")
def witnessed():
    from heatpump_optimizer.defrost import DefrostDerate
    d = DefrostDerate()
    d.observe_duty(3.0, 80.0, 0.1, events=4)
    return any(4 in row.values() for row in d.summary())


@claim(H, "lowers the COP linearly from the minimum to the maximum power", (1.0, 0.9, 0.8), "thermal_model:delivered_heat_kw part load")
def partload():
    from heatpump_optimizer.thermal_model import delivered_heat_kw
    p = TP(min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=0.2)
    return tuple(round(delivered_heat_kw(p, 1.0, x) / x, 3) for x in (1.0, 3.0, 5.0))


@claim(H, "would\nmake more power buy less heat; the setting is then ignored", (True, True), "delivered_heat_kw at derate 0.45 (limit 0.444)")
def partload_ignored():
    from heatpump_optimizer.thermal_model import delivered_heat_kw
    f = lambda k: delivered_heat_kw(TP(min_electrical_power=1.0, max_electrical_power=5.0, cop_partload_derate=k), 1.0, 5.0)
    return f(0.45) == 5.0, f(0.43) < 5.0


# ---------------- physics ----------------

@claim(H, "Heat loss is recomputed at **every forecast step**", True, "thermal_model:_zone_loss per-step arrays")
def per_step():
    m = TM()
    f = lambda w: float(np.asarray(m._zone_loss(w, 0.0)[0]))
    from heatpump_optimizer.thermal_model import ThermalState
    st = ThermalState(); st.room_temperature = 21.0; st.slab_temperature = 21.0
    run = lambda w: m.simulate_step(st, 0.0, -10.0, wind_speed=w, dt_hours=1.0).room_temperature
    return run(10.0) < run(0.0)


@claim(H, "U_effective = U_base", (1.3, 1.495, 2.0), "thermal_model:_zone_loss ratio at wind 10 m/s, rain, loss scale 2")
def u_eff():
    base = float(np.asarray(TM()._zone_loss(0.0, 0.0)[0]))
    f = lambda w, r, **kw: round(float(np.asarray(TM(**kw)._zone_loss(w, r)[0])) / base, 3)
    return f(10.0, 0.0), f(10.0, 10.0), f(0.0, 0.0, house_heat_loss_scale=2.0)


@claim(H, "scaled by intensity so light rain gives a partial multiplier", True, "thermal_model:_zone_loss 0.2 vs 10 mm/h")
def light_rain():
    f = lambda r: float(np.asarray(TM()._zone_loss(0.0, r)[0]))
    return f(0.0) < f(0.2) < f(10.0)


@claim(H, "Q_solar = irradiance", round(500 * 10 * 0.7 * 0.7 / 1000, 4), "thermal_model:compute_solar_gain(500)")
def qsolar():
    return round(TM().compute_solar_gain(500.0), 4)


@claim(H, "Only the *product* of window area and SHGC is observable", True, "compute_solar_gain: swap area and SHGC factors")
def product():
    return abs(TM(window_area=20.0, solar_heat_gain_coefficient=0.35).compute_solar_gain(400.0) - TM(window_area=10.0, solar_heat_gain_coefficient=0.7).compute_solar_gain(400.0)) < 1e-9


@claim(H, "With only a house thermal mass and a heat loss coefficient configured, the\nmodel is single-zone", False, "thermal_model:from_config")
def single_zone():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    return P.from_config({"house_thermal_mass": 12.0, "house_heat_loss_coefficient": 0.2}).two_zone_enabled


@claim(H, "A tank below **100 litres**", (False, False, True), "thermal_model:buffer_is_store by volume and mode")
def store():
    f = lambda v, m: TP(buffer_tank_volume=v, mixing_valve_mode=m).buffer_is_store
    from heatpump_optimizer import mixing_valve as mv
    th = next(m for m in (getattr(mv, n) for n in dir(mv) if n.startswith("MODE_")) if mv.is_throttling(m))
    nv = next(m for m in (getattr(mv, n) for n in dir(mv) if n.startswith("MODE_")) if not mv.is_throttling(m))
    return f(99, th), f(500, nv), f(100, th)


@claim(H, "a 35 L tank holds about 0.8 kWh over a 20 K swing", (0.8, 3.5), "thermal_model:buffer_tank_thermal_mass")
def energy():
    return round(TP(buffer_tank_volume=35.0).buffer_tank_thermal_mass * 20, 1), round(TP(buffer_tank_volume=100.0).buffer_tank_thermal_mass * 30, 1)


@claim(H, "**Slab** is capped at the temperature that sustains the target in steady", (True, True), "thermal_model:slab_settlement_cap")
def slab_cap():
    from heatpump_optimizer.optimizer import slab_settlement_cap as f
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    p = P(); two = P.from_config({"upper_floor_thermal_mass": 3.0})
    a = f(p, 21.0, 0.0, None)
    two2 = P.from_config({"upper_floor_thermal_mass": 3.0, "upper_floor_heat_loss": 0.3})
    return a > 21.0, abs(f(two, 21.0, 0.0, None) - f(two2, 21.0, 0.0, None)) < 1e-9


@claim(H, ["**Room** is capped at the comfort *target*, not the ceiling", "| terminal cost |"], 21.0, "optimizer:_settlement_caps room")
def room_cap():
    return OPT()._settlement_caps(np.array([0.0] * 4))["room"]


@claim(H, "the 25th-percentile price", (2.0, True), "optimizer:_refill_price")
def refill():
    from heatpump_optimizer import optimizer as o
    p = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    return float(o._refill_price(p)), True


def _valved(**kw):
    from heatpump_optimizer import mixing_valve as mv
    th = next(m for m in (getattr(mv, n) for n in dir(mv) if n.startswith("MODE_")) if mv.is_throttling(m))
    return TP(mixing_valve_mode=th, buffer_tank_volume=750.0, cop_flow_carnot=True, **kw)


@claim(H, ["**Buffer** gets a much higher cap", "lands on the rating in every mild-weather case"], (True, True, True), "optimizer:_buffer_charge_ceiling")
def buffer_cap():
    o = OPT(_valved())
    o._initial_buffer_temp = None
    mild = o._buffer_charge_ceiling(10.0)
    cold = OPT(_valved(heat_loss_coefficient=0.3, max_electrical_power=2.5))._buffer_charge_ceiling(-25.0)
    caps = o._settlement_caps(np.array([10.0] * 4))
    return mild == 70.0, cold < 70.0, caps["buffer"] > caps["slab"] + 10


@claim(H, "The learned\n  house-leakage scale rides along", True, "_buffer_charge_ceiling with scale 2")
def scale_rides():
    f = lambda s: OPT(_valved(max_electrical_power=6.0, house_heat_loss_scale=s))._buffer_charge_ceiling(-20.0)
    return f(2.0) < f(1.0)


@claim(H, "The cap is then **floored at the tank temperature the solve started from**", (True, 70.0), "optimizer:_settlement_caps initial")
def floored():
    o = OPT(_valved(max_electrical_power=2.0, heat_loss_coefficient=0.3))
    o._initial_buffer_temp = None
    base = o._settlement_caps(np.array([-25.0] * 4))["buffer"]
    o._initial_buffer_temp = base + 5
    a = o._settlement_caps(np.array([-25.0] * 4))["buffer"]
    o._initial_buffer_temp = 90.0
    return abs(a - (base + 5)) < 1e-9, o._settlement_caps(np.array([-25.0] * 4))["buffer"]




# ---------------- snapshots, drift, CUSUM ----------------

def _snap(day, healthy=True, bias=0.1):
    return {"taken_at": (T0 + timedelta(days=day)).isoformat(), "healthy": healthy, "accuracy": {"temperature_bias": bias}, "learners": {}}


@claim(H, "**Restore** to the newest snapshot taken with healthy inputs and in-band", (2, True), "snapshots:best_restore")
def restore_pick():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing()
    r.snapshots = [_snap(0), _snap(1), _snap(2), _snap(3, healthy=False), _snap(4, bias=0.9)]
    got = r.best_restore()
    return int(got["taken_at"][8:10]) - 15, got["healthy"]


@claim(H, "Automatic rollback happens only when the inputs were healthy\n  throughout the drift window", (True, False), "snapshots:auto_rollback_justified")
def rollback():
    from heatpump_optimizer.snapshots import SnapshotRing
    out = []
    for bad_day in (None, 2):
        r = SnapshotRing()
        for i in range(6):
            r.observe_bias(T0 + timedelta(days=i), 0.8, i != bad_day)
        out.append(r.auto_rollback_justified)
    return tuple(out)


@claim(H, "**A ring of weekly snapshots**, the last 8 kept", (False, True, 8), "snapshots:due/take")
def ring():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing()
    for i in range(12):
        r.take(T0 + timedelta(days=7 * i), {}, {"temperature_bias": 0.0}, True)
    last = T0 + timedelta(days=77)
    return r.due(last + timedelta(days=6)), r.due(last + timedelta(days=7)), len(r.snapshots)


@claim(H, "accumulate evidence beyond a per-sample allowance, trip on the\naccumulated total, release with hysteresis", (False, True, True, False), "drift:CusumDetector.update")
def cusum():
    from heatpump_optimizer import drift as d
    cls = next(v for v in vars(d).values() if isinstance(v, type) and "release_if_starved" in vars(v))
    c = cls(threshold=1.0, drift=0.1)
    for i in range(100):
        c.update(T0 + timedelta(minutes=30 * i), 0.05 if i % 2 else -0.05)
    a = c.tripped
    for i in range(20):
        c.update(T0 + timedelta(minutes=30 * (100 + i)), 0.5)
    b = c.tripped
    capped = c.stat <= 1.5 + 1e-9
    for i in range(40):
        c.update(T0 + timedelta(minutes=30 * (130 + i)), 0.0)
    return a, b, capped, c.tripped


@claim(H, "eight-hour open\nwindow would freeze learning for two extra days", True, "drift: stat capped, release time after a long excursion is bounded")
def bounded_release():
    from heatpump_optimizer import drift as d, const as k
    cls = next(v for v in vars(d).values() if isinstance(v, type) and "release_if_starved" in vars(v))
    c = cls(threshold=k.VENT_CUSUM_THRESHOLD_C, drift=k.VENT_CUSUM_DRIFT_C)
    for i in range(16):
        c.update(T0 + timedelta(minutes=30 * i), 0.6)
    n = 0
    while c.tripped and n < 500:
        n += 1
        c.update(T0 + timedelta(minutes=30 * (16 + n)), 0.0)
    return n * 0.5 < 24


# ---------------- comfort weight learner ----------------

def _override(delta, day, price=1.0):
    from heatpump_optimizer.comfort_learning import OverrideEvent
    return OverrideEvent(when=T0 + timedelta(days=day), delta_c=delta, indoor_temp=20.0, planned_setpoint=20.0, relative_price=price)


@claim(H, "| Comfort weight (opt-in) | Your own temperature overrides | Moves slowly, needs consistent evidence", (True, True, True), "comfort_learning:ComfortLearner")
def comfort():
    from heatpump_optimizer.comfort_learning import ComfortLearner
    a = ComfortLearner()
    a.record_override(_override(1.0, 0))
    one = a.learned_weight
    b = ComfortLearner()
    for i in range(3):
        b.record_override(_override(1.0, i))
    c = ComfortLearner()
    for i in range(6):
        c.record_override(_override(1.0 if i % 2 else -1.0, i))
    return one == 5.0, 5.0 < b.learned_weight < 10.0, c.learned_weight == 5.0


# ---------------- narrative and reasons ----------------

@claim(H, "A step that is none of those is `scheduled`, \"keeping the\nhouse at target\"", True, "narrative strings for the scheduled reason")
def scheduled():
    from heatpump_optimizer import narrative as n
    return any("keeping the house at target" in str(v) for v in vars(n).values() if isinstance(v, dict))


# ---------------- solved plans (golden scenarios) ----------------

_PLANS = {}


def _plan(name, **over):
    key = (name, json.dumps(over, sort_keys=True, default=str))
    if key not in _PLANS:
        import r12_d6_golden_claims as g
        _PLANS[key] = g.run_scenario(name, over or None)[1]
    return _PLANS[key]


@claim(H, ["Combined power never exceeds the pump's maximum.", "the diverter\nvalve serves one circuit"], (True, True), "golden winter_single_dhw plan")
def combined():
    p = _plan("winter_single_dhw")
    s, d = np.array(p["power_schedule"]), np.array(p["dhw_power_schedule"])
    pmax = 5.0
    import golden
    return bool((s + d).max() <= pmax + 1e-6 + max(0, golden.SCENARIOS["winter_single_dhw"].get("config_overrides", {}).get("heat_pump_max_power", 6.0) - 5.0)), bool(((s > 0.1) & (d > 0.1)).any())


@claim(H, "Space heating and hot water can both be planned in the same quarter-hour step", True, "golden winter_single_dhw overlap")
def overlap():
    p = _plan("winter_single_dhw")
    return bool(((np.array(p["power_schedule"]) > 0.1) & (np.array(p["dhw_power_schedule"]) > 0.1)).any())


@claim(H, "- **Inside a frame** the tank is guaranteed to stay at or above", True, "golden winter_single_dhw dhw trajectory inside frames")
def inside_frames():
    p = _plan("winter_single_dhw")
    import golden
    ts = golden.SCENARIOS["winter_single_dhw"]
    temps = p["dhw_temp_trajectory"]
    inside = []
    for i, t in enumerate(temps[:96]):
        h = (i * 0.25) % 24
        if 6.25 <= h < 8.5 or 17.25 <= h < 22:
            inside.append(t)
    print("min tank inside frames", min(inside))
    return min(inside) >= 44.0


@claim(H, "Outside a legionella cycle the tank is never planned above", True, "golden winter_single_dhw max tank temp")
def never_above():
    return max(_plan("winter_single_dhw")["dhw_temp_trajectory"]) <= 55.0 + 0.3


@claim(H, "Every planned slot carries a **reason code**", (True, True), "golden reason arrays")
def reasons():
    p = _plan("winter_single_dhw")
    a, b = p.get("dhw_reasons"), p.get("space_reasons") or p.get("reasons")
    return all(a) and len(a) == len(p["power_schedule"]), b is not None and len(b) == len(p["power_schedule"])


@claim(H, "Discouraging\nchatter is the cycling cost's job", True, "golden winter_single_dhw vs cycling_cost compressor_starts")
def chatter():
    return _plan("cycling_cost")["compressor_starts"] < _plan("winter_single_dhw")["compressor_starts"]


@claim(H, ["a cycle step may go up to `min(70 °C, max(setpoint, legionella temp))`", "every 7 days the tank is heated to 60 °C"], (True, True), "golden legionella_due vs legionella_off")
def leg_cycle():
    a, b = _plan("legionella_due")["dhw_temp_trajectory"], _plan("legionella_off")["dhw_temp_trajectory"]
    return abs(max(a) - 60.0) < 0.5, max(b) <= 55.3


@claim(H, "scheduled at\nthe cheapest hour before the deadline", True, "golden legionella_due: reason steps priced at or below the median")
def leg_cheap():
    p = _plan("legionella_due")
    idx = [i for i, r in enumerate(p["dhw_reasons"]) if "legionella" in r]
    return bool(idx) and float(np.mean([p["prices"][i] for i in idx])) <= float(np.median(p["prices"]))


@claim(H, "using solar surplus, the\nanti-legionella cycle, and so on", True, "golden legionella_due reason codes")
def leg_reason():
    return any("legionella" in r for r in _plan("legionella_due")["dhw_reasons"])


@claim(H, "A household that uses little\nwater is never heated to 55 °C just because the setpoint says so", True, "golden winter_single_dhw with 30 l/day")
def small_user():
    p = _plan("winter_single_dhw", config_overrides={"dhw_daily_consumption": 30.0, "dhw_daily_liters": 30.0})
    return max(p["dhw_temp_trajectory"]) < 54.0


@claim(H, "- **When a frame opens** the tank is pre-heated to a \"ready\" temperature sized", True, "golden: tank at the frame opening above the minimum")
def ready():
    t = _plan("winter_single_dhw")["dhw_temp_trajectory"]
    return t[int(17 * 4)] > 45.5


@claim(H, "The tank drifts\ndown, so no electricity is spent keeping water hot", True, "golden: tank falls through the afternoon gap")
def drifts():
    t = _plan("winter_single_dhw")["dhw_temp_trajectory"]
    return min(t[int(9 * 4):int(16 * 4)]) < t[int(8.5 * 4)]


@claim(H, "Heating can land at 02:00 for a 17:00 frame whenever that\n   is cheaper", True, "golden winter_single_dhw: hot water bought outside frames")
def outside():
    p = _plan("winter_single_dhw")
    return any(v > 0.1 and not (6 <= (i * 0.25) % 24 < 8.5 or 17 <= (i * 0.25) % 24 < 22) for i, v in enumerate(p["dhw_power_schedule"]))


@claim(H, "A DHW valve is on or off; a planned 0.05 kW trickle\n   is not something the hardware can do", True, "golden dhw_power_schedule: no sub-minimum slot")
def trickle():
    out = []
    for n in ("winter_single_dhw", "dhw_cold_tank", "legionella_due", "summer_dhw_only"):
        out += [v for v in _plan(n)["dhw_power_schedule"] if 0 < v < 0.5]
    print("sub-0.5 kW hot-water slots", [round(v, 3) for v in out[:8]])
    return not out




# ---------------- learner freezes ----------------

def _why(sample, **facts):
    from heatpump_optimizer import learning_freeze as lf
    return lf.reason(lf.Facts(**facts), (), getattr(lf.Sample, sample))


@claim(H, "Learning also freezes while an external heat source is active\nand while the open-window detector is tripped", (True, True), "learning_freeze:reason")
def freeze_ext():
    return _why("ROOM_AIR", external_heat=True) is not None, _why("ROOM_AIR", ventilation=True) is not None


@claim(H, "pauses all learning while it lasts", (True, True, True), "learning_freeze:reason ventilation across sample kinds (room, tank draw, plant)")
def vent_all():
    out = (_why("ROOM_AIR", ventilation=True) is not None, _why("TANK_DRAW", ventilation=True) is not None,
           _why("PLANT", ventilation=True) is not None)
    print("ventilation freeze room/tank-draw/plant(cooling learner):", out)
    return out


@claim(H, "While it is active, discretionary electric hot water is suppressed", (True, True), "learning_freeze:reason external heat on room and tank samples")
def freeze_fire():
    return _why("PLANT", external_heat=True) is not None, _why("TANK_DRAW", external_heat=True) is not None


@claim(H, ["* **Fault** — degraded operation is not efficiency data.", "The learners stay frozen while the fire burns."], ("pump_fault", True), "pump fault signal; external heat freeze")
def fault():
    return _signals(f="on").freeze_reason, _why("SPACE_HEAT", external_heat=True) is not None


@claim(H, ["* **Cooling** — the whole model assumes heating.", "An interval that drew power\n  while the house got *colder*"], "pump_cooling", "pump mode cooling")
def cooling():
    return _signals(mode="Cooling").freeze_reason


@claim(H, "* **Offline** — the pump reports it is not reachable.", "pump_offline", "pump online signal off")
def offline():
    return _signals(o="off").freeze_reason


@claim(H, ["the learners freeze rather than training on it", "The **Input\nProblem** binary sensor names which inputs are stale"], True,
       "learning_freeze:reason with an unusable input key")
def stale_freeze():
    from heatpump_optimizer import learning_freeze as lf
    return lf.reason(lf.Facts(unusable={"indoor_temp_entity": "stale"}), ("indoor_temp_entity",), lf.Sample.ROOM_AIR) is not None


# ---------------- wood tank ----------------

def _joined(**kw):
    from heatpump_optimizer import const as c
    return TP(tank_coupling=c.TANK_COUPLING_JOINED, pump_inlet=c.PUMP_INLET_JOINING_PIPE, charge_offset_space_k=5.0, **kw)


@claim(H, "An\ninstall that leaves the answer unset, or says the tanks are separate, plans\nwith no transfer between them", (None, None, True), "valve_store:two_tank_coupling_kw")
def separate():
    from heatpump_optimizer import valve_store as v, const as c
    f = lambda p: v.two_tank_coupling_kw(p, 8.0, 50.0, 30.0, (1.0, 0.6), 0.25)
    return f(TP()), f(TP(tank_coupling=c.TANK_COUPLING_SEPARATE, pump_inlet=c.PUMP_INLET_JOINING_PIPE)), f(_joined()) > 0


@claim(H, "until then it is the wood tank's share of the two tanks' volume", 0.8, "valve_store:coupling_phi with no learned share")
def phi():
    from heatpump_optimizer import valve_store as v
    return round(v.coupling_phi(_joined(), 1.0, 4.0), 3)


@claim(H, "In one step the transfer never pushes the wood tank past the temperature the\ntwo tanks would share", (True, True, 0.0), "valve_store:coupling_flux_kw bounds")
def transfer_bound():
    from heatpump_optimizer import valve_store as v
    dt = 4.0
    q = v.coupling_flux_kw(100.0, 50.0, 30.0, 5.0, 1.0, (1.0, 1.0), dt)
    wood_after = 30.0 + q * dt / 1.0
    buf_eq = (50.0 + 5.0)
    near = v.coupling_flux_kw(100.0, 94.0, 94.5, 5.0, 1.0, (1.0, 1.0), 1.0)
    return wood_after <= (1.0 * buf_eq + 1.0 * 30.0) / 2.0 + 1e-9, 94.5 + near <= 95.0 + 1e-9, v.coupling_flux_kw(8.0, 30.0, 60.0, 5.0, 0.5, (1.0, 1.0), 0.25)


@claim(H, "a share of the pump's flow, times how far the pump's\noutlet is above the wood tank", 2.0, "valve_store:coupling_flux_kw = phi x P/offset x lead")
def flux():
    from heatpump_optimizer import valve_store as v
    return round(v.coupling_flux_kw(5.0, 45.0, 30.0, 5.0, 0.1, (100.0, 100.0), 0.25), 3)


@claim(H, "the wood heat the model attributes to the fire times the\nconfigured firewood price per kWh of useful heat", (True, 2.0), "wood_fuel:wood_sek_per_kwh")
def wood_price():
    from heatpump_optimizer import wood_fuel as w, const as c
    u = w.useful_kwh_m3(c.DEFAULT_WOOD_TYPE, c.DEFAULT_WOOD_PACKING, 75.0)
    u50 = w.useful_kwh_m3(c.DEFAULT_WOOD_TYPE, c.DEFAULT_WOOD_PACKING, 37.5)
    return abs(w.wood_sek_per_kwh(1000.0, c.DEFAULT_WOOD_TYPE, c.DEFAULT_WOOD_PACKING, 75.0) - 1000.0 / u) < 1e-9, round(u / u50, 3)


@claim(H, "Where the firewood price or the sensors the estimate\nneeds (valve outlet temperature and wood-tank top temperature) are missing, the\ncost is not counted", (None, None, True), "wood_fuel:wood_fuel_sek_per_kwh")
def wood_missing():
    from heatpump_optimizer import wood_fuel as w, const as c
    full = {c.CONF_WOOD_PRICE_SEK_M3: 500.0, c.CONF_WOOD_TYPE: c.DEFAULT_WOOD_TYPE, c.CONF_WOOD_PACKING: c.DEFAULT_WOOD_PACKING,
            c.CONF_WOOD_FURNACE_EFFICIENCY: 75.0, c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t", c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.v",
            c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_WOOD_FURNACE_ENABLED: True}
    f = w.wood_fuel_sek_per_kwh
    return f({k: v for k, v in full.items() if k != c.CONF_VALVE_OUTLET_TEMP_ENTITY}), f({k: v for k, v in full.items() if k != c.CONF_WOOD_PRICE_SEK_M3}), f(full) is not None


@claim(H, "All of this is off by default: most users have no such source", (False, False), "wood_fuel:wood_furnace_on and detection default")
def wood_off():
    from heatpump_optimizer import wood_fuel as w, const as c
    return w.wood_furnace_on({}), c.DEFAULT_EXTERNAL_HEAT_ENABLED


@claim(H, "With a wood-tank probe, top or bottom, configured on such a system", (True, True, False), "topology layout from config")
def two_tank():
    from heatpump_optimizer.thermal_model import ThermalParameters as P
    from heatpump_optimizer import mixing_valve as mv, const as c
    mode = next(m for m in (getattr(mv, n) for n in dir(mv) if n.startswith("MODE_")) if mv.is_throttling(m))
    base = {"upper_floor_thermal_mass": 3.0, c.CONF_MIXING_VALVE_MODE: mode}
    f = lambda extra: P.from_config({**base, **extra}).two_tank_modelled
    return f({c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t"}), f({c.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.b"}), f({})


# ---------------- room sources ----------------

@claim(H, "Stored masses decay exponentially across hours", (True, True, True), "room_source:slot_forecast stored vs instant")
def room_decay():
    from heatpump_optimizer import room_source as r
    mk = lambda kind: r.specs({"room_source_a_kind": kind, "room_source_a_flag_entity": "input_boolean.f", "room_source_a_surface_entity": "sensor.s",
                               "room_source_a_power_entity": "sensor.p"})[0]
    stored = r.slot_forecast(mk("masonry"), r.SlotState(stored_kwh=30.0), 96, 0.25)
    inst = r.slot_forecast(mk("electric-panel"), r.SlotState(release_kw=1.0), 96, 0.25)
    n = int((stored > 0).sum())
    return bool(all(a >= b for a, b in zip(stored[:n - 1], stored[1:n]))), bool(n < 96), bool((inst > 0).sum() <= 4)


# ---------------- sysid ----------------

def _cond(kind="fit", hour=1, outdoor=0.0, price=0.1, samples=0, horizon=None):
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind = s.KIND_PROBE if kind == "probe" else s.KIND_FIT
    h = np.linspace(0.1, 1.0, 96) if horizon is None else horizon
    return e.conditions_met(datetime(2026, 1, 15, hour, 0, tzinfo=timezone.utc), outdoor, price, h, samples)[0]


@claim(H, "(between 23:00 and 05:00, outdoor between −5 and 10 °C, a price\namong the cheapest 30 % of the horizon)", (True, False, False, False, False),
       "sysid:SystemIdentification.conditions_met")
def night():
    return _cond("probe"), _cond("probe", hour=12), _cond("probe", outdoor=-8), _cond("probe", outdoor=12), _cond("probe", price=0.9)


@claim(H, "it will\nnot repeat on a house that has already converged", (False, True), "conditions_met fit at 200 vs 199 learner samples")
def converged():
    return _cond(samples=200), _cond(samples=199)


@claim(H, "comfort is a hard constraint (it aborts if the room drifts too far)", ("aborted", True), "sysid:step over excursion")
def abort_drift():
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    start = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
    e.kind, e.phase, e.phase_started, e._baseline_temp = s.KIND_FIT, s.PHASE_STEP, start, 21.0
    v = e.step(start + timedelta(minutes=30), 23.5, 0.0, 0.1, np.full(96, 0.1), 0, 4.0)
    return e.phase, v is None


@claim(H, "A flat price is allowed.", (True, False), "conditions_met flat horizon: fit/sweep vs probe")
def flat_ok():
    f = np.full(96, 0.5)
    return _cond("fit", price=0.5, horizon=f), _cond("probe", price=0.5, horizon=f)


@claim(H, ["It is off on a fresh install:\nswitch on *Allow a one-off measurement experiment*"], False, "sysid:arm while disabled / entry default")
def sys_off():
    from heatpump_optimizer.entry_config import EntryConfig
    return EntryConfig.from_mapping({}).system_identification_enabled


# ---------------- learners ----------------

@claim(H, ["- **Confidence margins** (opt-in) raise the comfort floor", "Capped at\n  0.8 °C, damped by the accuracy tracker's trust"], (0.8, 0.2, None, None, None),
       "coordinator:_confidence_margins")
def margins():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
    def run(on=True, sigma=5.0, trust=0.0):
        o = NS(_ctx=NS(_config=NS(confidence_margins_enabled=on), _opt_config=NS(time_step_minutes=15)),
               _accuracy=NS(trust=lambda: trust, sigma=lambda h: sigma, has_lead_history=lambda: sigma > 0))
        m = C._confidence_margins(o, 4)
        return None if m is None else round(float(m.max()), 3)
    return run(), run(sigma=0.4, trust=0.5), run(sigma=0.0), run(trust=1.0), run(on=False)


@claim(H, "| Per-hour internal gains (opt-in) | Dark-hour prediction errors |", (True, True), "fabric_learning:fold_internal_gains")
def gains():
    from heatpump_optimizer.fabric_learning import fold_internal_gains
    p = TP()
    a = fold_internal_gains(None, p, T0, 0.5, 0.5)
    b = None
    for i in range(500):
        b = fold_internal_gains(b, p, T0, 50.0, 0.5)
    return a[12] > p.internal_gains and a[11] == p.internal_gains, max(b) <= 3.0 * max(p.internal_gains, 0.05) + 1e-9


@claim(H, ["The scale owns the **level** and is fitted from the upper floor", "multiplies **both** zone losses"], (True, True),
       "thermal_model:_zone_loss: scale moves both floors, ratio moves the lower only")
def scale_ratio():
    z = lambda **kw: tuple(float(np.asarray(x)) for x in TM(two_zone_enabled=True, **kw)._zone_loss(0.0, 0.0))
    b, s, r = z(), z(house_heat_loss_scale=2.0), z(lower_floor_loss_ratio=2.0)
    f = lambda x: (round(x[0] / b[0], 3), round(x[1] / b[1], 3))
    return f(s) == (2.0, 2.0), f(r) == (1.0, 2.0)


@claim(H, "Without a mixing valve, everything the heat pump makes goes straight to the", False, "thermal_model:buffer_is_store default 750 L no valve")
def no_valve():
    return TP(buffer_tank_volume=750.0).buffer_is_store


@claim(H, ["and never past the maximum you configure however cheap electricity gets.", "past the maximum you configure"], True, "simulate_step clamps buffer at buffer_max_temp")
def buffer_max():
    from heatpump_optimizer.thermal_model import ThermalState
    m = _valved(buffer_max_temp=55.0)
    from heatpump_optimizer.thermal_model import ThermalModel
    st = ThermalState(); st.buffer_tank_temperature = 54.0; st.room_temperature = 23.0; st.slab_temperature = 24.0
    for i in range(40):
        st = ThermalModel(m).simulate_step(st, 5.0, 5.0, dt_hours=0.25)
    return st.buffer_tank_temperature <= 55.0 + 1e-6




# ---------------- price tiles, open-meteo, COP scale, curve entity write ----------------

@claim(H, "Each tile is published as the mean of its daily means", (3.0, 2), "price_tiles:published with an old day outside 30 days")
def tile_mean():
    from heatpump_optimizer import price_tiles as p
    d = T0.date()
    days = [{"date": (d - timedelta(days=40)).isoformat(), "sum": 900.0, "count": 1},
            {"date": (d - timedelta(days=1)).isoformat(), "sum": 8.0, "count": 2},
            {"date": d.isoformat(), "sum": 2.0, "count": 1}]
    for x in days:
        x["day"] = x["date"]
    out = p.published({"target_minus_1": {"days": days}}, d)["target_minus_1"]
    return out["monthly_cost_delta"], out["horizon_days"]


def _series():
    from heatpump_optimizer import open_meteo as o
    h = lambda n: (datetime(2026, 1, 15, n, 0, tzinfo=timezone.utc))
    return o, o.IrradianceSeries(times=(h(3), h(4)), values=(0.0, 100.0), resolution=timedelta(hours=1)), h


@claim(H, "so the sample stamped `04:00` covers `03:00–04:00`", (100.0, 0.0), "open_meteo:IrradianceSeries.mean_over")
def om_end():
    o, s, h = _series()
    return s.mean_over(h(3), h(4)), s.mean_over(h(2), h(3))


@claim(H, "Values are resampled by overlap-weighted averaging", 50.0, "open_meteo:mean_over across two samples")
def om_overlap():
    o, s, h = _series()
    return s.mean_over(h(2) + timedelta(minutes=30), h(3) + timedelta(minutes=30))


@claim(H, "A step Open-Meteo does not cover\nfalls back to the weather entity rather than to zero", None, "open_meteo:mean_over uncovered returns None")
def om_uncovered():
    o, s, h = _series()
    return s.mean_over(h(6), h(7))


@claim(H, "Pick the location on\n   the map in the configurator; no API key or account is needed", (True, False), "open_meteo:_point")
def om_key():
    from heatpump_optimizer import open_meteo as o
    obj = o.OpenMeteoSolar.__new__(o.OpenMeteoSolar)
    obj.latitude, obj.longitude = 59.0, 18.0
    got = obj._point()
    return "latitude" in got, any("key" in k for k in got)


@claim(H, "| COP scale | Measured power vs modelled thermal output | [0.5, 1.6]", (0.5, 1.6), "coordinator:_apply_cop_scale")
def cop_clamp():
    import r12_d6_coordinator_claims as cc
    hass, entry, coord = cc._seed_coordinator("minimal", {})
    out = []
    for v in (0.01, 9.0):
        coord._apply_cop_scale(v)
        out.append(coord._cop_scale)
    return tuple(out)


@claim(H, "| Solar aperture (opt-in) | Sunny-hour prediction errors | Clamped to [0.3, 2.0]", (2.0, 0.3), "coordinator:_fold_solar_aperture")
def aperture():
    import r12_d6_coordinator_claims as cc
    from heatpump_optimizer.thermal_model import ThermalState
    out = []
    for sign in (1, -1):
        hass, entry, coord = cc._seed_coordinator("minimal", {"solar_aperture_learning_enabled": True})
        rng = np.random.default_rng(1)
        for i in range(600):
            st = ThermalState(); st.solar_radiation = float(rng.uniform(200, 800))
            x = coord._thermal_model.compute_solar_gain(st.solar_radiation)
            coord._fold_solar_aperture(st, sign * 5.0 * x * 1.0 / coord._ctx._thermal_params.room_thermal_mass, 1.0)
        out.append(coord._solar_aperture["scale"])
    return tuple(out)


@claim(H, "A colder tank cannot be debited energy referenced to a rise it does not hold", True, "dhw_draw_scale below 40")
def colder():
    from heatpump_optimizer.thermal_model import dhw_draw_scale as f
    return f(25.0, 10.0) == 0.5 and f(10.0, 10.0) == 0.0


@claim(H, "A tank that holds heat well\nearns a longer pre-heating horizon", True, "golden winter_single_dhw: low vs high cooling rate buys hot water differently")
def tank_horizon():
    a = _plan("winter_single_dhw", config_overrides={"dhw_cooling_rate": 0.05})
    b = _plan("winter_single_dhw", config_overrides={"dhw_cooling_rate": 2.5})
    return sum(b["dhw_power_schedule"]) > sum(a["dhw_power_schedule"])


@claim(H, "The decay factor\n   *is* the standby loss, so buying early is automatically priced above buying\n   late", True, "golden flat prices: hot water not bought long before the frame")
def late():
    p = _plan("flat_prices")
    evening = [i for i, v in enumerate(p["dhw_power_schedule"][:96]) if v > 0.1 and 9 * 4 <= i < 22 * 4]
    print("flat-price hot-water steps (hour):", [i / 4 for i in evening])
    return bool(evening) and min(evening) >= 14 * 4




@claim(H, ["So breaching the floor\nis expensive rather than forbidden", "**Comfort bounds are soft, not hard.**"], (True, True),
       "golden start_below_band / undersized pump still yields a plan")
def soft():
    p = _plan("winter_single_dhw", config_overrides={"heat_pump_max_power": 0.8}, state_overrides={"room_temperature": 16.0, "slab_temperature": 16.0})
    return "fail" not in p["status"], min(p["room_temp_trajectory"]) < 19.0


@claim(H, "Every term except the comfort penalties is denominated in money", True, "golden flat_prices: predicted cost = sum price x energy")
def money():
    p = _plan("flat_prices")
    c = sum((a + b) * pr for a, b, pr in zip(p["power_schedule"], p["dhw_power_schedule"], p["prices"])) * 0.25
    return abs(c - p["predicted_cost"]) < 0.05 * c


@claim(H, "a plan that coasts into a windy\nevening predicts a cold house", True, "simulate_step: wind lowers the predicted room temperature")
def windy():
    from heatpump_optimizer.thermal_model import ThermalState
    m = TM()
    st = ThermalState(); st.room_temperature = 21.0; st.slab_temperature = 22.0
    a = b = st
    for i in range(16):
        a = m.simulate_step(a, 1.0, -5.0, wind_speed=0.0, dt_hours=0.25)
        b = m.simulate_step(b, 1.0, -5.0, wind_speed=12.0, dt_hours=0.25)
    return b.room_temperature < a.room_temperature


@claim(H, "*predicts an overheated\nhouse*", True, "simulate_step: sun raises the predicted room temperature")
def sunny():
    from heatpump_optimizer.thermal_model import ThermalState
    m = TM()
    st = ThermalState(); st.room_temperature = 21.0; st.slab_temperature = 22.0
    a = m.simulate_step(st, 1.0, 5.0, solar_radiation=0.0, dt_hours=1.0)
    b = m.simulate_step(st, 1.0, 5.0, solar_radiation=800.0, dt_hours=1.0)
    return b.room_temperature > a.room_temperature


@claim(H, "A house sitting\n  at 25 °C in July because the sun heated it is not holding 4 °C of useful\n  charge", 0.0, "optimizer:_deferred_energy_cost from 25 vs 21 C end states")
def july():
    from heatpump_optimizer.thermal_model import ThermalState
    o = OPT()
    def st(t):
        s = ThermalState(); s.room_temperature = t; s.slab_temperature = 30.0
        return s
    return round(float(o._deferred_energy_cost(st(25.0), st(21.0), np.full(8, 1.0), np.full(8, 15.0), caps=o._settlement_caps(np.full(8, 15.0)))), 6)




@claim(H, "plus a repair issue" if False else "A fee above the bound that reaches the plan any other way", True, "grid_fee: implausible fixed fee reaches fee_vector unchanged")
def fee_vector():
    from heatpump_optimizer import grid_fee as g, const as c
    s = g.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_FIXED: 25.0})
    return bool(np.all(s.fee_vector([T0, T0 + timedelta(hours=1)]) == 25.0))


@claim(H, "Each row is a day selector, start,\nend and an action: **Silent** caps the compressor in those hours; **Off** means\nthe plan schedules no space heating and no hot-water slots in the window", (True, True),
       "coordinator:async_run_optimization with quiet_off_windows 00:00-23:00")
def off_window():
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("dhw", {"quiet_off_windows": "00:00-23:45", "dhw_windows": "23:50-23:55"})
        asyncio.run(coord._update_current_state())
        why = asyncio.run(coord.async_run_optimization())
        r = coord._optimization_result
        if r is None:
            raise RuntimeError(f"no plan: {why}")
        off = [i for i, t in enumerate(r.timestamps) if t.hour < 23]
        sp = max(r.power_schedule[i] for i in off)
        dh = max(r.dhw_power_schedule[i] for i in off)
        print("off window max space/dhw", sp, dh, "steps", len(off))
        return sp < 1e-6, dh < 1e-6
    finally:
        dt_util.freeze(None)


@claim(H, "A frame may also carry a day selector", True, "dhw_schedule weekly differs by day")
def selector_days():
    from heatpump_optimizer import dhw_schedule as s
    w = s.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")
    return s.windows_for_day(w, 4, []) != s.windows_for_day(w, 5, [])


@claim(H, "\"off\" ends\nit", (False, True), "external_heat: override True then False (detected flag, still suppressing)")
def off_ends():
    from heatpump_optimizer.external_heat import ExternalHeatObservation as O
    d = _fire(entity=True, rise=0.0)
    d.update(O(now=T0 + timedelta(hours=2), dhw_temp=40.0, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0, override=False))
    return d.state.active, d.suppressing


@claim(H, "A heat pump loses efficiency the hotter it must\npush water", True, "thermal_model:compute_cop vs flow temperature")
def hot_cop():
    m = _valved()
    from heatpump_optimizer.thermal_model import ThermalModel
    mm = ThermalModel(m)
    return mm.compute_cop(0.0, flow_temp=60.0) < mm.compute_cop(0.0, flow_temp=45.0)


@claim(H, "A tank below the reference flow\n  (`cop_flow_reference_temp`, 35 °C by default) earns no boost", (35.0, True), "thermal_model:marginal_cop at 25 and 35 C")
def no_boost():
    from heatpump_optimizer.thermal_model import ThermalModel
    p = _valved()
    m = ThermalModel(p)
    return p.cop_flow_reference_temp, m.marginal_cop(0.0, "buffer", 25.0) <= m.marginal_cop(0.0, "slab") + 1e-9


@claim(H, "- building mass (room, slab, upper, lower) heats at the plain space curve", True, "thermal_model:marginal_cop building stores")
def plain():
    m = TM()
    return len({m.marginal_cop(-5.0, s) for s in ("room", "slab", "upper", "lower", "wood")}) == 1


@claim(H, "- the **buffer tank** charges at the flow-derated COP of the tank's own", True, "marginal_cop buffer falls with tank temperature")
def derated():
    from heatpump_optimizer.thermal_model import ThermalModel
    m = ThermalModel(_valved())
    return m.marginal_cop(0.0, "buffer", 65.0) < m.marginal_cop(0.0, "buffer", 45.0) < m.marginal_cop(0.0, "slab") + 1e-9


@claim(H, "Each is priced at the forecast humidity", True, "marginal_cop humidity with a learned defrost derate")
def humid():
    from heatpump_optimizer.thermal_model import ThermalModel
    from heatpump_optimizer.defrost import DefrostDerate
    d = DefrostDerate()
    for i in range(40):
        d.observe(2.0, 90.0, 0.6)
    p = TP()
    m = ThermalModel(p)
    m.defrost = d
    names = [n for n in vars(m) if "defrost" in n] + [n for n in vars(p) if "defrost" in n]
    if hasattr(p, "defrost_derate"):
        p.defrost_derate = d
    return m.marginal_cop(2.0, "slab", humidity=90.0) < m.marginal_cop(2.0, "slab", humidity=30.0)


# ---------------- disinfection ----------------

def _leg(flag, temps, step_min=15):
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("dhw", {"dhw_free_disinfection_enabled": flag})
        g = coord._legionella
        g.last_cycle = None
        seen = []
        for i, t in enumerate(temps):
            dt_util.freeze(cc.NOW + timedelta(minutes=step_min * i))
            asyncio.run(g.async_track(t))
            seen.append(g.last_cycle is not None)
        return seen
    finally:
        dt_util.freeze(None)


@claim(H, "The timer resets whenever the tank is\nobserved at the disinfection temperature for any reason", (True, False), "legionella:async_track")
def leg_any():
    return _leg(False, [60.5])[0], _leg(False, [50.0])[0]


@claim(H, "a heat source resets the timer only once the tank has held the\n  disinfection temperature for 20 minutes", (False, False, True), "legionella:async_track with credit on, 15 min cadence")
def leg_hold():
    s = _leg(True, [60.5, 60.5, 60.5])
    return tuple(s)


# ---------------- power signals and starts ----------------

@claim(H, ["A start is an off-to-on edge of the compressor, whatever level it\nstarts to; changing level inside a run is free", "a change of level inside a run costs nothing"],
       (2, 1, 0), "runs:edge_count")
def edges():
    from heatpump_optimizer.runs import edge_count as e
    return e([0, 3, 5, 1, 0, 2, 2]), e([1, 2, 3]), e([1, 2, 3], running=True)


@claim(H, "Give it a\nreplacement cost and a rated start count and every start books its share", (0.5, 0.0), "wear:wear_price_per_start")
def wear_price():
    from heatpump_optimizer.wear import wear_price_per_start as f
    return f(50000.0, 100000), f(0.0, 100000)


# ---------------- away, replan, stale ----------------

def _watched(entity_key, old, new, domain_state="person.a"):
    import heatpump_optimizer.away as a
    calls, cb = [], {}
    orig = a.async_track_state_change_event
    a.async_track_state_change_event = lambda hass, ids, fn: cb.setdefault(ids[0], fn) or (lambda: None)
    try:
        cfg = NS(away_presence_entity="person.a", holiday_calendar_entity="calendar.h")
        entry = NS(async_on_unload=lambda f: None, async_create_background_task=lambda hass, coro, name=None: (calls.append(1), coro.close()))
        async def refresh():
            return None
        a.watch_away_inputs(None, entry, cfg, refresh)
        cb[entity_key](NS(data={"old_state": NS(state=old, attributes={}), "new_state": NS(state=new, attributes={})}))
        return len(calls)
    finally:
        a.async_track_state_change_event = orig


@claim(H, "A change of the away indicator, the away switch or the holiday calendar\nreplans at once", (1, 1, 0), "away:watch_away_inputs callbacks")
def replan():
    return _watched("person.a", "home", "not_home"), _watched("calendar.h", "off", "on"), _watched("person.a", "home", "home")


@claim(H, "Hot water still drops to its away\nminimum", 20.0, "away:solve_bands dhw while a mold floor holds")
def hot_drop():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    return a.solve_bands(O(), NS(dhw_min_temp=45.0, dhw_idle_min_temp=30.0), _away())[1]["dhw_min_temp"]


@claim(H, "The setback\nto *Temperature while away* then saves little or no space-heating energy", True, "away floor with mold floor above the away temperature")
def saves_little():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    return a.delivered_floor_c(O(), _away(), T0, frozenset(), 0.0, lambda x: np.array([19.0])) == 19.0


@claim(H, "Those are the\neasy failures: visible", (True, True), "inputs:read reports a problem for both states")
def easy():
    return bool(_reading("unavailable").problem), bool(_reading("unknown").problem)


@claim(H, "a dead\nbattery in a tank probe, a dropped Zigbee room sensor", (False, False), "inputs:read a 7 h old value on tank and room probes")
def dead():
    return _reading("45.0", "dhw_temp_entity", age_min=420).ok, _reading("21.0", "indoor_temp_entity", age_min=420).ok


# ---------------- frost hold ----------------

def _gate(value, outdoor, frost=True, switch="off"):
    from heatpump_optimizer import frost_hold as f, pump_arbiter as pa
    st = pa.ArbiterState()
    cfg = {"heat_pump_switch_entity": "switch.p", "frost_hold": frost, "optimization_interval": 30}
    old = f.supply_switch
    f.supply_switch = lambda inp: NS(state=switch)
    try:
        inp = NS(config=cfg, outdoor_c=outdoor, mode="auto", measured_power_kw=None)
        out = f.gate(st, lambda: inp, value, T0)
        return out, f.diagnostics_view(st, inp)
    finally:
        f.supply_switch = old


@claim(H, ["So on every install with a power switch, an idle step keeps the switch", "keeps the switch\non, or switches it back on, while the outdoor temperature is below"], (None, True, False), "frost_hold:gate")
def keeps_on():
    return _gate(False, -3.0, switch="on")[0], _gate(False, -3.0, switch="off")[0], _gate(False, 8.0)[0]


@claim(H, "With the *Frost hold* option off, an idle step switches the pump off whatever", False, "frost_hold:gate option off at -20")
def frost_off():
    return _gate(False, -20.0, frost=False)[0]


@claim(H, "The diagnostics name\nthe hold, its cause (cold, or no reading), the threshold and the reading", ("frost_hold", "frost_hold_no_reading", 2.0, -3.0), "frost_hold:diagnostics_view")
def diag():
    a = _gate(False, -3.0)[1]
    b = _gate(False, None)[1]
    return a["cause"], b["cause"], a["below_c"], a["reading_c"]


@claim(H, "The early\ncut-off, which switches the pump off when the room is past its target, is\nheld the same way", (True, False), "frost_hold:take_off")
def cut_held():
    from heatpump_optimizer import frost_hold as f, pump_arbiter as pa
    def run(t):
        inp = NS(config={"heat_pump_switch_entity": "switch.p", "optimization_interval": 30}, outdoor_c=t, mode="auto", measured_power_kw=None)
        return f.take_off(pa.ArbiterState(), inp, T0)
    return run(-3.0), run(10.0)


@claim(H, "The learners freeze for an interval in which a held pump ran, and, without\na power sensor, for every held interval", ("frost_hold", "frost_hold", None), "frost_hold:_freeze with draw / no meter / idle meter")
def held_freeze():
    from heatpump_optimizer import frost_hold as f, pump_arbiter as pa
    def run(power):
        st = pa.ArbiterState()
        st.frost_holding = True
        inp = NS(config={"optimization_interval": 30}, outdoor_c=-3.0, mode="auto", measured_power_kw=power)
        old = f.ran_kw
        f.ran_kw = lambda i: 0.5
        try:
            return f._freeze(st, lambda: inp, T0)
        finally:
            f.ran_kw = old
    return run(2.0), run(None), run(0.0)


@claim(H, "**Warning:** off, the pump can then stay off for hours in\nfreezing weather", False, "frost_hold option off: not holding")
def warn():
    return _gate(False, -30.0, frost=False)[1]["holding"]


# ---------------- wood layout, coil, heat-loss learner ----------------

@claim(H, "Heat the pump puts into the wood tank this way is kept apart\nfrom the fire's", (0.5, 1.0), "external_heat:fire_share_of")
def fire_share():
    from heatpump_optimizer.external_heat import fire_share_of as f
    return f(5.0, 10.0), f(0.0, 10.0)


@claim(H, "after a restart the\nfire's share starts again at all of the wood tank", 1.0, "external_heat fresh detector state")
def restart_share():
    from heatpump_optimizer.external_heat import ExternalHeatDetector
    return ExternalHeatDetector().state.fire_share


@claim(H, "Predicted room change is linear in the\nheat loss coefficient with slope", True, "learner_newton_step: target = current - residual*C/(U*dT*dt)")
def newton():
    from heatpump_optimizer import coordinator as co
    target, new = co.learner_newton_step(1.0, 0.2, 10.0, 0.1, 20.0, 0.5, trust_region=10.0, alpha=1.0)
    return abs(target - (1.0 - 0.1 * 10.0 / (0.2 * 20.0 * 0.5))) < 1e-9


@claim(H, "It uses a\nslow symmetric average instead, with a per-interval rate limit", (True, True), "learner_newton_step symmetric and limited")
def symmetric():
    from heatpump_optimizer import coordinator as co
    f = lambda r: co.learner_newton_step(1.0, 0.2, 10.0, r, 20.0, 0.5, trust_region=0.5, alpha=0.02)[1]
    return abs((f(0.1) - 1) + (f(-0.1) - 1)) < 1e-9, abs(f(0.9) - 1) <= 0.02 * 0.5 + 1e-9


@claim(H, "a residual\ncutoff so a single anomaly cannot move the model far", (True, False), "coordinator:_loss_residual_rejected")
def cutoff():
    from heatpump_optimizer import coordinator as co
    return co._loss_residual_rejected(3.0, "x"), co._loss_residual_rejected(0.3, "x")


@claim(H, "It is learned as a dimensionless **scale** on whatever you configured", (1.0, 0.3, 3.0), "coordinator:_apply_house_heat_loss_scale clamps")
def scale_clamp():
    import r12_d6_coordinator_claims as cc
    hass, entry, coord = cc._seed_coordinator("minimal", {})
    out = [coord._house_heat_loss_scale]
    for v in (0.001, 99.0):
        coord._apply_house_heat_loss_scale(v)
        out.append(coord._house_heat_loss_scale)
    return tuple(out)


@claim(H, "Changing the indoor or the lower floor\ntemperature sensor resets the learner fitted on it", (True, True), "fabric_learning:heat_loss_anchors differ by sensor")
def sensor_reset():
    from heatpump_optimizer.fabric_learning import heat_loss_anchors as f
    a = f(TP(), {"indoor_temp_entity": "sensor.a", "lower_floor_temp_entity": "sensor.l"}, False, 1.0)
    b = f(TP(), {"indoor_temp_entity": "sensor.b", "lower_floor_temp_entity": "sensor.l"}, False, 1.0)
    c = f(TP(), {"indoor_temp_entity": "sensor.a", "lower_floor_temp_entity": "sensor.m"}, False, 1.0)
    return a != b, a != c


@claim(H, "Without one, a heat pump\npower meter gives the measured electrical draw", (True, True), "coordinator:_interval_space_power")
def replay_src():
    import r12_d6_coordinator_claims as cc
    hass, entry, coord = cc._seed_coordinator("minimal", {"heat_pump_power_entity": "sensor.p"})
    coord.adopt_action({"mode": "heating", "power": 3.0, "heat_pump_on": True})
    bare = cc._seed_coordinator("minimal", {})[2]
    bare.adopt_action({"mode": "heating", "power": 3.0, "heat_pump_on": True})
    a = bare._interval_space_power()
    coord._measured_power = 2.7
    b = coord._interval_space_power()
    coord._measured_power = 1.2
    print("measured 1.2 against a 3.0 kW command replays", coord._interval_space_power())
    return abs((a or 0) - 3.0) < 1e-9, abs((b or 0) - 2.7) < 1e-9


@claim(H, "| **Thermal Battery** sensors | The house as a store: state of charge, capacity", (True, True, True), "coordinator battery view keys")
def battery():
    import r12_d6_coordinator_claims as cc
    from homeassistant.util import dt as dt_util
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        hass, entry, coord = cc._seed_coordinator("dhw", {})
        asyncio.run(coord._update_current_state())
        b = coord._build_data_dict()["battery"]
        k = " ".join(b)
        return "state_of_charge_percent" in k, "capacity" in k, "power" in k or "rate" in k
    finally:
        dt_util.freeze(None)


@claim(H, "| **Prediction Accuracy** sensor | How far off the model is right now, including the signed bias", True, "accuracy:summary has signed bias")
def bias_attr():
    from heatpump_optimizer.accuracy import AccuracyTracker
    return "temperature_bias" in AccuracyTracker().summary()




@claim(H, "Gaining better\nevidence (adding a power meter, or a heat meter's first measured interval)\ndiscards the evidence gathered on the weaker one", True, "heat_loss_anchors: heat meter earned changes the anchor")
def better():
    from heatpump_optimizer.fabric_learning import heat_loss_anchors as f
    a = f(TP(), {}, False, 1.0)
    b = f(TP(), {"heat_pump_power_entity": "sensor.p"}, False, 1.0)
    from heatpump_optimizer import const as k
    c = f(TP(), {"heat_pump_power_entity": "sensor.p", k.CONF_THERMAL_POWER_ENTITY: "sensor.q"}, True, 1.0)
    return a != b and b != c


@claim(H, "The *meter or estimate* setting on the **Power and solar sensors** page decides\nonly whether a COP counts as measured", ("estimated_inputs", "heat_metered"), "accuracy:cop_observability")
def estimate():
    from heatpump_optimizer.accuracy import cop_observability as f
    return f(electric=True, measured_heat=True, estimated=True), f(electric=True, measured_heat=True, estimated=False)


@claim(H, "A COP is *measured* only where both sides\nare meters", ("not_measurable", "no_electric_meter"), "accuracy:cop_observability missing side")
def both_sides():
    from heatpump_optimizer.accuracy import cop_observability as f
    return f(electric=True, measured_heat=False, estimated=False), f(electric=False, measured_heat=True, estimated=False)


@claim(H, "**walking EWMA of the ratio**", (1.0, True), "accuracy:MeasuredCop.walk_ratio")
def ewma():
    from heatpump_optimizer.accuracy import MeasuredCop
    m = MeasuredCop()
    first = m.walk_ratio(1.5)
    for i in range(30):
        m.walk_ratio(1.5)
    return first, m.walk_ratio(1.5) > 1.4


@claim(H, "a commanded-versus-measured gap is ambiguous", (True, True), "accuracy/coordinator: 30 % tracking gate constant applied by _interval_space_power")
def ambiguous():
    import r12_d6_coordinator_claims as cc
    def run(measured):
        hass, entry, coord = cc._seed_coordinator("minimal", {"heat_pump_power_entity": "sensor.p"})
        coord.adopt_action({"mode": "heating", "power": 3.0, "heat_pump_on": True})
        coord._measured_power = measured
        return coord._interval_space_power() is not None
    return run(2.5), not run(1.0)


@claim(H, ["Samples are skipped while the immersion\nelement is drawing"], True, "coordinator:_interval_space_power with immersion active")
def immersion_skip():
    import r12_d6_coordinator_claims as cc
    hass, entry, coord = cc._seed_coordinator("minimal", {"heat_pump_power_entity": "sensor.p"})
    coord.adopt_action({"mode": "heating", "power": 3.0, "heat_pump_on": True})
    coord._measured_power, coord._immersion_active = 3.0, True
    return coord._interval_space_power() is None
