"""How often does the last bit of a price turn a rule of the guard red? One unit in the last place of every price, n draws, the same tree on both sides.
usage: ulp.py <n> <row> [<row> ...]
Per draw: the row's counts on the same plan against SCENARIO_WORK_FACTOR (no second look softens a count), and, for a row with a quick solve, that
solve's CPU (median of three, as the guard's second look takes it) against SWEEP_SOLVE_CPU_FACTOR, which is the whole time of that kind."""
import inspect
import json
import statistics as st
import sys
import numpy as np
import stress
import pop as S

by = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in stress.sweep_combinations()}
real_inputs = stress.solve_inputs
E = [0]


def inputs(**k):
    p = np.asarray(k["prices"], dtype=float)
    for _ in range(abs(E[0])):
        p = np.nextafter(p, np.inf if E[0] > 0 else -np.inf)
    k["prices"] = p
    return real_inputs(**k)


inputs.__signature__ = inspect.signature(real_inputs)
stress.solve_inputs = inputs


def one(lb):
    run = stress.build_case(**by[lb])
    out = {"whole": (run["solver_evals"], run["solver_simulate_steps"], float(run["result"].objective_value), run["solve_cpu_ms"])}
    if lb in S.quick:
        again = [stress.solve_again(stress, run, quick=True) for _ in range(3)]
        out["quick"] = (again[0]["solver_evals"], again[0]["solver_simulate_steps"], float(again[0]["result"].objective_value), st.median(a["solve_cpu_ms"] for a in again))
    return out


n = int(sys.argv[1])
for lb in sys.argv[2:]:
    E[0] = 0
    base = one(lb)
    E[0] = 0
    null = one(lb)
    draws = {k: [] for k in base}
    for m in range(1, n // 2 + 1):
        for s in (1, -1):
            E[0] = s * m
            for k, (ev, si, ob, ms) in one(lb).items():
                b = base[k]
                draws[k].append((ev / b[0], si / b[1], ms / b[3], bool(stress.same_basin(ob, b[2]))))
    for k, got in draws.items():
        b = base[k]
        counts = sum(1 for g in got if g[3] and max(g[0], g[1]) > stress.SCENARIO_WORK_FACTOR)
        slow = sum(1 for g in got if g[2] > stress.SWEEP_SOLVE_CPU_FACTOR)
        ev, ms = sorted(round(g[0], 2) for g in got), sorted(round(g[2], 2) for g in got)
        print(f"{lb} {k}: {b[0]} evaluations {b[3]:.0f} ms, null {null[k][0]} {null[k][3] / b[3]:.2f}x; {len(got)} draws, same plan {sum(g[3] for g in got)}; "
              f"over {stress.SCENARIO_WORK_FACTOR} on the same plan {counts}; time over {stress.SWEEP_SOLVE_CPU_FACTOR:.3f} {slow}", flush=True)
        print("   evaluations", ev, flush=True)
        print("   time       ", ms, flush=True)
        print("   JSON " + json.dumps([lb, k, b[0], round(b[3], 1), [[round(x, 3) if not isinstance(x, bool) else x for x in g] for g in got]]), flush=True)
print("DONE", flush=True)
