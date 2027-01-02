"""The same finer tolerance on the heating days of houses with little water behind a valve: the six hours the sweep had, and the whole day at home."""
import sys
import stress
from heatpump_optimizer import optimizer as opt

by = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in stress.sweep_combinations()}
ON = [False]
real = opt.minimize


def changed(*a, **k):
    if ON[0]:
        k["options"] = {n: v / 1000.0 if n in ("ftol", "gtol") else v for n, v in dict(k.get("options") or {}).items()}
    return real(*a, **k)


opt.minimize = changed
for name, hours in (("1z", 6), ("2z", 6), ("groups", 6), ("1z", 24)):
    spec = {k: v for k, v in by[f"summer/{name}/small-tank"].items() if k not in ("season", "hours")}
    got = []
    for on in (False, True):
        ON[0] = on
        got.append(stress.build_case(season="winter", hours=hours, **spec))
    a, b = got
    same = stress.same_basin(float(b["result"].objective_value), float(a["result"].objective_value))
    print(f"winter {name} 35 l, {hours} h: evaluations {a['solver_evals']} -> {b['solver_evals']} {b['solver_evals'] / a['solver_evals']:.2f}x, time {a['solve_cpu_ms'] / 1000:.2f} -> {b['solve_cpu_ms'] / 1000:.2f} s {b['solve_cpu_ms'] / a['solve_cpu_ms']:.2f}x, same plan {same}, "
          f"objective {a['result'].objective_value:.4f} -> {b['result'].objective_value:.4f}", flush=True)
print("DONE", flush=True)
