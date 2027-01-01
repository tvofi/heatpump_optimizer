"""The group's findings read on either tree by one reader that names nothing the group removed.

usage: settled.py <tree> [number of golden hot-water houses]
"""
import os, sys
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[n] = "1"
tree = os.path.abspath(sys.argv[1])
os.chdir(tree)
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import inspect, logging, tempfile
logging.disable(logging.CRITICAL)
os.environ["HPO_PLANDATA"] = tempfile.mkdtemp(prefix="lv_settled_")
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock
import numpy as np
import golden
from profiles import solve_inputs
from heatpump_optimizer import optimizer as om, runs, tariff, thermal_model as tm

NEW = "dhw_power" not in inspect.signature(om.HeatPumpOptimizer._co_optimize).parameters


def built(name, **more):
    spec = dict(golden.SCENARIOS[name])
    spec["config_overrides"] = {**spec.get("config_overrides", {}), **more}
    b = golden.make(**spec)
    return b["optimizer"], solve_inputs(
        initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START)


# #5119: the end the deferred energy is settled on against the published walk's end, with a learned approach.
for name in ("winter_single_no_dhw", *[n for n in golden.SCENARIOS if "no_dhw" in n and n != "winter_single_no_dhw"][:4]):
    opt, si = built(name, heat_pump_max_power=3.0)
    si = replace(si, approach=runs.Approach(entry=np.array([2.8, 2.4]), ramp=np.array([0.8, 0.4]), age_h=0.0, bin_h=0.25))
    ends, real = [], opt._settle_horizon
    names = list(inspect.signature(real).parameters)
    opt._settle_horizon = lambda *a, **k: ends.append({**dict(zip(names, a)), **k}) or real(*a, **k)
    res = opt.optimize(inputs=si)
    last = next(v for n, v in ends[-1].items() if n in ("optimized_end", "plan_end", "end"))
    got = {f: round(float(abs(getattr(last, f) - getattr(res, t)[-1])), 6) for f, t in (
        ("room_temperature", "room_temp_trajectory"), ("slab_temperature", "slab_temp_trajectory")) if getattr(res, t)}
    print(f"#5119 {name}: {got} saving {res.predicted_savings:.4f}", flush=True)

# #5198, #5486 with fakes: the two rejected branches, every attribute of the optimizer compared by identity.
for kind in ("repeat", "raise", "no better"):
    opt = om.HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters.from_config({"two_zone": False, "dhw": True})),
                               om.OptimizationConfig(horizon_hours=1, time_step_minutes=15))
    opt._space_avail, opt._dhw_requirement = np.ones(4), np.full(4, 45.0)
    space, water = np.array([3.0, 3.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0, 0.0])
    planner = SimpleNamespace(_dhw_coil_wood_forecast=lambda *_a, **_k: None)
    plan = water.copy() if kind == "repeat" else np.array([2.0, 0.0, 0.0, 0.0])

    def solve(*a, _opt=opt, _kind=kind):
        _opt_marks = None
        if not NEW:
            _opt._space_avail = np.full(4, 0.25)
        if _kind == "raise":
            raise RuntimeError("boom")
        return om._PlanRecord(space=space, dhw=plan, status="optimal", objective_value=-100.0) if NEW else (space, "optimal", -100.0)
    before = dict(vars(opt))
    with mock.patch.object(om, "_dhw_build", lambda *_a, **_k: (SimpleNamespace(schedule=plan), np.full(4, 50.0))), \
            mock.patch.object(om, "_hot_water_better", lambda *_a, **_k: False):
        h = SimpleNamespace(step_hours=np.arange(4) / 4.0, dt=0.25)
        if NEW:
            first = om._PlanRecord(space=space, dhw=water, status="optimal", objective_value=0.0, avail=np.ones(4), requirement=np.full(4, 45.0))
            kept = opt._co_optimize(h, first, solve_space=solve, p_max=3.0, planner=planner) is first
        else:
            kept = opt._co_optimize(h, space_power=space, dhw_power=water, status="optimal", best_score=0.0, solve_space=solve,
                                    p_max=3.0, planner=planner)[1] is water
    left = [n for n, v in vars(opt).items() if before.get(n) is not v]
    print(f"#5198 {kind}: incumbent kept {kept}, attributes left changed {len(left)} {left}", flush=True)

# The same in real solves: what a given-up re-plan leaves on the optimizer.
calls, left = [0, 0], {}
real_co = om.HeatPumpOptimizer._co_optimize


def spied(self, *a, **k):
    before = dict(vars(self))
    out = real_co(self, *a, **k)
    calls[0] += 1
    first = a[1] if NEW else k.get("dhw_power", a[2] if len(a) > 2 else None)
    if (out is first) if NEW else (out[1] is first):
        calls[1] += 1
        for n, v in vars(self).items():
            if before.get(n) is not v:
                left[n] = left.get(n, 0) + 1
    return out


om.HeatPumpOptimizer._co_optimize = spied
count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
for name in [n for n in golden.SCENARIOS if "no_dhw" not in n][:count]:
    opt, si = built(name)
    opt.optimize(inputs=si)
om.HeatPumpOptimizer._co_optimize = real_co
print(f"#5486 real solves: {calls[0]} re-plans, {calls[1]} given up, attributes left changed {left}", flush=True)

# #5222: a cost that raises, in the scalar, in the batch, in both, and only later.
sig = list(inspect.signature(om.HeatPumpOptimizer._solve_space).parameters)
for kind in ("scalar", "batch", "both", "third call"):
    opt = om.HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters()), om.OptimizationConfig(horizon_hours=1, time_step_minutes=15))
    seen = [0]

    def one(x, *_a, _k=kind, **_kw):
        seen[0] += 1
        if _k in ("scalar", "both") or (_k == "third call" and seen[0] >= 3):
            raise RuntimeError("scalar")
        return float(np.sum(x))

    def rows(x, *_a, _k=kind, **_kw):
        seen[0] += 1
        if _k in ("batch", "both") or (_k == "third call" and seen[0] >= 3):
            raise RuntimeError("batch")
        return np.sum(np.atleast_2d(x), axis=1)
    h = SimpleNamespace(n_steps=4, dt=0.25, prices=np.ones(4), space_blocked=False, space_pins=None, extra_starts=None, power_caps=None, power_caps_extra=None)
    try:
        out = opt._solve_space(np.zeros(4), None, h, 3.0, np.zeros(4), np.zeros(4), one, rows)
        says = (out.status, out.objective_value) if NEW else (out[1], out[2])
        print(f"#5222 {kind}: returned {says}", flush=True)
    except Exception as err:
        print(f"#5222 {kind}: escaped {type(err).__name__} {err}", flush=True)

# #5259: the slope of a step down on a window tied at the cut, by rank of what stands above it.
zeros = np.zeros(5)
for x, k in (([5, 5, 5, 5, 10], 3), ([5, 5, 5, 9, 10], 3), ([5, 5, 5, 5, 5], 3), ([5, 5, 10], 2), ([5, 5, 10], 1), ([3, 5, 7, 9, 10], 3)):
    x = np.array(x, dtype=float)
    bill = tariff.PeakBilling(price_per_kw=20.0, threshold_kw=0.0, peaks_averaged=k, window_minutes=60, dt_hours=1.0,
                              window_days=np.arange(len(x)), distinct_days=True)
    low, high = x.copy(), x.copy()
    low[0] -= 1e-4
    high[0] += 1e-4
    c = tariff.peak_cost_batch(np.stack([low, x, high]), np.zeros(len(x)), bill)
    print(f"#5259 {x.astype(int).tolist()} k={k}: down {(c[1] - c[0]) / 1e-4:.4f} up {(c[2] - c[1]) / 1e-4:.4f}", flush=True)

# #5348: the same plan through both forms of the objective, per pair of emitters, with and without hot water.
for up in ("radiator", "floor"):
    for low in ("radiator", "floor"):
        for dhw in (False, True):
            params = tm.ThermalParameters.from_config({
                "two_zone_mode": "on", "upper_floor_emitter": up, "lower_floor_emitter": low, "dhw_enabled": dhw, "mixing_valve_mode": "none"})
            opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(horizon_hours=6, time_step_minutes=30))
            got, real = [], opt._solve_objectives
            opt._solve_objectives = lambda h, _r=real, _g=got: _g.append(_r(h)) or _g[-1]
            opt.optimize(inputs=solve_inputs(
                initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=25.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                              outdoor_temperature=0.0, dhw_temperature=45.0),
                prices=np.ones(12), outdoor_temps=np.zeros(12), start_time=datetime(2026, 1, 15, tzinfo=timezone.utc)))
            _, one, many, _ = got[-1]
            p = np.full(12, 1.5)
            extra = (np.zeros(12),) if dhw else ()
            gap = abs(float(one(p, *extra)) - float(many(np.stack([p, p * 0.5]), *extra)[0]))
            slabs = bool(getattr(params, "upper_slab_active", None) or (up == "floor"))
            print(f"#5348 upper {up} lower {low} dhw {dhw}: gap {gap:.6f}", flush=True)
