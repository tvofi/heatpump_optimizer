#!/usr/bin/env python3
"""The finders' own hot-water scripts on a tree of either shape: with the plan as arrays (v12.0.0) or in one record (ADR-R13-005).

  FIND=<folder with the finders' files> python3 finders.py minrun|dhwmove|dhwdp|h72|raises [cells]     from the root of a tree

minrun   #5333: surplus_sek, the hot-water bill less the bill after whole-step moves production's own score admits, 40 cells
dhwmove  #5330: dhw_gap, the plan's value less its value after greedy moves of whole steps
dhwdp    #5327: dhw_gain, the shipped hot-water bill less that of a dynamic program on the same tank
h72      #5115: max_buffer_gap_k, the objective's buffer against the published walk's
raises   #5437: tank steps walked inside `_apply_dhw_min_run` per solve (the finder's count, without its solver hooks)
Nothing of a finder's measure is changed here. Only what production hands to its hooks is put in the shape the finder wrote them for.
"""
import inspect
import os
import sys
import time
import types
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub"]
import numpy as np  # noqa: E402

import heatpump_optimizer  # noqa: E402
import heatpump_optimizer.coordinator  # noqa: E402,F401  every production import done before the stand-in goes in
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, optimizer as real, thermal_model as tm  # noqa: E402

FIND = os.environ["FIND"]
PLAYED, WALK, POWER = real._played_plan, real._walk_inputs, real._with_dhw_power
NEW = "plan" in inspect.signature(PLAYED).parameters
SEEN = []


def record(opt, space, dhw):
    return real._PlanRecord(space=np.asarray(space, dtype=float), dhw=np.asarray(dhw, dtype=float), status="optimal", objective_value=0.0,
                            avail=getattr(opt, "_space_avail", None), requirement=getattr(opt, "_dhw_requirement", None))


def old_played(opt, h, objective, weather, draws, space, dhw, heat, whole=True):
    score, breach, walk, trail = PLAYED(opt, h, objective, weather, draws, record(opt, space, dhw), heat, whole)
    return types.SimpleNamespace(objective_value=score.total, dhw_breach_cost=breach, walk=walk, new=(score, breach, walk, trail))


def adapted(hook):
    def played(opt, h, objective, weather, draws, plan, heat, whole=True):
        opt._space_avail, opt._dhw_requirement = plan.avail, plan.requirement
        SEEN.append(plan)
        return hook(opt, h, objective, weather, draws, plan.space, plan.charge, heat, whole).new
    return played


def old_walk(opt, space, dhw, p_max):
    return WALK(opt, record(opt, space, dhw), p_max)


class StandIn(types.ModuleType):
    """The optimizer module as the finders' scripts see it."""

    def __getattr__(self, name):
        return {"_played_plan": old_played, "_walk_inputs": old_walk}.get(name) or getattr(real, name)

    def __setattr__(self, name, value):
        setattr(real, name, adapted(value) if name == "_played_plan" else value)

    def __delattr__(self, name):
        if name == "_played_plan":
            real._played_plan = PLAYED
        else:
            delattr(real, name)


if NEW:
    heatpump_optimizer.optimizer = StandIn("heatpump_optimizer.optimizer")
    OPTIMIZE = real.HeatPumpOptimizer.optimize

    def optimize(self, *a, **k):
        SEEN.clear()
        r = OPTIMIZE(self, *a, **k)
        d = np.asarray(r.dhw_power_schedule, dtype=float)
        mine = [p for p in SEEN if p.dhw is not None and p.charge.size == d.size and np.allclose(p.charge, d, atol=1e-6)]
        if mine:
            self._space_avail, self._dhw_requirement = mine[-1].avail, mine[-1].requirement
        return r
    real.HeatPumpOptimizer.optimize = optimize
if not hasattr(dp, "SHORTFALL_K"):
    dp.SHORTFALL_K = dc.SHORTFALL_K


def minrun(cells):
    sys.path.insert(0, os.path.join(FIND, "seats/D0-s3"))
    import minrun as m
    if not cells:
        import subprocess
        plane = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid", "--plane", "price-weather"], capture_output=True, text=True, check=True).stdout.split()
        cells = [f"{c}/single-zone/dhw/plain/24h" for c in plane]
    rows = []
    for c in cells:
        r = m.one((c, False, False))
        rows.append(r)
        print(f"{r['cell']:55s} {r['move']} saved={r['gain']:.3f} of dhw bill {r['bill']:.3f} (plan bill {r.get('total', 0):.2f}) breach={r['breach']:.1f} window_min={r.get('win')} redundant={r['redundant']}", flush=True)
    ok = [r for r in rows if r["breach"] == 0]
    priced, flat = [r for r in ok if not r["cell"].startswith("flat/")], [r for r in ok if r["cell"].startswith("flat/")]
    print(f"RESULT surplus_sek={sum(r['gain'] for r in priced):.4f} SEK/day over {len(priced)} priced cells, hot-water bill {sum(r['bill'] for r in priced):.3f}, all cells' bill {sum(r['bill'] for r in rows):.3f}")
    print(f"RESULT redundant_steps={sum(r['redundant'] for r in rows)} over {len(rows)} cells; surplus_flat={sum(r['gain'] for r in flat):.4f}; breached_cells={len(rows) - len(ok)}")


def dhwmove(cells):
    sys.path.insert(0, os.path.join(FIND, "seats/D0-s2"))
    import dhwmove as m
    rows = []
    for c in cells or ["winter_extreme/winter_mild/two-zone/dhw/plain/24h", "winter_extreme/winter_cold/two-zone/dhw/plain/24h", "winter_typical/winter_mild/single-zone/dhw/plain/24h",
                       "winter_narrow/winter_mild/single-zone/dhw/valve-storage/24h", "winter_moderate/winter_mild/two-zone/dhw/plain/24h", "winter_extreme/winter_mild/single-zone/dhw/plain/48h"]:
        r = m.climb(c, None, "")
        r.pop("r", None)
        rows.append(r)
        print(f"RESULT dhw_gap[{c}]=" + (f"{r['gap_sek']:.4f} SEK dE={r['dE']:.3f} of {r['energy']:.2f} breach={r['breach']:.2f} evals={r['evals']}" if "gap_sek" in r else str(r.get("skipped"))), flush=True)
    print(f"RESULT dhw_gap_sum={sum(r.get('gap_sek', 0.0) for r in rows):.4f} SEK over {len(rows)} cells")


def dhwdp(cells):
    sys.path.insert(0, os.path.join(FIND, "seats/D0-s1"))
    import cells as built
    sys.modules["cells"] = built
    import dhw_dp as m
    for c in cells or ["winter_extreme/winter_mild/single-zone/dhw/plain/24h", "flat/winter_mild/single-zone/dhw/plain/24h", "winter_typical/winter_mild/single-zone/dhw/plain/24h"]:
        opt, inp, p, args, st = m.solve(c)
        row = m.dp(opt, inp, args, st)
        print(f"RESULT dhw_gain[{c}]={row['gain']:.4f} SEK (parity_ok={row['ok']}, shipped hot-water bill {row['ship']:.3f}, plan bill {float(p.predicted_cost):.3f}); "
              f"shortfall {row['gaps']:.4f} K, charging steps {row['steps']}", flush=True)


def h72(_cells):
    if NEW:
        params = list(inspect.signature(POWER).parameters)
        if "tank" in params or "state" in params:  # the head's own callers hand the tank's start and draws; the finder's two days start at 58, 35 and 59.5 C
            def power(weather, dhw, model, space=None):
                from profiles import DT
                start, draws = TANK[len(dhw)]
                if "tank" in params:
                    return POWER(weather, dhw, model, (start, draws), DT, space)
                with mock.patch.object(tm.ThermalModel, "dhw_draw_rates", lambda _self, _hours: np.asarray(draws)):
                    return POWER(weather, dhw, model, types.SimpleNamespace(dhw_temperature=start), np.arange(len(dhw)) * DT % 24, DT, space)
            TANK = {96: (58.0, np.full(96, 0.2))}
            real._with_dhw_power = power
            batch = tm.ThermalModel.simulate_trajectory_batch
            for start in (35.0, 58.0, 59.5):
                TANK[8] = (start, np.zeros(8))
                print(f"-- the 8-step sweep's row at {start} C is the one to read in this block")
                sys.path.insert(0, os.path.join(FIND, "dev/audit/rounds/round13/D2/s1-twin"))
                import h72_combi_store_below as m
                m.main()
            assert batch is tm.ThermalModel.simulate_trajectory_batch
            return
    sys.path.insert(0, os.path.join(FIND, "dev/audit/rounds/round13/D2/s1-twin"))
    import h72_combi_store_below as m
    m.main()


def raises(cells):
    import golden
    from profiles import solve_inputs
    inside, count = [0], {"extend": 0, "step": 0, "builds": 0}
    extend, step, minrun_ = tm.ThermalModel.extend_dhw_temps, tm.ThermalModel.simulate_dhw_step, dp.DhwPlanner._apply_dhw_min_run

    def w_extend(self, temps, from_step, plan, *a, **k):
        if inside[0]:
            count["extend"] += max(0, len(plan) - int(from_step))
        return extend(self, temps, from_step, plan, *a, **k)

    def w_step(self, *a, **k):
        count["step"] += bool(inside[0])
        return step(self, *a, **k)

    def w_min(self, *a, **k):
        inside[0] += 1
        count["builds"] += 1
        began = time.thread_time()
        try:
            return minrun_(self, *a, **k)
        finally:
            inside[0] -= 1
            count["ms"] = count.get("ms", 0.0) + 1e3 * (time.thread_time() - began)
    last, build = {"steps": 0, "ms": 0.0, "on": 0, "all": 0.0}, dp.DhwPlanner._build_dhw_requirements
    settle = getattr(dc, "settle", None)

    def w_settle(*a, **k):
        last["on"] += 1
        began = time.thread_time()
        try:
            return settle(*a, **k)
        finally:
            last["on"] -= 1
            last["ms"] += 1e3 * (time.thread_time() - began)

    def w_all(self, temps, from_step, plan, *a, **k):
        if last["on"]:
            last["steps"] += max(0, len(plan) - int(from_step))
        return w_extend(self, temps, from_step, plan, *a, **k)

    def w_build(self, *a, **k):
        began = time.thread_time()
        try:
            return build(self, *a, **k)
        finally:
            last["all"] += 1e3 * (time.thread_time() - began)
    with mock.patch.object(tm.ThermalModel, "extend_dhw_temps", w_all), mock.patch.object(tm.ThermalModel, "simulate_dhw_step", w_step), \
            mock.patch.object(dp.DhwPlanner, "_apply_dhw_min_run", w_min), mock.patch.object(dp.DhwPlanner, "_build_dhw_requirements", w_build), \
            mock.patch.object(dc, "settle", w_settle, create=True):
        for name in cells or ["winter_single_dhw", "horizon_48h", "dhw_schedule_off"]:
            b = golden.make(**golden.SCENARIOS[name])
            count.update(extend=0, step=0, builds=0, ms=0.0)
            last.update(steps=0, ms=0.0, all=0.0)
            began = time.thread_time()
            r = b["optimizer"].optimize(inputs=solve_inputs(
                initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
                solar_radiation=b["solar"], start_time=golden.START))
            print(f"RESULT raises[{name}] tank steps walked inside the least-run stage {count['extend'] + count['step']} ({count['extend']} asked, {count['step']} taken) "
                  f"in {count['builds']} builds, {count['ms']:.1f} ms; the last pass walks {last['steps']} steps in {last['ms']:.1f} ms of {last['all']:.1f} ms the builds take "
                  f"and {1e3 * (time.thread_time() - began):.0f} ms the solve takes; status {r.status} cost {float(r.predicted_cost):.6f}", flush=True)


if __name__ == "__main__":
    print(f"shape: {'one record' if NEW else 'arrays'}; load {os.getloadavg()[0]:.1f}", flush=True)
    {"minrun": minrun, "dhwmove": dhwmove, "dhwdp": dhwdp, "h72": h72, "raises": raises}[sys.argv[1]](sys.argv[2].split(",") if len(sys.argv) > 2 else [])
