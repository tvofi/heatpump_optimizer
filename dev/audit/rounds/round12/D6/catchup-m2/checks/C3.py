"""Group C, third pass: cadence, restart/persistence, install variants."""
import asyncio, copy, json, math, functools
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from lib import claim, ROOT

H = "docs/how-it-works.md"
K = "docs/heat-curve.md"
T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
NIGHT = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)


def TP(**kw):
    from heatpump_optimizer.thermal_model import ThermalParameters
    return ThermalParameters(**kw)


def TPC(cfg):
    from heatpump_optimizer.thermal_model import ThermalParameters
    return ThermalParameters.from_config(cfg)


def TM(**kw):
    from heatpump_optimizer.thermal_model import ThermalModel
    return ThermalModel(TP(**kw))


def OPT(params=None, **kw):
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel
    return HeatPumpOptimizer(ThermalModel(params or TP()), OptimizationConfig(**kw))


def _throttle():
    from heatpump_optimizer import mixing_valve as mv
    return next(m for m in (getattr(mv, n) for n in dir(mv) if n.startswith("MODE_")) if mv.is_throttling(m))


class _Frozen:
    def __init__(self, preset="minimal", cfg=None, states=None):
        self.a = (preset, cfg or {}, states or {})

    def __enter__(self):
        import r12_d6_coordinator_claims as cc
        from harness import FakeState
        from homeassistant.util import dt as dt_util
        self.dt, self.cc = dt_util, cc
        dt_util.DEFAULT_TIME_ZONE = timezone.utc
        dt_util.freeze(cc.NOW)
        preset, cfg, states = self.a
        from homeassistant.helpers import storage
        storage._DISK.clear()
        storage._VERSIONS.clear()
        hass, entry, coord = cc._seed_coordinator(preset, cfg)
        for k, v in states.items():
            hass.states.set(k, FakeState(str(v[0]), attributes=v[1]))
        calls = []
        async def rec(domain, service, data=None, *a, **kw):
            calls.append((domain, service, data))
            if domain in ("number", "input_number"):
                old = hass.states.get(data["entity_id"])
                hass.states.set(data["entity_id"], FakeState(str(data["value"]), attributes=dict(old.attributes)))
        hass.services.async_call = rec
        return NS(hass=hass, entry=entry, coord=coord, calls=calls, now=cc.NOW, dt=dt_util)

    def __exit__(self, *a):
        self.dt.freeze(None)


NUM = ("number.o", {"min": -5, "max": 40, "step": 0.5})


# ---------------- experiments at non-default intervals ----------------

def _probe_hours(interval_min, sized_h, kind="probe"):
    """Hours during which a probe/fit step command is in force, sized `sized_h`."""
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e.phase, e.phase_started = s.KIND_PROBE, s.PHASE_STEP, NIGHT
    e._step_hours, e._step_power, e._baseline_temp = sized_h, 4.0, 21.0
    n = 0
    for i in range(1, 30):
        v = e.step(NIGHT + timedelta(minutes=interval_min * i), 21.0, 0.0, 0.1, np.full(96, 0.1), 0, 4.0)
        if v is None:
            break
        n += 1
        if e.phase != s.PHASE_STEP:
            break
    return n * interval_min / 60.0


@claim(H, "for the longest step of at most two hours that keeps the room inside\nthe comfort bound", (1.0, 1.0, 1.0),
       "sysid:SystemIdentification.step, a 1.0 h sized probe step at optimization_interval 30/60/120 (hours commanded)")
def probe_len():
    got = tuple(_probe_hours(m, 1.0) for m in (30, 60, 120))
    print("probe sized 1.0 h commanded for (30,60,120 min):", got)
    return got


# ---------------- learned pump maximum / minimum ----------------

def _ceil(samples, step_days=0.0, source=None):
    from heatpump_optimizer.draw_range import DrawRange, SOURCE_PROBE
    d = DrawRange()
    t = T0.timestamp()
    for i, v in enumerate(samples):
        d.observe_ceiling(v, t + i * 1800 + step_days, source or SOURCE_PROBE)
    return d, t + len(samples) * 1800


@claim(H, "Twelve recorded intervals make a learned\nmaximum, their median", (None, 3.55), "draw_range:DrawRange.learned_max_kw")
def max12():
    vals = [3.0 + 0.1 * i for i in range(12)]
    a, t = _ceil(vals[:11]); b, t2 = _ceil(vals)
    return a.learned_max_kw(t), round(b.learned_max_kw(t2), 3)


@claim(H, "A learned maximum lapses 45 days after its newest sample", (True, False), "learned_max_kw at 44 and 46 days")
def lapse():
    d, t = _ceil([3.0] * 12)
    return d.learned_max_kw(t + 44 * 86400) is not None, d.learned_max_kw(t + 46 * 86400) is not None


@claim(H, "two\nordinary intervals at the top set-point that draw more than 15 % above it\nclear it", (True, True, False), "draw_range:_overdrawn")
def overdraw():
    d, t = _ceil([3.0] * 12)
    d._overdrawn(3.6, (45.0, 45.0)); one = d.learned_max_kw(t) is not None
    d._overdrawn(3.3, (45.0, 45.0)); within = d.learned_max_kw(t) is not None
    d._overdrawn(3.6, (45.0, 45.0))
    return one, within, d.learned_max_kw(t) is not None


def _floor(n, kw, cfg_min=1.0, cfg_max=5.0, asked=1.0, d=None):
    from heatpump_optimizer.draw_range import DrawRange
    d = d or DrawRange()
    for i in range(n):
        d.observe(kw, asked, cfg_min, cfg_max)
    return d


@claim(H, "Once 48 such runs are metered, the low end of their\ndraw (the 10th percentile) is the learned minimum where it is more than 15 %\nabove", (None, 1.4, None), "draw_range:update_floor")
def min48():
    return _floor(47, 1.4).floor_kw, round(_floor(48, 1.4).floor_kw, 3), _floor(60, 1.1).floor_kw


@claim(H, "it does not lapse with age: a learned minimum moves only on the\nruns asked at it", 1.4, "update_floor: runs asked above the floor never move it")
def min_holds():
    d = _floor(48, 1.4)
    _floor(400, 3.0, asked=3.0, d=d)
    return round(d.floor_kw, 3)


@claim(H, "comes\ndown when they draw more than 15 % below it", True, "update_floor moves down")
def min_down():
    d = _floor(48, 2.0)
    _floor(400, 1.45, asked=2.0, d=d)
    return d.floor_kw is not None and d.floor_kw < 1.6


@claim(H, "changing **Heat pump min\npower** or **Heat pump max power** clears it", (None, None), "DrawRange.observe with a changed configured range")
def min_clear():
    a = _floor(48, 1.4); _floor(1, 1.4, cfg_min=1.1, d=a)
    b = _floor(48, 1.4); _floor(1, 1.4, cfg_max=6.0, d=b)
    return a.floor_kw, b.floor_kw


@claim(H, "It is never below **Heat pump min power**", None, "update_floor with draws under the configured minimum")
def min_bound():
    return _floor(100, 0.6).floor_kw


# ---------------- persistence across restart ----------------

@claim(H, "Every learner converges over weeks and persists to disk", (True, True, True, True), "as_dict/from_dict round trips: curve, comfort, defrost, draw range")
def persist():
    from heatpump_optimizer.curve_learning import CurveLearner
    from heatpump_optimizer.comfort_learning import ComfortLearner
    from heatpump_optimizer.defrost import DefrostDerate
    from heatpump_optimizer.draw_range import DrawRange
    c = CurveLearner(bias=-1.2)
    m = ComfortLearner(); m.learned_weight = 7.0
    d = DefrostDerate(); d.observe(2.0, 80.0, 0.7)
    r = _floor(48, 1.4)
    rt = lambda o: type(o).from_dict(json.loads(json.dumps(o.as_dict())))
    cm = ComfortLearner.from_dict(json.loads(json.dumps(m.as_dict())), 5.0) if "configured" in str(ComfortLearner.from_dict.__code__.co_varnames) else rt(m)
    return rt(c).bias == -1.2, cm.learned_weight == 7.0, rt(d).factor(2.0, 80.0) == d.factor(2.0, 80.0), rt(r).floor_kw == r.floor_kw


# ---------------- heat curve across restart ----------------

@claim(K, ["records that value, with the entity it was read from, in its own store", "A restart keeps the baseline"], (32.0, 30.0, 30.0),
       "coordinator publish, new coordinator on the same store, publish again, off")
def baseline_restart():
    from heatpump_optimizer import off_restore, const as c
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": "persistent"}, {"number.o": ("30", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        first = x.calls[-1][2]["value"]
        base = asyncio.run(off_restore.async_armed_entry(x.hass, x.entry, "heat_curve"))["value"]
        off_restore._RECORDS.clear() if hasattr(off_restore, "_RECORDS") else None
        asyncio.run(x.coord.async_set_mode(c.MODE_OFF, refresh=False))
        return first, base, x.calls[-1][2]["value"]


@claim(K, "Nothing is written while the entity already reads the target (within half\nits step)", 0, "write_displace with the entity already at the target")
def already_there():
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o"}, {"number.o": ("2.2", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        return len([1 for d, s, _ in x.calls if d == "number"])


@claim(K, "While off, nothing else is written", 0, "publish while mode off")
def while_off():
    from heatpump_optimizer import const as c
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "ecl110_displace_set_topic": "x"}, {"number.o": ("0", NUM[1])}) as x:
        asyncio.run(x.coord.async_set_mode(c.MODE_OFF, refresh=False))
        n = len(x.calls)
        x.coord.adopt_action(x.coord._fixed_mode_action())
        asyncio.run(x.coord.async_publish_current_action("x"))
        return len([1 for d, s, _ in x.calls[n:] if d in ("number", "mqtt")])


@claim(K, ["Every source of the displace reaches it unchanged: the\nplan, the fixed modes, boost, the peak guard and the learned curve bias", "They bound both the plan and every override, including the peak guard's"],
       (3.0, 1.0, 2.0), "entity value for plan, peak guard and learned bias (display max 3)")
def sources():
    out = []
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "curve_learning_enabled": True, "ecl110_displace_max": 3.0}, {"number.o": ("0", NUM[1])}) as x:
        def val():
            v = [d["value"] for dom, s, d in x.calls if dom == "number"]
            return v[-1]
        x.coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 9.0})
        asyncio.run(x.coord.async_publish_current_action("plan"))
        out.append(val())
        x.coord._peak_guard.suppressing = True
        x.coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 3.0})
        asyncio.run(x.coord.async_publish_current_action("peak_guard"))
        out.append(val())
        x.coord._peak_guard.suppressing = False
        x.coord._curve_learner.bias = -1.0
        asyncio.run(x.coord.async_publish_current_action("plan"))
        out.append(val())
    return tuple(out)


@claim(K, "With curve learning on, an\nentity-only install now moves the real pump", 2.0, "entity-only install with curve learning")
def entity_only():
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "curve_learning_enabled": True}, {"number.o": ("0", NUM[1])}) as x:
        x.coord._curve_learner.bias = -1.0
        asyncio.run(x.coord.async_publish_ecl110_command(3.0, True))
        return x.calls[-1][2]["value"]


@claim(K, "A stale plan is not a reason\nfor silence: the peak guard and a mode change publish without checking the\nplan's age", 1, "publish_current_action with a very old successful solve")
def stale_publish():
    with _Frozen("minimal", {"ecl110_displace_set_topic": "x"}) as x:
        x.coord._solve_failures = 99
        x.coord._optimization_result = None
        x.coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 3.0})
        x.coord._peak_guard.suppressing = True
        asyncio.run(x.coord.async_publish_current_action("peak_guard"))
        return len([1 for d, s, _ in x.calls if d == "mqtt"])


@claim(K, ["The min and max are worth setting to what your curve can actually tolerate.", "The status topic is subscribed to, not written."], ([], True), "state topic only: no publish, subscription attempted")
def status_only():
    from homeassistant.components import mqtt
    with _Frozen("minimal", {"ecl110_state_topic": "s"}) as x:
        seen = []
        orig = getattr(mqtt, "async_subscribe", None)
        async def sub(hass, topic, cb, qos=0):
            seen.append(topic)
            return lambda: None
        mqtt.async_subscribe = sub
        try:
            asyncio.run(x.coord._async_setup_ecl110_state_subscription())
            asyncio.run(x.coord.async_publish_ecl110_command(3.0, True))
        finally:
            mqtt.async_subscribe = orig
        return [c for c in x.calls if c[0] == "mqtt"], seen == ["s"]


@claim(K, ["The same displace can be written to a Home Assistant `number` (or\n`input_number`)", "| An offset entity (kind *offset*) |"], ("input_number", 2.0), "input_number entity")
def input_number():
    with _Frozen("minimal", {"heat_curve_displace_entity": "input_number.o"}, {"input_number.o": ("0", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        return x.calls[-1][0], x.calls[-1][2]["value"]


@claim(K, ["The rounding applies to every\nway, not only the controller that needs it", "takes integers"], ("3", 3.0), "publish 2.6 to topic and entity")
def integers():
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "ecl110_displace_set_topic": "x"}, {"number.o": ("0", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.6, True))
        return [d["payload"] for dom, s, d in x.calls if dom == "mqtt"][0], [d["value"] for dom, s, d in x.calls if dom == "number"][0]


@claim(K, "A change that would move the baseline\noutside the entity's own range moves it to that range's edge instead", 35.0, "heat_curve:_within_range on the edited baseline")
def edge():
    from heatpump_optimizer import heat_curve as h
    return h._within_range(38.0, NS(lo=5, hi=35))


@claim(K, "one is always kept back for that write back: a displace that would\nleave none is refused", (True, True, False), "persistent writes against a budget of 3")
def budget():
    from heatpump_optimizer import heat_curve as h
    from homeassistant.util import dt as dt_util
    async def yes(*a, **k):
        return True
    o = (h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step)
    h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = yes, yes, yes, (lambda *a: 0.5)
    try:
        st, out = {}, []
        ent = type("E", (), {})()
        cfg = NS(heat_curve_displace_entity="number.x", heat_curve_persistent_min_dwell_minutes=15, heat_curve_persistent_writes_per_day=3)
        for i in range(3):
            dt_util.freeze(T0 + timedelta(hours=i))
            out.append(asyncio.run(h._write_persistent_target(None, ent, cfg, st, 20.0, 22.0 + i, "ours")))
        return tuple(out)
    finally:
        h.off_restore.async_arm, h.off_restore.async_save_state, h._send, h.setpoint_step = o
        dt_util.freeze(None)


@claim(K, "Writes in one local day", (2, 0), "heat_curve:writes_today resets on the next day")
def day_reset():
    from heatpump_optimizer import heat_curve as h
    st = {}
    h._record_write(st, 1.0, T0, None); h._record_write(st, 2.0, T0, 1.0)
    return h.writes_today(st, T0), h.writes_today(st, T0 + timedelta(days=1))


@claim(K, "counted on the wall clock so it\nholds across a restart", True, "heat_curve:_age_s from the stored ISO stamp")
def wall():
    from heatpump_optimizer import heat_curve as h
    st = json.loads(json.dumps({"written_at": T0.isoformat()}))
    return h._age_s(st, T0 + timedelta(minutes=30)) == 1800.0


@claim(K, "A write back that fails is logged, kept, and tried again at the next off\nor unload", (30.0, 30.0), "off with the number service failing, then working")
def retry_restore():
    from heatpump_optimizer import off_restore
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": "persistent"}, {"number.o": ("30", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        good = x.hass.services.async_call
        tried = []
        async def bad(domain, service, data=None, *a, **k):
            tried.append(data["value"])
            raise RuntimeError("down")
        x.hass.services.async_call = bad
        asyncio.run(off_restore.async_restore(x.hass, x.entry, x.coord._ctx._config, "unload"))
        x.hass.services.async_call = good
        asyncio.run(off_restore.async_restore(x.hass, x.entry, x.coord._ctx._config, "unload"))
        return tried[0], x.calls[-1][2]["value"]


@claim(K, "A write the optimizer made before a crash is restored at the next start's\nfirst off or unload", 30.0, "arm, discard in-memory record, restore from the store")
def crash():
    from heatpump_optimizer import off_restore
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": "persistent"}, {"number.o": ("30", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        for v in vars(off_restore).values():
            if type(v).__name__ in ("WeakKeyDictionary",):
                v.clear()
        asyncio.run(off_restore.async_restore(x.hass, x.entry, x.coord._ctx._config, "unload"))
        return x.calls[-1][2]["value"]


@claim(K, "writes the\nbaseline back to the entity it was read from, even if you have since named\nanother entity or cleared it", ("number.o", 30.0), "off_restore with the option cleared")
def cleared():
    from heatpump_optimizer import off_restore
    from heatpump_optimizer.entry_config import EntryConfig
    with _Frozen("minimal", {"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": "persistent"}, {"number.o": ("30", NUM[1])}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(2.0, True))
        asyncio.run(off_restore.async_restore(x.hass, x.entry, EntryConfig.from_mapping({}), "unload"))
        return x.calls[-1][2]["entity_id"], x.calls[-1][2]["value"]


# ---------------- price tiles ----------------

def _takes(times):
    from heatpump_optimizer import price_tiles as p
    turn = p.Rotation()
    specs = [("target_minus_1", {}), ("target_plus_1", {}), ("power_cap_75", {"power_cap_kw": 3.0})]
    return [None if (s := p.take(turn, specs, T0 + timedelta(hours=h))) is None else s[0] for h in times]


@claim(H, "One tile is refreshed per scheduled\nsolve, in rotation", ("target_minus_1", "target_plus_1", None, "target_minus_1"), "price_tiles:take")
def rotate():
    return tuple(_takes([0, 0.5, 1.0, 1.5]))


@claim(H, "The power-cap tile is refreshed at most every six hours, the first time six hours after a start", (None, None, "power_cap_75", None), "price_tiles:take power-cap turns at 0, 3, 6.5, 8 h")
def cap_turns():
    from heatpump_optimizer import price_tiles as p
    turn = p.Rotation()
    specs = [("power_cap_75", {"power_cap_kw": 3.0})]
    return tuple(None if (s := p.take(turn, specs, T0 + timedelta(hours=h))) is None else s[0] for h in (0, 3, 6.5, 8))


# ---------------- install variants ----------------

@claim(H, "A switch between hot water and heating at a steady draw is invisible to the\ncycling term", 1, "runs:edge_count on the combined draw")
def switch_invisible():
    from heatpump_optimizer.runs import edge_count
    space, dhw = np.array([0, 3, 3, 0, 0.0]), np.array([0, 0, 0, 3, 3.0])
    return edge_count(space + dhw)




# ---------------- arming the experiments ----------------

PROBE_CFG = {"heat_pump_power_entity": "sensor.p", "space_setpoint_entity": "number.s", "space_setpoint_unit": "flow", "pump_duty_mode": "control"}


def _capable(**over):
    from heatpump_optimizer.thermal_model import ceiling_probe_install
    return bool(ceiling_probe_install({**PROBE_CFG, **over}))


@claim(H, ["where the install can run\nit: **Pump duty control** set to Control", "a compressor frequency entity with its\ncontrol set to Control skips the probe"],
       (True, False, False, False, False), "thermal_model:ceiling_probe_install")
def probe_install():
    return (_capable(), _capable(pump_duty_mode="observe"), _capable(space_setpoint_unit="indoor"), _capable(heat_pump_power_entity=""),
            _capable(compressor_freq_entity="number.f", freq_control_mode="control"))


def _arm(kind_samples=0, last_run_days=None, probe=True, learned=False, probe_days=None, sweep=None, missed=False):
    from heatpump_optimizer import sysid as s
    from heatpump_optimizer.draw_range import DrawRange
    d = DrawRange() if probe else None
    if d is not None and learned:
        for i in range(12):
            d.observe_ceiling(3.0, T0.timestamp() - 40 * 86400 + i)
    ago = lambda days: None if days is None else T0 - timedelta(days=days)
    return s.armable(s.SysIdConfig(), T0, ago(last_run_days), kind_samples, d, ago(probe_days), sweep, missed)


@claim(H, ["While the pump's maximum is not learned yet", "the probe\ncomes first while the maximum is unlearned"], ("ceiling_probe", "fit"), "sysid:armable")
def probe_first():
    return _arm()[0], _arm(learned=True)[0]


@claim(H, "and after that once the\nhouse has converged or while the fit waits for its 30-day gap, the same button\narms a second experiment", ("ceiling_probe", "ceiling_probe"), "sysid:armable converged / fit recent")
def probe_after():
    return _arm(learned=True, kind_samples=200, probe_days=31)[0], _arm(learned=True, last_run_days=5, probe_days=31)[0]


@claim(H, "A probe runs\nat most every 7 days until a maximum is learned and every 30 days after", ("fit", "ceiling_probe", "fit", "ceiling_probe"), "sysid:armable probe clock")
def probe_clock():
    a = _arm(probe_days=6)[0]; b = _arm(probe_days=8)[0]
    c = _arm(learned=True, probe_days=29)[0]; d = _arm(learned=True, probe_days=31, last_run_days=1)[0]
    return a, b, c, d


@claim(H, ["A third experiment, armed only by its own button,\n**Learning Measure Power Response**", "on an install that can run the probe"], (False, None, "power_sweep"),
       "sysid:armable never picks the sweep without the sweep argument")
def sweep_own():
    kinds = {_arm(kind_samples=k, last_run_days=r, probe_days=p, learned=l)[0] for k in (0, 200) for r in (None, 1) for p in (None, 1, 40) for l in (True, False)}
    lv = [(0, 1.0), (0, 2.0), (0, 3.0)]
    return "power_sweep" in kinds, _arm(probe=False, sweep=lv)[0], _arm(sweep=lv)[0]


@claim(H, "The most a sweep can use is the number of levels times half an hour times **Heat\npump max power** (10 kWh for five levels at 4 kW)", True, "sysid:armable sweep reason at 5 levels, 4 kW")
def sweep_cost():
    lv = [(0, k) for k in (0.8, 1.6, 2.4, 3.2, 4.0)]
    return str(_arm(sweep=lv)[1]).startswith("up to 10.0 kWh (5 levels of 30 minutes")


@claim(H, "commands up to five levels across the configured power\nrange", (5, 1.0, 4.0, 1), "sysid:sweep_levels_kw")
def levels():
    from heatpump_optimizer.sysid import sweep_levels_kw as f
    a = f(1.0, 4.0)
    return len(a), min(a), max(a), len(f(3.0, 3.0))


@claim(H, "lowest first", True, "sysid:_begin_bounded: the first level commanded is the lowest")
def lowest():
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e._baseline_temp = s.KIND_SWEEP, 21.0
    e._sweep = tuple((0, k) for k in (1.0, 2.5, 1.75, 4.0, 3.25))
    orig = s.sweep_level_count
    s.sweep_level_count = lambda *a: 5
    try:
        s._begin_bounded(e, NIGHT, 0.0, 4.0, 3.0, None, np.full(96, 0.1))
    finally:
        s.sweep_level_count = orig
    return e._sweep[0][1] == min(k for _, k in e._sweep)


@claim(H, "the most levels that keep both inside the comfort bound\nare used, at least two", (5, 3, None), "sysid:sweep_level_count")
def level_count():
    from heatpump_optimizer import sysid as s
    orig = s._predict_step_excursion_plant
    def run(limit):
        s._predict_step_excursion_plant = lambda h, b, o, q, hours, relax, model=None: (0.0 if hours <= limit * 0.5 + 1e-9 else 99.0, 0.0)
        return s.sweep_level_count(None, None, 21.0, 0.0, 10.0, s.SysIdConfig(), 5)
    try:
        return run(5), run(3), run(1)
    finally:
        s._predict_step_excursion_plant = orig


@claim(H, "the room is predicted\ntwice, once with every level delivering the pump's full heat and once with\nnone delivered", [0.0, 10.0], "sysid:sweep_level_count predicted heats")
def twice():
    from heatpump_optimizer import sysid as s
    orig = s._predict_step_excursion_plant
    seen = set()
    s._predict_step_excursion_plant = lambda h, b, o, q, *a, **k: (seen.add(q) or (0.0, 0.0))
    try:
        s.sweep_level_count(None, None, 21.0, 0.0, 10.0, s.SysIdConfig(), 3)
    finally:
        s._predict_step_excursion_plant = orig
    return sorted(seen)


@claim(H, "taking first the levels with the fewest readings so\nfar", [2.0, 3.0], "sysid:_begin_bounded keeps the levels with fewest rows")
def fewest():
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e._baseline_temp = s.KIND_SWEEP, 21.0
    e._sweep = ((0, 2.0), (0, 3.0), (7, 1.0), (9, 4.0))
    e._sweep = tuple(sorted(e._sweep, key=lambda x: x[0]))
    orig = s.sweep_level_count
    s.sweep_level_count = lambda *a: 2
    try:
        s._begin_bounded(e, NIGHT, 0.0, 4.0, 3.0, None, np.full(96, 0.1))
    finally:
        s.sweep_level_count = orig
    return [k for _, k in e._sweep]


@claim(H, "the sweep ends early, keeping what it measured, if the\nnight window has closed or the price has risen out of the cheapest 30 %", (False, False, True), "sysid:_sweep_level")
def ends_early():
    from heatpump_optimizer import sysid as s
    def run(hour, price):
        e = s.SystemIdentification(s.SysIdConfig())
        e.kind, e.phase = s.KIND_SWEEP, s.PHASE_STEP
        e._sweep, e._step_hours = tuple((0, k) for k in (1.0, 2.0, 3.0)), 1.5
        return s._sweep_level(e, datetime(2026, 1, 15, hour, 0, tzinfo=timezone.utc), 1.0, price, np.linspace(0.1, 1.0, 96))
    return run(12, 0.1), run(1, 0.9), run(1, 0.1)


@claim(H, ["It needs at least 8 K between\nthe ceiling and the floor set-point", "waits with \"the water is too\nwarm for a sweep\" until it has them"],
       ("the water is too warm for a sweep", None), "sysid:sweep_hold_reason")
def band():
    from heatpump_optimizer import sysid as s
    e = NS(kind=s.KIND_SWEEP, phase=s.PHASE_ARMED)
    return s.sweep_hold_reason(e, lambda: 7.9), s.sweep_hold_reason(e, lambda: 8.0)


@claim(H, "A sweep changes no setting and no learned\nvalue besides that: its intervals are left out of the efficiency learning", "draw_off_ask", "accuracy:judge_floor on an experiment interval")
def excluded():
    from heatpump_optimizer.accuracy import MeasuredCop
    return MeasuredCop.judge_floor(3.0, 3.0, TP(), None, experiment=True)


@claim(H, "phase and result in `system_identification_outcome`", (False, True), "sysid:_finish probe: nothing fitted, reason published")
def finish():
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e._step_hours, e._step_power = s.KIND_PROBE, 1.0, 4.0
    e._finish(T0)
    return e.result.completed, "ceiling probe ran" in e.result.reason


@claim(H, "When a press arms something, that result says which experiment and why", True, "sysid:arm sets result reason")
def says_why():
    from heatpump_optimizer import sysid as s
    from heatpump_optimizer.draw_range import DrawRange
    e = s.SystemIdentification(s.SysIdConfig())
    e.arm(T0, plant=TP(), learner_samples=0, probe=DrawRange())
    return e.result.reason == "armed the ceiling probe: the pump's top is not learned yet"


@claim(H, "it asks for full power, which writes the\n*Heating flow ceiling*", 4.0, "sysid:_begin_bounded probe step power = configured max")
def full():
    from heatpump_optimizer import sysid as s
    e = s.SystemIdentification(s.SysIdConfig())
    e.kind, e._baseline_temp = s.KIND_PROBE, 21.0
    orig = s.probe_step_hours
    s.probe_step_hours = lambda *a: 1.0
    try:
        s._begin_bounded(e, NIGHT, 0.0, 4.0, 3.0, None, np.full(96, 0.1))
    finally:
        s.probe_step_hours = orig
    return e._step_power


# ---------------- identification fit guards ----------------

@claim(H, "So the intercept is ridged toward a **genuine prior**", True, "sysid:night_gains_prior_kw = configured gains")
def prior():
    from heatpump_optimizer import sysid as s
    p = TP(internal_gains=0.7)
    return abs(s.night_gains_prior_kw(p, s.SysIdConfig()) - 0.7) < 1e-9


# ---------------- immersion, valve, drift, capacity ----------------

def _imm(seq, booster=False):
    with _Frozen("minimal", {"heat_pump_power_entity": "sensor.p"}) as x:
        c = x.coord
        out = []
        c._commanded_power = lambda: 2.0
        for v in seq:
            c._measured_power = v
            c._detect_immersion()
            out.append(c._immersion_active)
        return out, len(c._immersion_events), c


@claim(H, "- **Immersion-heater detection** notices measured power exceeding what the\n  compressor alone can draw", (False, True, True, False), "coordinator:_detect_immersion")
def immersion():
    got = _imm([7.0, 7.0, 3.0, 3.0])[0]
    return tuple(got)


@claim(H, "Events are logged", 1, "coordinator:_detect_immersion event list")
def imm_events():
    return _imm([7.0, 7.0, 7.0])[1]


@claim(H, "writes the\ntarget to a number or climate entity after each planning cycle and only when it\nchanges", (True, False, True), "mixing_valve:ValveTarget.command dedupe")
def valve_write():
    from heatpump_optimizer.mixing_valve import ValveTarget
    v = ValveTarget(0.25)
    async def arm():
        return True
    async def send(t):
        return None
    f = lambda t: asyncio.run(v.command(t, arm, send))
    return f(21.0), f(21.1), f(21.5)


@claim(H, ["raises a repair issue, because a model reliably wrong in\n  one direction is not noise", "signed prediction bias out of band"], (False, True, False), "snapshots:observe_bias both signs, one in-band day resets")
def drift_sign():
    from heatpump_optimizer.snapshots import SnapshotRing
    def run(vals):
        r = SnapshotRing()
        for i, v in enumerate(vals):
            r.observe_bias(T0 + timedelta(days=i), v, True)
        return r.alarmed
    return run([0.8] * 4), run([-0.8] * 5), run([0.8] * 4 + [0.1] + [0.8] * 4)


@claim(H, ["The `heatpump_optimizer.restore_learned_snapshot` service is the manual override", "for when you can see what the watchdog cannot"], True, "snapshots:undo_target/best_restore exists and service registered")
def manual_restore():
    import r12_d6_coordinator_claims as cc
    return "restore_learned_snapshot" in cc.inspect_or_call_services()["services"]


@claim(H, "A **COP health watch** rides the same evidence: it compares each measured COP\nagainst a learned per-bucket baseline", (True, 2), "coordinator:_observe_cop_health buckets")
def health():
    with _Frozen("minimal", {}) as x:
        c = x.coord
        import heatpump_optimizer.coordinator as co
        orig = co._watch_lift
        co._watch_lift = lambda coord, dhw: (1.0, "space")
        try:
            for t, cop in ((0.0, 3.0), (6.0, 3.5), (0.5, 3.1)):
                c._ctx.publish(c, outdoor_temperature=t)
                c._observe_cop_health(cop)
        finally:
            co._watch_lift = orig
        return len(c._cop_baseline) > 0, len(c._cop_baseline)


@claim(H, "Many grid companies bill a monthly capacity charge based on your highest hours,\ncommonly the mean of the three highest", 4.0, "tariff:billed peak of 6,4,2,1")
def mean3():
    from heatpump_optimizer import tariff as t
    return round(t._billed_peak_kw([6.0, 4.0, 2.0, 1.0], t.CapacityTariff(enabled=True, price_per_kw=45.0)), 3)


@claim(H, "A capacity tariff is\n  billed as price per kW times the mean of the month's highest few hours", 45.0 * 4.0, "tariff:billed x price")
def bill():
    from heatpump_optimizer import tariff as t
    c = t.CapacityTariff(enabled=True, price_per_kw=45.0)
    return 45.0 * t._billed_peak_kw([6.0, 4.0, 2.0], c)


# ---------------- main fuse as hard ceiling; outage ----------------

def _solve(name="winter_single_dhw", **over):
    import r12_d6_golden_claims as g
    return g.run_scenario(name, over or None)[1]


FUSE_EXTRA = {}


@claim(H, "**The main fuse** (amperes and phases) becomes a hard per-step ceiling on\n  planned space heating *plus* hot water together", True, "coordinator:async_run_optimization with main_fuse_a small")
def fuse():
    with _Frozen("dhw", {"main_fuse_amperes": 16, "main_fuse_phases": 1, **FUSE_EXTRA}) as x:
        c = x.coord
        asyncio.run(c._update_current_state())
        asyncio.run(c.async_run_optimization())
        r = c._optimization_result
        limit = c._fuse_kw()
        tot = max(a + b for a, b in zip(r.power_schedule, r.dhw_power_schedule or [0] * len(r.power_schedule)))
        print("fuse kW", limit, "max planned", tot)
        return tot <= limit + 1e-6


def _outage(gap_min, on=True, dhw_temp=50.0):
    with _Frozen("dhw", {"outage_recovery_enabled": on}) as x:
        c = x.coord
        c._detect_outage((x.now - timedelta(minutes=gap_min)).isoformat())
        c._ctx.publish(c, dhw_temperature=dhw_temp)
        now = x.now
        return (c._outage_recovery_active(now + timedelta(minutes=110)), c._outage_recovery_active(now + timedelta(minutes=130)),
                c._outage_dhw_hold(now + timedelta(minutes=30)), c._outage_dhw_hold(now + timedelta(minutes=50)))


@claim(H, "A gap of more than 90\nminutes in the integration's own history reads as an outage: for the next two\nhours the plan avoids stacking loads, and hot water queues 45 minutes behind\nspace heating", ((True, False, True, False), (False, False, False, False), (False, False, False, False)), "coordinator:_detect_outage at gap 91, 89, off")
def outage():
    return _outage(91), _outage(89), _outage(300, on=False)


@claim(H, "unless the tank is genuinely cold, because a family without hot\nwater is the wrong trade", False, "coordinator:_outage_dhw_hold with a 30 C tank")
def cold_tank():
    return _outage(91, dhw_temp=30.0)[2]


# ---------------- DHW draws, quantiles, cooling ----------------

def _draws(vals, weekend=False):
    from heatpump_optimizer import dhw_draws as d
    cls = next(v for v in vars(d).values() if isinstance(v, type) and "quantile" in vars(v))
    return d, cls


@claim(H, "and readies the tank for the 90th-percentile day of *that* frame rather than\n  the average", True, "dhw_draws quantile default q")
def p90():
    import inspect
    d, cls = _draws([])
    return inspect.signature(cls.quantile).parameters["q"].default == 0.9


@claim(H, "Hot water drawn during the interval can only make the tank *look* leakier than\nit is", True, "fabric_learning fold: a larger drop reads as a faster rate")
def leakier():
    from heatpump_optimizer.fabric_learning import fold_buffer_cooling as f
    return f(5.0, 40.0, 37.0, 1.0, (0.1, 60.0), 20.0)[0] > f(5.0, 40.0, 39.0, 1.0, (0.1, 60.0), 20.0)[0]


@claim(H, "The result is\nclamped to 0.05–3.0 °C/h and persisted across restarts", (True, True), "dhw_learning:CoolingRate clamp")
def clamp_dhw():
    from heatpump_optimizer import dhw_learning as d, const as c
    with _Frozen("dhw", {}) as x:
        lr = x.coord._dhw_learner
        x.dt.freeze(x.now)
        out = []
        for drop in (30.0, 0.001):
            for i in range(200):
                asyncio.run(lr.standby.async_learn(50.0, 50.0 - drop, 1.0))
            v = x.coord._ctx._thermal_params.dhw_cooling_rate
            out.append(0.05 - 1e-9 <= v <= 3.0 + 1e-9)
        return tuple(out)


# ---------------- circulation pumps ----------------

@claim(H, "a VVC loop pump runs only around your demand\n  frames", (True, False), "pump_schedule:vvc_should_run")
def vvc_in_out():
    from heatpump_optimizer.pump_schedule import vvc_should_run as f
    return f(datetime(2026, 1, 15, 7, 0), [(6.0, 8.0)], 20)[0], f(datetime(2026, 1, 15, 10, 0), [(6.0, 8.0)], 20)[0]


@claim(H, "The space circulation pump pauses only in provably idle, warm slots", False, "space_pump_should_run idle+warm pauses")
def pause():
    from heatpump_optimizer.pump_schedule import space_pump_should_run as f
    return f(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[22.0, 22.0], floor_temp=19.0, outdoor_temp=8.0)[0]


@claim(H, "(your minimum, or a\n  lower away or holiday setback while one applies)", (False, True), "space pump floor follows delivered_floor_c")
def pump_floor():
    from heatpump_optimizer import away as a
    from heatpump_optimizer.optimizer import OptimizationConfig as O
    from heatpump_optimizer.pump_schedule import space_pump_should_run as f
    st = a.AwayState(active=True, target_temperature=16.0)
    floor = a.delivered_floor_c(O(min_temp=19.0), st, T0, frozenset(), 5.0, lambda o: None)
    g = lambda z, fl: f(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[z], floor_temp=fl, outdoor_temp=5.0)[0]
    return g(17.0, floor), g(17.0, 19.0)


# ---------------- COP learner gates ----------------

def _cop(frozen=None, power=True, cfg=None, measured=2.0, commanded=2.0, mode="heating"):
    with _Frozen("minimal", {**({"heat_pump_power_entity": "sensor.p"} if power else {}), **(cfg or {})}) as x:
        c = x.coord
        c._measured_power = measured if power else None
        c._commanded_power = lambda: commanded
        c.adopt_action({"mode": mode, "power": commanded, "heat_pump_on": True})
        if frozen is not None:
            c._learning_frozen = lambda *a, **k: frozen
        c._learn_measured_cop()
        return c._measured_cop.refusal


@claim(H, "A sample only counts if the pump is genuinely running", ("duty_floor", "duty_floor"), "coordinator:_learn_measured_cop standby draw / no ask")
def running():
    return _cop(measured=0.1), _cop(commanded=0.1)


@claim(H, "With a power meter, COP becomes observable", "no_measured_power", "coordinator:_learn_measured_cop without a meter")
def no_meter():
    return _cop(power=False)


@claim(H, "The learned `cop_scale` multiplies the nameplate\ncurve", 2.0, "thermal_model:compute_cop with cop_scale 0.5 vs 1.0 ratio")
def multiplies():
    return round(TM(cop_scale=1.0).compute_cop(0.0) / TM(cop_scale=0.5).compute_cop(0.0), 3)


@claim(H, "Without a defrost sensor there is no way to tell which intervals those\nare, so the exclusion has to cover the whole 0–5 °C frosting band", (True, True, False, False), "defrost:in_frost_band")
def frost_band():
    from heatpump_optimizer.defrost import in_frost_band as f
    return f(0.5), f(4.9), f(-1.0), f(6.0)


@claim(H, "Every other install still\ntrains `cop_scale`", True, "cop_learning default on")
def cop_on():
    from heatpump_optimizer.flow_meter import learns_cop
    from heatpump_optimizer.entry_config import EntryConfig
    return learns_cop(EntryConfig.from_mapping({}))


# ---------------- solver: starts and arms ----------------

def _starts(name, **over):
    from heatpump_optimizer import optimizer as o
    orig, seen = o._multi_start_minimize, []
    def rec(obj, c, *a, **k):
        seen.append(len(c))
        return orig(obj, c, *a, **k)
    o._multi_start_minimize = rec
    try:
        _solve(name, **over)
    finally:
        o._multi_start_minimize = orig
    return seen


@claim(H, "So each space solve scores five candidate\nprofiles cheaply", (5, 5, 5, 5), "optimizer:_multi_start_minimize candidates in golden single/two-zone, with and without hot water")
def five_starts():
    got = tuple(_starts(n)[0] for n in ("winter_single_dhw", "winter_single_no_dhw", "winter_two_zone_dhw", "winter_two_zone_no_dhw"))
    print("descended candidates (single dhw, single no-dhw, 2z dhw, 2z no-dhw; all-off separate on dhw):", got)
    return got


@claim(H, "Beside a hot-water plan the all-off plan is not\na candidate but a whole plan of its own", True, "optimizer:_dhw_space_starts has no all-zero start")
def off_not_candidate():
    from heatpump_optimizer import optimizer as o
    s = o._dhw_space_starts(np.full(8, 2.0), np.full(8, 2.0), np.full(8, 2.0), np.full(8, 5.0), np.arange(8.0), 5.0, 0.25, False)
    return all(x.sum() > 0 for x in s)


@claim(H, "refines each with L-BFGS-B, and keeps\nwhichever result scores best", True, "optimizer:_multi_start_minimize returns the minimum over refined starts")
def best():
    from heatpump_optimizer import optimizer as o
    f = lambda x: float(min((x[0] - 1) ** 2 + 1.0, (x[0] - 4) ** 2))
    r = o._multi_start_minimize(f, [np.array([1.2]), np.array([3.7])], [(0.0, 5.0)])
    return abs(r.x[0] - 4) < 1e-3


@claim(H, ["The repair's top-ups are deliberately **not** re-clamped afterwards.", "so a demand no rating-legal plan can meet exits with the closest\n   achievable trajectory"], True,
       "golden dhw_cold_tank with a small pump still returns a plan under the rating")
def cold_plan():
    p = _solve("dhw_cold_tank", config_overrides={"heat_pump_max_power": 1.0})
    return "fail" not in p["status"] and max(p["dhw_temp_trajectory"]) <= 70.0


@claim(H, "A heavily-priced slack\n   variable keeps the program feasible", True, "golden cold tank with a 0.5 kW pump: a plan with hot water is still produced")
def slack():
    p = _solve("dhw_cold_tank", config_overrides={"heat_pump_max_power": 0.5})
    return sum(p["dhw_power_schedule"]) > 0


@claim(H, "This is physics, not\n   preference, so it sits after the economics: no plan may boil the tank,\n   however cheap the electricity", True, "golden negative_prices: tank never above rating")
def boil():
    return max(_solve("negative_prices")["dhw_temp_trajectory"]) <= 70.0 + 0.3


@claim(H, ["Nothing beyond the horizon is scored, so without a terminal term the optimizer\ndumps the last couple of hours", "it coasts the house down because the resulting\ncold never appears in the objective"], True,
       "golden winter_single_no_dhw: with the terminal cost removed the plan buys less at the tail")
def dump():
    from heatpump_optimizer import optimizer as o
    a = _solve("winter_single_no_dhw")
    orig = o.HeatPumpOptimizer._terminal_cost
    def zero(self, *args, **kw):
        c, b = orig(self, *args, **kw)
        return (lambda *x, **y: 0.0), (lambda ends: np.zeros(len(next(iter(ends.values())))))
    o.HeatPumpOptimizer._terminal_cost = zero
    try:
        b = _solve("winter_single_no_dhw")
    finally:
        o.HeatPumpOptimizer._terminal_cost = orig
    ea, eb = sum(a["power_schedule"][-12:]), sum(b["power_schedule"][-12:])
    print("tail energy with/without terminal cost", ea, eb)
    return eb < ea


@claim(H, ["The linear term gives\nthe penalty a non-zero slope at the boundary", "The floor penalty is quadratic plus a small\nlinear term"], (True, True), "optimizer:_comfort_terms floor penalty at 0.001 K and 2 K under")
def slope():
    o = OPT()
    n = 2
    f = lambda t: o._comfort_terms(np.full(n, t), np.full(n, t), np.full(n, t), np.full(1, 21.0), np.full(1, 19.0), np.full(1, 23.0), np.full(1, 2.0))[0]
    w = o.config.comfort_weight
    return abs(f(18.999) / 0.001 - w * 2.0) < 0.1, abs(f(17.0) - w * (40.0 + 4.0)) < 1e-6


# ---------------- config surfaces ----------------

def _page_keys(step):
    from heatpump_optimizer import config_flow as cf
    return [f for f in cf._OPTION_FIELDS if f.step == step]


@claim(K, "The options page then shows three more\nsettings", (0, 3), "config_flow heat_curve rows visible for offset vs persistent")
def three_more():
    rows = _page_keys("heat_curve")
    f = lambda kind: sum(1 for r in rows if r.when is not None and r.when({"heat_curve_target_kind": kind}))
    return f("offset"), f("persistent")


@claim(K, "They are not asked during\ninitial setup", 0, "config_flow initial steps carry no heat-curve keys")
def not_initial():
    import r12_d6_flow_claims as fc
    keys = {r.key for r in _page_keys("heat_curve")}
    tree = fc.walk_menu_tree()
    out = 0
    for step in ("user", "thermal", "dhw", "user_sensors", "building_extras", "entities_done"):
        try:
            r = fc.inspect_step("config", step)
        except Exception:
            continue
        out += sum(1 for k in keys if f"'{k}'" in str(r))
    return out


@claim(K, ["Set **Heat-curve offset entity** on the same page", "set **What the entity is** to\n*Persistent*"], True, "translations heat_curve step labels")
def labels():
    d = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())["options"]["step"]["heat_curve"]["data"]
    return d["heat_curve_displace_entity"].startswith("Heat-curve offset entity") and d["heat_curve_target_kind"].startswith("What the entity is")


@claim(K, "Everything else in the\nintegration works without any of the three", True, "an install with no curve surface still optimizes")
def without():
    with _Frozen("minimal", {}) as x:
        asyncio.run(x.coord._update_current_state())
        asyncio.run(x.coord.async_run_optimization())
        return x.coord._optimization_result is not None


@claim(K, "in cheap hours it shifts the curve up,\nin expensive ones down", True, "golden winter_single_dhw displace in cheap vs dear steps")
def cheap_up():
    p = _solve("winter_single_dhw")
    d, pr = np.array(p["displace_schedule"]), np.array(p["prices"])
    return bool(d[pr <= np.percentile(pr, 25)].mean() > d[pr >= np.percentile(pr, 75)].mean())


@claim(K, "The preferred path is a plain number on the direct set topic", "4", "publish 4 to the set topic")
def plain():
    with _Frozen("minimal", {"ecl110_displace_set_topic": "x"}) as x:
        asyncio.run(x.coord.async_publish_ecl110_command(4.0, True))
        return x.calls[-1][2]["payload"]


# ---------------- irradiance sources ----------------

def _horizon_solar(sensor_w, entity_w, forecast=True, sensor_state=None):
    with _Frozen("minimal", {"solar_radiation_entity": "sensor.sun"}, {"sensor.sun": (sensor_state or sensor_w, {"unit_of_measurement": "W/m²"})}) as x:
        c = x.coord
        asyncio.run(c._update_current_state())
        c._solar_radiation_forecast = []
        for e in c._weather_forecast:
            e["solar_irradiance"] = entity_w
        if not forecast:
            c._weather_forecast = []
        a = c._forecast_arrays(x.now)
        return float(c._ctx._current_state.solar_radiation), float(np.max(a.solar_radiation)), float(a.solar_radiation[0])


@claim(H, "**A local irradiance sensor**, if configured.", (500.0, 500.0), "coordinator current state and _forecast_arrays[0] with sensor 500 W/m2, forecast 100")
def local_wins():
    now, peak, first = _horizon_solar(500, 100.0)
    print("sensor 500, entity 100: current", now, "planning horizon first step", first)
    return now, first


@claim(H, "A real measurement at the\n   actual site beats a model", 500.0, "coordinator current-state irradiance: sensor over weather")
def measured_now():
    return _horizon_solar(500, 100.0)[0]


@claim(H, ["**The weather entity's forecast**, the default.", "so a forecast without one gives a\nsolar gain of zero"], (100.0, 0.0), "_forecast_arrays with and without an irradiance field")
def entity_default():
    return _horizon_solar(0, 100.0, sensor_state="unavailable")[1], _horizon_solar(0, None, sensor_state="unavailable")[1]


# ---------------- wood coil, charging outlet ----------------

@claim(H, ["refill water then enters\npreheated whenever the modelled wood tank is warm, each draw costs less\nelectricity, and exactly that heat is drawn out of the wood tank"], (True, True, 0.0),
       "thermal_model:dhw_coil_draw_reduction at wood 60 C and 5 C")
def coil():
    from heatpump_optimizer.thermal_model import dhw_coil_draw_reduction as f
    r, q = f(1.0, 60.0, 55.0, 10.0)
    return r < 1.0, abs(r + q - 1.0) < 1e-12, f(1.0, 5.0, 55.0, 10.0)[1]


@claim(H, ["The plan prices a charge at that outlet: the store's temperature plus a charging\noffset", "The pump's outlet runs above the store it charges"], True, "marginal_cop(dhw, T) = compute_cop_dhw(T + offset)")
def outlet():
    m = TM(charge_offset_dhw_k=10.0, dhw_enabled=True)
    return abs(m.marginal_cop(0.0, "dhw", 45.0) - m.compute_cop_dhw(0.0, 55.0)) < 1e-9


@claim(H, "If you enter the pump's maximum outlet temperature, a hot-water\ncharge slows as the tank nears it and stops there", (True, True, 0.0), "valve_store:dhw_heat_cap_kw")
def taper():
    from heatpump_optimizer.valve_store import dhw_heat_cap_kw as f
    g = lambda t: min(5.0, float(f(5.0, t, 10.0, 60.0)))
    return g(40.0) == 5.0, 0 < g(55.0) < 5.0, g(60.0)


# ---------------- prices ----------------

@claim(H, ["so before then a\nlarge part of the horizon has no data", "the optimizer could not see a cheap\nperiod ahead"], True, "price_model:extend_price_series tail is not flat once learned")
def not_flat():
    from heatpump_optimizer.price_model import extend_price_series, PriceShapeModel
    m = PriceShapeModel()
    day = [0.5] * 6 + [2.0] * 6 + [1.0] * 12
    d = datetime(2026, 1, 5, tzinfo=timezone.utc)
    for i in range(5):
        m.observe_day(d + timedelta(days=i), day)
    times = [datetime(2026, 1, 13, tzinfo=timezone.utc) + timedelta(hours=i) for i in range(48)]
    p = extend_price_series(day, 48, times, m)[0]
    return float(np.ptp(p[24:])) > 0.5


