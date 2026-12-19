#!/usr/bin/env python3
"""R12 D3-s3 probes: is each pre-screen survivor a REAL behaviour change?

Metric: for one candidate, the value a production call returns on the baseline
module and on the same module with the candidate's single-line mutant applied
(`tests/mutation_table.py:candidates`, same operator, same line). `differs=1`
means the mutant is not equivalent: some check could see it, and none does.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D3/s3/probe.py [ID ...]
Expect: `RESULT <id> base=<v> mutant=<v> differs=1` for every listed id;
        the null arm (`--null`: mutant replaced by its own line + a comment)
        prints differs=0 for every id.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: 4-core cloud container.
Key: the returned value of the instrumented production symbol, never an input attribute.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import importlib, sys, types
from pathlib import Path
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import harness  # noqa: E402,F401  (tests/harness.py: the HA stub wiring every driver uses)
import mutation_table as mt  # noqa: E402
print("thread_factor=1 (pinned)")
PKG = "custom_components/heatpump_optimizer/"


def mutant_module(mod, line, kind, null=False, nth=0):
    path = Path(PKG + mod + ".py")
    src = path.read_text()
    muts = [m for m in mt.candidates(path.resolve(), mt.RATCHETED)
            if m["line"] == line and m["kind"] == kind]
    m = muts[nth]
    lines = src.splitlines(True)
    lines[line - 1] = (m["old"] + "  # null control" if null else m["new"]) + "\n"
    name = f"heatpump_optimizer.{mod}"
    orig = importlib.import_module(name)
    new = types.ModuleType(name)
    new.__package__ = "heatpump_optimizer"
    new.__file__ = orig.__file__
    sys.modules[name + "__mut"] = new
    exec(compile("".join(lines), orig.__file__, "exec"), new.__dict__)
    return orig, new, m


PROBES = {}


def probe(pid, mod, line, kind, nth=0):
    def deco(fn):
        PROBES[pid] = (mod, line, kind, nth, fn)
        return fn
    return deco


@probe("away217", "away", 217, "GUARD_OFF")
def _(m):
    return m.interpret_presence("home", "sensor.family_presence", {})


@probe("away207", "away", 207, "RETURN_DEL")
def _(m):
    return m.interpret_presence("home", "binary_sensor.hall", {"device_class": "presence"})


@probe("dhw439", "dhw_schedule", 439, "GUARD_OFF")
def _(m):
    # Monday carries a per-weekday override (dhw_windows_mon, #1260); the default spec says 06-07.
    fallback = m.parse_windows("06:00-07:00")
    overrides = [m.parse_windows("21:00-22:00")] + [None] * 6
    return m.windows_for_day(None, 0, fallback, day_overrides=overrides)


@probe("dhwl510", "dhw_learning", 510, "GUARD_OFF")
def _(m):
    # #42 rollback: a learner snapshot's 24-hour profile must come back.
    from dataclasses import replace
    from harness import FakeHass
    from heatpump_optimizer.thermal_model import ThermalParameters
    box = [ThermalParameters()]

    def publish(**f):
        box[0] = replace(box[0], **f)
    learner = m.DhwProfileLearner(
        FakeHass(), "probe", lambda: box[0], publish=publish,
        frozen=lambda *a, **k: None, heating_active=lambda: False,
        external_heat_active=lambda: False)
    snap = [0.0] * 24
    snap[7] = 1.0
    learner.apply_payload({"hourly_profile": snap})
    return [round(x, 4) for x in learner.hourly_profile][:9]


@probe("away293", "away", 293, "GUARD_OFF")
def _(m):
    # A pump that lifts the room 0.5 K per 15-min step reaches +2 K in 1 h.
    from dataclasses import dataclass

    @dataclass
    class S:
        room_temperature: float

    class P:
        max_electrical_power = 3.0

    class Model:
        params = P()

        def simulate_step(self, s, power, out, dt_hours):
            return S(s.room_temperature + 0.5)
    return m.estimate_recovery_hours(Model(), S(19.0), 21.0, 0.0, 0.25)


@probe("away550", "away", 550, "GUARD_OFF")
def _(m):
    # A naive return time read from a helper, an aware 'now' two hours east of UTC.
    import asyncio
    from datetime import datetime, timezone, timedelta
    tz = timezone(timedelta(hours=2))
    now = datetime(2026, 1, 10, 10, 0, tzinfo=tz)
    st = m.AwayState()

    async def est(_c):
        return 1.0
    try:
        asyncio.run(m._apply_return(st, datetime(2026, 1, 10, 12, 0), now, 21.0, est))
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    return round(st.hours_until_return, 3)


@probe("freq165", "freq_control", 165, "GUARD_OFF")
def _(m):
    # Two young readings in one decile: 0.04 and 0.06 kW/Hz -> plain mean 0.05.
    fm = m.FrequencyMap()
    fm.observe(50.0, 2.0, 20.0, 100.0)
    fm.observe(50.0, 3.0, 20.0, 100.0)
    return [round(v[0], 5) for v in fm.buckets.values()]


@probe("dhwl339", "dhw_learning", 339, "GUARD_OFF")
def _(m):
    # One NaN tank reading (an unavailable sensor read through as float('nan')).
    import asyncio
    from dataclasses import replace
    from harness import FakeHass
    from heatpump_optimizer.thermal_model import ThermalParameters
    box = [ThermalParameters()]

    def publish(**f):
        box[0] = replace(box[0], **f)
    learner = m.DhwProfileLearner(
        FakeHass(), "probe", lambda: box[0], publish=publish,
        frozen=lambda *a, **k: None, heating_active=lambda: False,
        external_heat_active=lambda: False)
    asyncio.run(learner.standby.async_learn(float("nan"), 50.0, 2.0))
    return repr(learner.standby.rate)


@probe("scen369", "scenario_offer", 369, "GUARD_OFF")
def _(m):
    # A recorder statistic kept in Wh, asked for in kWh: 12 345 Wh is 12.345 kWh.
    return m._scale_stat_value(12345.0, "Wh", "kWh")


@probe("pv67", "pv", 67, "GUARD_OFF")
def _(m):
    # PV switched off in the options (enabled=False) but a peak still on file.
    import numpy as np
    cfg = m.PVConfig(enabled=False, peak_kw=6.0)
    return [round(float(x), 3) for x in m.forecast_production_kw(np.array([0.0, 500.0, 1000.0]), cfg)]


@probe("presets264", "presets", 264, "GUARD_OFF")
def _(m):
    # Two-zone house with floor heating upstairs: the upper zone carries emitter slab mass.
    p = m.BuildingPreset(two_zone=True, upper_emitter=m.EMITTER_FLOOR, lower_emitter=m.EMITTER_FLOOR).validate()
    d = m.derive(p)
    return {k: v for k, v in d.items() if "upper" in k or "lower" in k}


def main(argv):
    null = "--null" in argv
    ids = [a for a in argv if not a.startswith("--")] or list(PROBES)
    for pid in ids:
        mod, line, kind, nth, fn = PROBES[pid]
        orig, new, m = mutant_module(mod, line, kind, null, nth)
        b, v = fn(orig), fn(new)
        print(f"RESULT {pid} {mod}.py:{line} {kind} base={b!r} mutant={v!r} "
              f"differs={int(repr(b) != repr(v))}{' (null arm)' if null else ''}")


if __name__ == "__main__":
    main(sys.argv[1:])
