#!/usr/bin/env python3
"""Plan cost / comfort / solve-time bench over tests/golden.py SCENARIOS.

  bench.py run --tree DIR --out F.json [--judge DIR] [--rows RE]
                [--serves valve|zones|wood|dhw|away] [--repeat 1] [--jobs 4]
  bench.py compare --a a.json --b b.json --null a2.json [--all]
  bench.py rows [--judge DIR]          (feature coverage of every row)

HOW A PLAN IS JUDGED. Two phases, each in its own processes.
1. arm: production (custom_components) comes from --tree; the scenario inputs
   come from the JUDGE tree's golden.capture(), so both arms get one input set
   (the arm's tests/ are never read). The plan is read off the result object.
2. judge: a fresh interpreter imports production from --judge, rebuilds the row
   with golden.capture() (its own solve starved to maxiter=1: only its horizon,
   comfort bounds, hot-water requirement and settlement arguments are kept), then
   replays the arm's space power, DHW power and valve targets through the
   judge's simulate_trajectory[_with_dhw]. The arm's own model grades nothing.

Per row, all from the judge replay:
  cost      energy (judge's _energy_cost_fn: raw prices, PV surplus) + peak
            tariff (_grid_report) + stored-heat settlement (_settle_horizon).
            The verdict metric. `energy_peak` omits the settlement.
  cold_dh   degree-hours under the comfort floor, summed over zones; `hot_dh`
            over the ceiling; `dhw_dh` under the hot-water requirement.
  cpu_s     process_time of the arm's optimize(), BLAS 1 thread, min of --repeat.
  replay_err  max |judge room/DHW temp - arm's published| (K). About 0 when the
            arm's physics equals the judge's; non-zero means the model differs.

VERDICT per row and metric: MOVES when |delta| > max(floor, 2 x null), else
same. cost: floor 1 % of |a| (at least 0.01 money). comfort (cold, hot, dhw):
floor 1 % of a, at least 0.05 degree-hours. cpu: floor 1 %; its null is
max(this row's, 90th percentile over rows), one row's two samples being too few.
A row that errors in one arm only is MOVES.
"""
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"
os.environ.setdefault("OPENBLAS_CORETYPE", "Haswell")
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"   # never write into a tree
sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import re
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

DEFAULT_JUDGE = "<work>/B"
PLAN_KEYS = ("power_schedule", "dhw_power_schedule", "valve_target_schedule",
             "displace_schedule", "heat_pump_on_schedule", "optimal_setpoints")
G = {}   # per worker


def _init(prod, judge, warm):
    os.chdir(tempfile.mkdtemp(prefix="bench-"))  # golden inserts relative paths
    prod, judge = os.path.realpath(prod), os.path.realpath(judge)
    sys.path[:0] = [f"{prod}/custom_components", f"{judge}/tests/hastub", f"{judge}/tests"]
    import heatpump_optimizer
    assert os.path.realpath(heatpump_optimizer.__file__).startswith(prod + "/"), heatpump_optimizer.__file__
    import golden
    from heatpump_optimizer import optimizer as om
    G.update(golden=golden, om=om)
    cls = om.HeatPumpOptimizer
    solve = cls.optimize

    def optimize(self, *, inputs):
        t = time.process_time()
        res = solve(self, inputs=inputs)
        G.update(cpu=time.process_time() - t, res=res, opt=self)
        return res
    cls.optimize = optimize
    if warm:
        _capture("horizon_6h")   # first-call imports are not a row's CPU
    else:
        multi = om._multi_start_minimize

        def starved(*a, **kw):
            kw["maxiter"] = 1
            return multi(*a, **kw)
        om._multi_start_minimize = starved
        settle = cls._settle_horizon

        def keep(self, *a, **kw):
            G["settle"] = (a, kw)
            return settle(self, *a, **kw)
        cls._settle_horizon, G["settle_fn"] = keep, settle


def _capture(name):
    G.pop("res", None)
    try:
        G["golden"].capture(name, G["golden"].SCENARIOS[name])
    except SystemExit as err:          # golden's physical invariants
        if "res" not in G:
            raise
        return str(err)
    return None


def _describe(name):
    spec = G["golden"].SCENARIOS[name]
    built = G["golden"].make(**spec)
    p, cfg = built["optimizer"].model.params, built["optimizer"].config
    state = built["state"]
    tags = []
    if p.mixing_valve_mode not in (None, "none"):
        tags.append("valve")
    if p.two_zone_enabled or p.nzone_active:
        tags.append("zones")
    if p.two_tank_modelled or state.external_heat_active:
        tags.append("wood")
    if p.dhw_enabled:
        tags.append("dhw")
    # away: a setback-level comfort target, or a holiday calendar
    if built["optimizer"].config.target_temp <= 17 or getattr(cfg, "holiday_dates", None):
        tags.append("away")
    zones = 1 + bool(p.two_zone_enabled)
    if p.nzone_active:
        zones = len(p.zone_heat_losses)
    info = dict(serves=tags, zones=zones, valve=str(p.mixing_valve_mode),
                tank_l=p.buffer_tank_volume, store=bool(p.buffer_is_store),
                two_tank=bool(p.two_tank_modelled), coil=bool(p.dhw_coil_active),
                combi=bool(p.dhw_store.combi), layout=str(p.topology_layout))
    return name, info


def _arm(job):
    name, repeat = job
    try:
        cpus = []
        for i in range(repeat):
            warn = _capture(name)
            cpus.append(G["cpu"])
            if i == 0:
                res = G["res"]
                plan = {k: (None if getattr(res, k) is None else list(getattr(res, k))) for k in PLAN_KEYS}
                out = dict(plan=plan, predicted_cost=float(res.predicted_cost), status=res.status,
                           invariant=warn,
                           room=list(res.upper_temp_trajectory) + list(res.lower_temp_trajectory)
                           + list(res.room_temp_trajectory),
                           dhw=list(res.dhw_temp_trajectory or []))
        blob = json.dumps({k: _round(v) for k, v in out["plan"].items()}, sort_keys=True)
        out.update(hash=hashlib.sha256(blob.encode()).hexdigest()[:16], cpu_s=min(cpus))
        return name, out
    except BaseException as err:   # noqa: B902 - a broken arm is a finding
        return name, dict(error=f"{type(err).__name__}: {err}", trace=traceback.format_exc()[-1500:])


def _round(v):
    return None if v is None else [round(float(x), 6) for x in v]


def _judge(job):
    name, arm = job
    if "error" in arm:
        return name, arm
    try:
        import numpy as np
        om = G["om"]
        G.pop("settle", None)
        _capture(name)
        opt = G["opt"]
        (h, weather, targets, base_end, _old_end, base_cost), kw = G["settle"]
        model, n, dt, plan = opt.model, h.n_steps, h.dt, arm["plan"]
        space = np.asarray(plan["power_schedule"], dtype=float)
        dhw = np.asarray(plan["dhw_power_schedule"] or np.zeros(len(space)), dtype=float)
        if len(space) != n:
            raise ValueError(f"plan has {len(space)} steps, judge horizon {n}")
        valve = plan["valve_target_schedule"]
        valve = None if not valve else np.asarray(valve, dtype=float)
        if model.params.dhw_enabled:
            end = []
            tr = model.simulate_trajectory_with_dhw(
                h.initial_state, space, dhw, weather, step_hours=h.step_hours, dt_hours=dt,
                valve_targets=valve, end_state=end)
            room, _, up, low, tank = tr[:5]
            end = end[0]
        else:
            tr = model.simulate_trajectory(h.initial_state, space, weather, dt_hours=dt,
                                           valve_targets=valve, step_hours=h.step_hours)
            room, _, up, low = tr[:4]
            tank = None
            end = opt._replay_end_state(h.initial_state, space, weather, dt, valve_targets=valve)
        zones = [up, low] if model.params.two_zone_enabled else [room]
        cold = sum(np.maximum(0, h.temp_min_bounds - z[1:]).sum() for z in zones) * dt
        hot = sum(np.maximum(0, z[1:] - h.temp_max_bounds).sum() for z in zones) * dt
        short = 0.0
        if tank is not None and opt._dhw_requirement is not None:
            short = np.maximum(0, np.asarray(opt._dhw_requirement)[:n] - tank[1:n + 1]).sum() * dt
        total = space + dhw
        grid = opt._grid_report(total, opt.config.baseline_load_array(n), dt, h.start_time, h.compressor_running)
        money = float(opt._energy_cost_fn(h.money_prices, dt)(total)) + grid["peak_cost"]
        settle = G["settle_fn"](opt, h, weather, targets, om._sharing_wood_side(base_end, end), end, base_cost, **kw)
        mine = np.concatenate([up, low, room])
        err = 0.0
        if len(arm["room"]) == len(mine):
            err = float(np.max(np.abs(np.asarray(arm["room"]) - mine)))
        if tank is not None and len(arm["dhw"]) == len(tank):
            err = max(err, float(np.max(np.abs(np.asarray(arm["dhw"]) - tank))))
        row = {k: arm[k] for k in ("hash", "cpu_s", "predicted_cost", "status", "invariant", "plan")}
        row.update(cost=money + float(settle), energy_peak=money, settlement=float(settle),
                   kwh=float(total.sum() * dt), starts=grid["starts"], cold_dh=float(cold),
                   hot_dh=float(hot), dhw_dh=float(short), replay_err=err)
        return name, row
    except BaseException as err:   # noqa: B902
        return name, dict(error=f"judge: {type(err).__name__}: {err}", trace=traceback.format_exc()[-1500:])


def _pool(jobs, prod, judge, warm):
    return ProcessPoolExecutor(jobs, mp_context=get_context("spawn"), initializer=_init,
                               initargs=(prod, judge, warm))


def _features(judge, jobs):
    with _pool(1, judge, judge, False) as ex:
        ex.submit(int).result()
        import ast
        tree = ast.parse(open(f"{judge}/tests/golden.py").read())
        names = next([k.value for k in n.value.keys] for n in tree.body
                     if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", "") == "SCENARIOS")
        return dict(ex.map(_describe, names))


def run(a):
    t0 = time.time()
    info = _features(a.judge, a.jobs)
    names = [n for n in info if (not a.rows or re.search(a.rows, n))
             and (not a.serves or a.serves in info[n]["serves"])]
    if not names:
        sys.exit("no rows selected")
    with _pool(a.jobs, a.tree, a.judge, True) as ex:
        arms = dict(ex.map(_arm, [(n, a.repeat) for n in names]))
    with _pool(a.jobs, a.judge, a.judge, False) as ex:
        rows = dict(ex.map(_judge, [(n, arms[n]) for n in names]))
    for n in names:
        rows[n]["features"] = info[n]
    wall = time.time() - t0
    with open(a.out, "w") as f:
        json.dump(dict(tree=a.tree, judge=a.judge, repeat=a.repeat, jobs=a.jobs, wall_s=wall, rows=rows), f)
    bad = {n: r["error"] for n, r in rows.items() if "error" in r}
    ok = [r for r in rows.values() if "error" not in r]
    print(f"RESULT run rows={len(names)} errors={len(bad)} wall_s={wall:.1f} "
          f"cpu_s={sum(r['cpu_s'] for r in ok):.1f} max_replay_err_K={max((r['replay_err'] for r in ok), default=0):.2e} "
          f"invariant_rows={sum(1 for r in ok if r['invariant'])} out={a.out}")
    for n, e in bad.items():
        print(f"RESULT error {n}: {e[:200]}")


METRICS = (("cost", 0.01), ("cold_dh", 0.05), ("hot_dh", 0.05), ("dhw_dh", 0.05))


def compare(a):
    A, B, N = (json.load(open(p))["rows"] for p in (a.a, a.b, a.null))
    names = [n for n in A if n in B and n in N]
    if not names:
        sys.exit("no common rows")
    missing = (set(A) | set(B)) - set(names)
    ok = [n for n in names if not any("error" in X[n] for X in (A, B, N))]
    nulls = sorted(abs(N[n]["cpu_s"] / A[n]["cpu_s"] - 1) for n in ok)
    cpu_p90 = nulls[int(0.9 * (len(nulls) - 1))] if nulls else 0.0
    moved = {k: [] for k, _ in METRICS + (("cpu", 0),)}
    spread = {k: 0.0 for k in moved}
    plans_diff, null_plans_diff = 0, 0
    print(f"{'row':28} {'plan':5} {'cost_a':>9} {'dcost%':>8} {'dcold':>7} {'dhot':>7} {'ddhw':>7} {'cpu_b/a':>7}  verdict")
    for n in names:
        if n not in ok:
            state = ["err" if "error" in X[n] else "ok" for X in (A, B, N)]
            moved["cost"].append(n)
            print(f"{n:28} ERROR a/b/null={'/'.join(state)}  MOVES")
            continue
        x, y, z = A[n], B[n], N[n]
        same = x["hash"] == y["hash"]
        plans_diff += not same
        null_plans_diff += x["hash"] != z["hash"]
        flags = []
        for k, floor in METRICS:
            noise = abs(z[k] - x[k])
            spread[k] = max(spread[k], noise)
            if abs(y[k] - x[k]) > max(floor, 0.01 * abs(x[k]), 2 * noise):
                moved[k].append(n)
                flags.append(k)
        noise = abs(z["cpu_s"] / x["cpu_s"] - 1)
        spread["cpu"] = max(spread["cpu"], noise)
        ratio = y["cpu_s"] / x["cpu_s"]
        if abs(ratio - 1) > max(0.01, 2 * max(noise, cpu_p90)):
            moved["cpu"].append(n)
            flags.append("cpu")
        dc = 100 * (y["cost"] - x["cost"]) / max(abs(x["cost"]), 1e-9)
        verdict = f"MOVES({','.join(flags)})" if flags else "same"
        if a.all or flags or not same:
            print(f"{n:28} {'same' if same else 'diff':5} {x['cost']:9.3f} {dc:8.2f} {y['cold_dh'] - x['cold_dh']:7.2f} "
                  f"{y['hot_dh'] - x['hot_dh']:7.2f} {y['dhw_dh'] - x['dhw_dh']:7.2f} {ratio:7.2f}  {verdict}")
    print("(rows with an unchanged plan and no MOVES are omitted; --all prints them)")
    tot = {k: (sum(A[n][k] for n in ok), sum(B[n][k] for n in ok), sum(N[n][k] for n in ok))
           for k in ("cost", "cold_dh", "hot_dh", "dhw_dh", "kwh", "cpu_s")}
    for k, (va, vb, vn) in tot.items():
        d = vb - va
        floor = {"cpu_s": 0.0}.get(k, 0.05)
        verdict = "MOVES" if abs(d) > max(floor, 0.01 * abs(va), 2 * abs(vn - va)) else "same"
        print(f"RESULT total {k}: a={va:.3f} b={vb:.3f} delta={d:+.3f} ({100 * d / max(abs(va), 1e-9):+.2f}%) "
              f"null={vn - va:+.3f} {verdict}")
    print(f"RESULT null rows={len(ok)} plans_differ={null_plans_diff} max_spread cost={spread['cost']:.4g} "
          f"cold_dh={spread['cold_dh']:.4g} hot_dh={spread['hot_dh']:.4g} dhw_dh={spread['dhw_dh']:.4g} "
          f"cpu_row_max={100 * spread['cpu']:.0f}% cpu_row_p90={100 * cpu_p90:.0f}%")
    print(f"RESULT ab rows={len(names)} plans_differ={plans_diff} " +
          " ".join(f"moves_{k}={len(v)}" for k, v in moved.items()) +
          (f" unmatched_rows={len(missing)}" if missing else ""))
    plan_moves = sorted(set().union(*(moved[k] for k, _ in METRICS)))
    print(f"RESULT verdict cost/comfort: {'MOVES ' + ','.join(plan_moves) if plan_moves else 'same'}")
    print(f"RESULT verdict cpu: {'MOVES ' + ','.join(moved['cpu']) if moved['cpu'] else 'same'}")


def rows(a):
    info = _features(a.judge, 1)
    for n, i in info.items():
        print(f"{n:28} serves={','.join(i['serves']) or '-':22} zones={i['zones']} valve={i['valve']} "
              f"tank={i['tank_l']:.0f} store={i['store']:d} two_tank={i['two_tank']:d} coil={i['coil']:d} "
              f"combi={i['combi']:d} layout={i['layout']}")
    print(f"RESULT rows={len(info)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--tree", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--rows")
    r.add_argument("--serves", choices="valve zones wood dhw away".split())
    r.add_argument("--repeat", type=int, default=1)
    r.add_argument("--jobs", type=int, default=4)
    c = sub.add_parser("compare")
    for f in ("--a", "--b", "--null"):
        c.add_argument(f, required=True)
    c.add_argument("--all", action="store_true")
    s = sub.add_parser("rows")
    for p in (r, s):
        p.add_argument("--judge", default=DEFAULT_JUDGE)
    a = ap.parse_args()
    for k in ("tree", "out", "judge"):
        if getattr(a, k, None):
            setattr(a, k, os.path.abspath(getattr(a, k)))
    {"run": run, "compare": compare, "rows": rows}[a.cmd](a)


if __name__ == "__main__":
    main()
