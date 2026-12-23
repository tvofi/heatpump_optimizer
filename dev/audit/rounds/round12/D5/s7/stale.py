#!/usr/bin/env python3
"""Comment units of tests/features.py that the code they describe contradicts (D5 criteria C1 and C2).

Metric: listed units whose stated fact differs from the value the production symbol delivers when driven.
Key:    (value the unit's text states, parsed from the text) != (value production delivers). Editing the
        text or the code so the two agree removes the row; a unit deleted from the file counts 0.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/stale.py [--root DIR] [--perturb freq|tank]
        --root reads tests/features.py from another tree. --perturb sets production to the value a unit states
        (freq: freq_control.FREQ_MAX_KW_PER_HZ 1.0 -> 1.5; tank: ThermalParameters.dhw_tank_volume 200 -> 300),
        in memory: stale_facts and stale_units each fall by one.
Expect: stale_facts=20 in stale_units=15 (exact) at 3b7bae2f984dbdc4b29666e326816db30af4c2ce; null control stale_null=0.
Machine: 4-core Linux x86_64, CPython 3.14. Counts only.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import inspect, re, time
from pathlib import Path
A = sys.argv[1:]
ROOT = Path(A[A.index("--root") + 1]) if "--root" in A else Path(".")
sys.path[:0] = ["tests", "custom_components", "tools/audit"]
import text_ledger  # noqa: E402
from heatpump_optimizer import climate, const, freq_control, pump_arbiter, thermal_model  # noqa: E402
from heatpump_optimizer import dhw_planner  # noqa: E402
F = "tests/features.py"
HERE = Path(__file__).resolve().parent
PERTURB = A[A.index("--perturb") + 1] if "--perturb" in A else ""
if PERTURB == "freq":
    freq_control.FREQ_MAX_KW_PER_HZ = 1.5
Params = thermal_model.ThermalParameters
if PERTURB == "tank":
    Params.__init__.__defaults__ = tuple(
        300.0 if n == "dhw_tank_volume" else d for n, d in
        zip([p for p in inspect.signature(Params).parameters], Params.__init__.__defaults__))

def max_ratio():
    """The largest kW/Hz ratio FrequencyMap.observe folds, by bisection on the draw at 40 Hz."""
    lo, hi = 0.0, 400.0
    for _ in range(60):
        mid = (lo + hi) / 2
        m = freq_control.FrequencyMap(); m.observe(40.0, mid, 20.0, 120.0)
        lo, hi = (mid, hi) if m.buckets else (lo, mid)
    return round(lo / 40.0, 6)

def climate_line():
    src, first = inspect.getsourcelines(climate.HeatPumpOptimizerClimate.async_set_temperature)
    return first, first + len(src) - 1

def tm_line(n):
    return Path(thermal_model.__file__).read_text().splitlines()[n - 1].strip()

def tree_has(name):
    mods = [thermal_model, pump_arbiter]
    return any(hasattr(m, name) for m in mods) or any(
        re.search(rf"\b{re.escape(name)}\b", p.read_text()) for p in Path("custom_components").rglob("*.py"))

def floor_share():
    p = Params(max_electrical_power=14.0)
    return p.nameplate_power_floor_kw / 14.0

def seam_homes(m):
    """Does optimizer.py still define the seam the unit files under it?"""
    from heatpump_optimizer import optimizer
    return re.search(rf"def {m}\b", inspect.getsource(optimizer)) is not None

paths = set((HERE / "tree_paths.txt").read_text().split("\n"))
lo, hi = climate_line()
eps = 0.01 * const.WATER_SPECIFIC_HEAT / 1e-6
#: (label, text anchor, pattern reading the stated fact, delivered value, predicate stated-fact-holds)
CASES = [
    ("C1 freq ratio bound", "FREQ_MAX_KW_PER_HZ (1.5", r"FREQ_MAX_KW_PER_HZ \(([\d.]+)", max_ratio(), lambda m, d: abs(float(m) - d) < 1e-3),
    ("C1 default DHW tank", "single DHW block moves it", r"default (\d+) L tank", Params().dhw_tank_volume, lambda m, d: float(m) == d),
    ("C1 climate citation a", "coordinator's site through the climate", r"climate\.py:(\d+)", (lo, hi), lambda m, d: d[0] <= int(m) <= d[1]),
    ("C1 climate citation b", "The thirteenth site is the coordinator's", r"climate\.py:(\d+)", (lo, hi), lambda m, d: d[0] <= int(m) <= d[1]),
    ("C1 thermal_model citation", "The optional weather arrays default to zero", r"thermal_model\.py:(\d+)", None, lambda m, d: "wind_speeds is None" in tm_line(int(m))),
    ("C1 epsilon floor reader", "The DHW standby coefficient, read raw", r"methods read it as `(max\(ua, 1e-6\))`", inspect.getsource(dhw_planner), lambda m, d: m in d),
    ("C1 orders of magnitude", "One store capacity, read raw", r"8\.62e-04 L -- (two) orders under", round(eps, 2), lambda m, d: 50 <= d < 500),
    ("C2 constant name", "in both zonings, asserted rather than named", r"(EULER_STABILITY_MAX_RATIO)", None, lambda m, d: tree_has(m)),
    ("C2 function name", "as ``_feedback_sent`` leaves it", r"``(_feedback_sent)``", None, lambda m, d: tree_has(m)),
    ("C2 script path", "the residual — every below-bar module", r"(tools/audit/w5-partition/partition\.py)", None, lambda m, d: m in paths),
    *[(f"C2 untracked file {n}", anchor, rf"({n}\.\w+)", None, lambda m, d: any(q.rsplit("/", 1)[-1] == m for q in paths)) for n, anchor in (
        ("repro_loaders", "Each instance through its real store and loader"), ("BLOCKED", "A read cycle that admits no row"),
        ("BLOCKED", "Carry 6 (BLOCKED.md"), ("R10-CEILING-PROBE", "the cheap-night ceiling probe"))],
    *[(f"C1 seam {n}", "One store capacity, read raw", rf"optimizer\.py:({n})", "defined in dhw_planner" if hasattr(dhw_planner, n) or f"def {n}" in inspect.getsource(dhw_planner) else None,
       lambda m, d: seam_homes(m)) for n in ("_dhw_window_floors", "_plan_dhw_min_cost", "_repair_dhw_floor", "_plan_dhw_cheapest_first", "_clamp_dhw_to_capacity")],
    ("C1 rank of the signals", "every arm that must refuse one", r"(a power or frequency signal outranking the meter)", None, None),
]
#: The null: units of the same shapes whose stated fact production does deliver.
NULL = [
    ("default tank, right", "the default 200 L tank", r"default (\d+) L tank", Params().dhw_tank_volume if PERTURB != "tank" else 200.0, lambda m, d: float(m) == d),
    ("free-span closes", "1/SCORE_ALPHA = 20", r"1/SCORE_ALPHA = (\d+)", 1 / const.SCORE_ALPHA, lambda m, d: abs(float(m) - d) < 1e-9),
    ("tank room", "DEFAULT_TANK_ROOM_TEMP (20", r"DEFAULT_TANK_ROOM_TEMP \(([\d.]+)", const.DEFAULT_TANK_ROOM_TEMP, lambda m, d: float(m) == d),
]

def flow_meter_kept():
    """measured heat (kW) flow_meter.read_heat_output_kw returns beside a configured power entity and a frequency sensor."""
    from harness import FakeHass, FakeState
    from heatpump_optimizer import flow_meter, inputs
    from homeassistant.util import dt as dt_util
    now = dt_util.utcnow()
    st = lambda v, u: FakeState(v, unit=u, last_updated=now)
    cfg = {const.CONF_FLOW_METER_ENTITY: "sensor.flow", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
           const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret", const.CONF_POWER_ENTITY: "sensor.p",
           const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}
    hass = FakeHass({"sensor.flow": st("15.0", "L/min"), "sensor.sup": st("35.0", "°C"), "sensor.ret": st("30.0", "°C"),
                     "sensor.p": st("2.0", "kW"), "sensor.hz": st("50", "Hz")})
    return flow_meter.read_heat_output_kw(inputs.InputReader(hass, cfg), cfg)

def run(cases, units):
    bad, bad_units = 0, set()
    for label, anchor, pat, got, holds in cases:
        hit = [(u, l, " ".join(re.sub(r"(?m)^\s*#+ ?", "", t).split())) for u, l, _, t in units]
        hit = [(u, l, t) for u, l, t in hit if anchor in t]
        m = re.search(pat, hit[0][2]) if hit else None
        if holds is None and m:
            got = flow_meter_kept(); ok = got is None
        else:
            ok = m is None or holds(m[1], got)
        bad += not ok
        if not ok: bad_units.add(hit[0][0])
        shown = got if not isinstance(got, str) or len(got) < 60 else "text not in dhw_planner"
        print(f"{'ok   ' if ok else 'STALE'} {label}: {hit[0][0] + ' line ' + str(hit[0][1]) if hit else 'unit gone'}; states {m[1] if m else '-'}; production {shown}")
    return bad, len(bad_units)

t0, c0 = time.process_time(), time.thread_time()
units = text_ledger.units_of(F, (ROOT / F).read_text(), "D5")
facts, n_units = run(CASES, units)
print(f"RESULT stale_facts={facts} count")
print(f"RESULT stale_units={n_units} count")
print(f"RESULT stale_null={run(NULL, units)[0]} count")
print(f"RESULT nameplate_floor_share={floor_share():.4f} ratio")
print(f"RESULT freq_ratio_bound={max_ratio()} kW/Hz")
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - c0, 1e-9):.3f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
