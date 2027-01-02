"""More evaluations, in every kind of house but the two without tank and zone groups: does any row, or the kind's time, show it?
usage: growth.py <finer|starts> : each descent's tolerance 1000 times finer, or every structural start ranked twice.
The change is made in the solver itself; each row is solved with and without it, the change's own judge_kind_time reads the times."""
import sys
import stress
from heatpump_optimizer import optimizer as opt

combos = stress.sweep_combinations()
by = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in combos}
kinds = {lb: stress.solve_kinds(*b) for lb, b in stress.built_plants([dict(c) for c in combos]).items()}
ON = [False]
if sys.argv[1] == "finer":
    real = opt.minimize

    def changed(*a, **k):
        if ON[0]:
            k["options"] = {n: v / 1000.0 if n in ("ftol", "gtol") else v for n, v in dict(k.get("options") or {}).items()}
        return real(*a, **k)
    opt.minimize = changed
else:
    real = opt.ranked_starts

    def changed(*a, **k):
        got = real(*a, **k)
        return list(got) + list(got) if ON[0] else got
    opt.ranked_starts = changed
houses = {}
for lb, names in kinds.items():
    if names[0] not in ("one zone, no tank", "two zones, no tank"):
        houses.setdefault(names[0], []).append(lb)
for kind, labels in sorted(houses.items()):
    here, base, out, red = {}, {}, [], []
    for lb in labels:
        got = []
        for on in (False, True):
            ON[0] = on
            got.append(stress.build_case(**by[lb]))
        a, b = got
        base[lb], here[lb] = {"solve_cpu_ms": a["solve_cpu_ms"]}, b["solve_cpu_ms"]
        e, s = b["solver_evals"] / a["solver_evals"], b["solver_simulate_steps"] / a["solver_simulate_steps"]
        same = stress.same_basin(float(b["result"].objective_value), float(a["result"].objective_value))
        if same and max(e, s) > stress.SCENARIO_WORK_FACTOR:
            red.append("count " + lb)
        out.append(f"{lb}{'*' if by[lb].get('work_budget') else ''} {a['solver_evals']} -> {b['solver_evals']} {e:.2f}x{'' if same else ' other plan'}")
    times, _, _ = stress.judge_kind_time(here, base, {lb: (kind,) for lb in labels}, lambda labels: (None, ""))
    if stress.solve_cpu_over_verdict(times[kind][0]):
        red.append(f"time {times[kind][0]:.2f}x")
    print(f"{sys.argv[1]} | {kind}: {'FIRES ' + ', '.join(red) if red else 'silent'} (time {times[kind][0]:.2f}x) | " + "; ".join(out), flush=True)
print("DONE", flush=True)
