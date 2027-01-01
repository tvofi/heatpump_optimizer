"""Shared parts of verify-D0-2's own harnesses (not a harness itself).

My own fix arms, written without the finder's patches, each a mock.patch on production:
  hold71   every non-expensive step before the last expensive one holds, except the first K cheap steps (K = env V_OPEN, 2)
  zero72   _run_plans also offers the plan with each sub-floor free RUN removed (all of them, and the smallest alone)
  free73   _run_bounds leaves the headroom free beside a hot-water draw at or above the floor
  cont74   a hot-water space multi-start gets, BESIDE its own starts, the two best starts moved over smoothed corners
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import contextlib, sys, time  # noqa: E401,E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402
ROOT = os.path.expanduser("~/audit-r13-D0-s2")
sys.path.insert(0, ROOT + "/dev/audit/rounds/round13/D0/s2-twin")
import numpy as np  # noqa: E402
from d0_s2_common import START, TimingTracker, build_grid_cell  # noqa: E402,F401  (grid cells only)
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer import optimizer as om, runs  # noqa: E402
from heatpump_optimizer.thermal_model import WalkTrail, WeatherSeries  # noqa: E402
DT = 0.25
H = om.HeatPumpOptimizer


@contextlib.contextmanager
def arm(name):
    with contextlib.ExitStack() as st:
        P = lambda o, n, f: st.enter_context(mock.patch.object(o, n, f))  # noqa: E731
        if name == "hold71":
            real, k = H._derive_hold_schedule, int(os.environ.get("V_OPEN", "2"))

            def derive(self, power, prices, lows):
                out = real(self, power, prices, lows)
                if out is not None:
                    return out
                q25, q40, q85 = np.percentile(prices, [25, 40, 85])
                if q85 <= 1.05 * q25:
                    return None
                peak = np.flatnonzero(prices >= q85)
                hold = (np.arange(len(prices)) < peak[-1]) & (prices < q85)
                hold[np.flatnonzero(hold & (prices <= q40))[:k]] = False
                if not hold.any():
                    return None
                p, lows = self.model.params, np.asarray(lows, float)
                lows = lows.max(axis=0) if lows.ndim > 1 else lows
                return np.where(hold, lows, float(p.mixing_valve_target or p.comfort_ceiling))
            P(H, "_derive_hold_schedule", derive)
        elif name == "zero72":
            real = om._run_plans

            def plans(opt, h, space, other, lo, hi, cycled):
                out = real(opt, h, space, other, lo, hi, cycled)
                fl = runs.floor_kw(opt.model.params.min_electrical_power)
                free = (other <= 0) & (lo <= 0) & ~cycled & (space > 0) & (space < fl - 1e-9)
                if free.any():
                    edge = np.flatnonzero(np.diff(np.r_[0, free.astype(int), 0]))
                    groups = sorted((range(a, b) for a, b in zip(edge[::2], edge[1::2])), key=lambda g: space[list(g)].sum())
                    for x in ({i for g in groups for i in g}, set(groups[0])):
                        y = space.copy(); y[list(x)] = 0.0
                        y = np.where((y > 0) & (y < fl) & (other <= 0) & ~cycled, np.minimum(fl, hi), y)
                        out.append(y)
                return out
            P(om, "_run_plans", plans)
        elif name == "free73":
            box, rb, seen = om._stage_box, om._run_bounds, {}

            def stage(*a):
                seen["r"] = box(*a)
                return seen["r"]

            def bounds(plan, lo, hi, fl):
                out, other = rb(plan, lo, hi, fl), seen["r"][2]
                return [(float(lo[i]), float(hi[i])) if other[i] >= fl - 1e-9 else b for i, b in enumerate(out)]
            P(om, "_stage_box", stage); P(om, "_run_bounds", bounds)
        elif name == "cont74":
            real, cur = om._multi_start_minimize, {}
            desc = om._descend

            def descend(opt, *a, **k):
                cur["o"] = opt
                try:
                    return desc(opt, *a, **k)
                finally:
                    cur.clear()

            def multi(obj, starts, bounds, args=(), **kw):
                o = cur.get("o")
                if o is not None and o.model.params.two_zone_enabled and not o.model.params.nzone_active:
                    o._breach_width_k = om._CONTINUATION_WIDTH_K
                    try:
                        mv = [np.asarray(om._lbfgsb_run(obj, kw.get("batch_objective"), s, bounds, args, 200).x, float) for s in starts]
                    finally:
                        o._breach_width_k = 0.0
                    starts = [*starts, *sorted(mv, key=lambda x: float(obj(x, *args)))[:2]]
                return real(obj, starts, bounds, args=args, **kw)
            P(om, "_descend", descend); P(om, "_multi_start_minimize", multi)
        elif name != "prod":
            raise SystemExit(f"unknown arm {name}")
        yield


def cell(name, extra=0):
    pr, we, zo, dh, pl, hz = name.split("/")
    return build_grid_cell(pr, we, zo, dh, pl, int(hz[:-1]), extra_steps=extra)


def inputs(b, state, k, n):
    s = slice(k, k + n)
    return solve_inputs(initial_state=state, prices=b["prices"][s], outdoor_temps=b["outdoor"][s], wind_speeds=b["wind"][s],
                        precipitation=b["rain"][s], solar_radiation=b["solar"][s], start_time=b["start"] + timedelta(hours=k * DT))


def plan(r):
    s = np.asarray(r.power_schedule, float)
    d = np.asarray(r.dhw_power_schedule or np.zeros_like(s), float)
    return s, d, (np.asarray(r.valve_target_schedule, float) if r.valve_target_schedule else None)


def value(r):
    k = getattr(r, "_ranked_dhw_breach_cost", None)
    return float(r.objective_value) + float(r.dhw_breach_cost if k is None else k)


def walk(b, state, k, s, d, v):
    """My own execution on the cell's model: end state, money, cold and hot degree-hours."""
    m, c = len(s), slice(k, k + len(s))
    tr = WalkTrail()
    t = b["model"].simulate_trajectory_with_dhw(
        state, s, d, WeatherSeries(outdoor_temps=b["outdoor"][c], wind_speeds=b["wind"][c], precipitation=b["rain"][c], solar_radiation=b["solar"][c]),
        step_hours=np.array([((k + i) * DT) % 24 for i in range(m)]), dt_hours=DT, valve_targets=v, trail=tr)
    cold = hot = 0.0
    for z in ((t[2], t[3]) if b["two_zone"] else (t[0],)):
        for i in range(m):
            lo, hi = b["opt_cfg"].get_temp_bounds(((k + i + 1) * DT) % 24)[:2]
            cold += max(0.0, lo - z[i + 1]) * DT; hot += max(0.0, z[i + 1] - hi) * DT
    return tr.states[-1], float(np.sum((s + d) * b["prices"][c]) * DT), cold, hot
