"""A coil's second series of rounds, begun cold: what each length and each choice of cold starts brings and costs.

series.py run TREE COIL_ROWS OUT K/N   every N-th row from K: 40 synthetic coil houses, then the coil rows; a row no coil descent reaches is solved once
series.py show OUT_DIR
Variants: off; r0, r3, r6 = one cold solve and 0, 3, 6 warm ones after it, from every cold start; b1, b2 = r0 from the one or two cold starts that score lowest
"""
import glob
import json
import os
import random
import sys
import time

VARIANTS = {"off": (None, 0), "r0": (0, 0), "r3": (3, 0), "r6": (6, 0), "b1": (0, 1), "b2": (0, 2), "b1r3": (3, 1), "b1r6": (6, 1)}
VARIANTS = {k: VARIANTS[k] for k in os.environ.get("VARIANTS", "off,r0,r3,r6,b1,b2").split(",")}
if sys.argv[1] == "show":
    rows = [json.loads(line) for path in glob.glob(os.path.join(sys.argv[2], "series.*.jsonl")) for line in open(path)]
    by = {}
    for d in rows:
        by.setdefault(d["row"], {})[d["variant"]] = d
    reached = {k: v for k, v in by.items() if v["off"]["descents"]}
    print("rows", len(by), "that reach a coil descent", len(reached), "incomplete", [k for k, v in reached.items() if len(v) < len(VARIANTS)])
    for k in sorted(reached):
        o = reached[k]["off"]
        print(f"{k}: off {o['total']:.2f} evals {o['evals']} descents {o['descents']} | " + " | ".join(
            f"{n} {v['total'] - o['total']:+.2f} evals {v['evals'] / max(1, o['evals']):.2f}x" for n, v in reached[k].items() if n != "off"))
    for group in ("synthetic", "coil"):
        some = [v for k, v in reached.items() if k.startswith(group) and len(v) == len(VARIANTS)]
        for n in VARIANTS:
            if not some:
                break
            gains = [v[n]["total"] - v["off"]["total"] for v in some]
            ev, eo = sum(v[n]["evals"] for v in some), sum(v["off"]["evals"] for v in some)
            print(f"{group} {n}: rows {len(some)}, lower by over 0.01 in {sum(g < -0.01 for g in gains)}, higher in {sum(g > 0.01 for g in gains)}, sum {sum(gains):.2f}, best {min(gains):.2f}, "
                  f"worst {max(gains):.2f}, evaluations {ev / eo:.2f}x, dearest row {max(v[n]['evals'] / max(1, v['off']['evals']) for v in some):.2f}x, cpu {sum(v[n]['cpu'] for v in some) / sum(v['off']['cpu'] for v in some):.2f}x")
    sys.exit()

MODE, TREE, ROWS, OUT, PART = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4]), sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["solve.py", "series", TREE, ROWS, OUT]
src = open(os.path.join(HERE, "solve.py")).read()
exec(compile(src[: src.index('if what == "run":')], "solve.py", "exec"))
from golden import make, START as G_START, SCENARIOS  # noqa: E402  (the tree is on the path only now)

inside, few = [], [0]
real_descent, real_plans = O._self_priced_descent, O._relaxed_plans


def descent(*a, **k):
    calls.append(1)
    inside.append(1)
    try:
        return real_descent(*a, **k)
    finally:
        inside.pop()


def plans(opt, rescope, scope, headroom, starts, dhw_plan, *a, **k):
    """Inside a coil's descent only a cold solve has more than one start of its own."""
    if inside and few[0] and len(starts) > 2:
        starts = sorted(starts, key=lambda x: float(scope[1](np.clip(x, 0.0, headroom), dhw_plan)))[: few[0]]
    return real_plans(opt, rescope, scope, headroom, starts, dhw_plan, *a, **k)


O._self_priced_descent, O._relaxed_plans, calls = descent, plans, []


def synthetic():
    rng = random.Random(7)
    for i in range(40):
        r = rng.uniform(19, 22)
        sc = dict(SCENARIOS["wood_coil"])
        state = dict(room_temperature=r, upper_floor_temperature=r, lower_floor_temperature=r + .5, slab_temperature=r + 1, dhw_temperature=rng.uniform(40, 52),
                     buffer_tank_temperature=rng.uniform(24, 45), wood_tank_temperature=rng.uniform(30, 60)) if i else {}
        sc["state_overrides"] = {**sc["state_overrides"], **state}

        def solve(sc=sc):
            b = make(**sc, opt_overrides={"clamp_planned_levels": True, "cycling_cost": 1.0})
            o = b["optimizer"]
            return o, o.optimize(inputs=solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
                                                     solar_radiation=b["solar"], start_time=G_START))
        yield f"synthetic {i:02d}", solve


def coil():
    for kind, name, w in json.load(open(ROWS)):
        def solve(kind=kind, w=w):
            params, cfg, state, px, ot, wi, ra, so = problem(kind, w)
            o = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
            return o, o.optimize(inputs=solve_inputs(initial_state=state, prices=px, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=START))
        yield f"coil {name}", solve


k, n = map(int, PART.split("/"))
with open(OUT, "w") as f:
    for name, solve in [*synthetic(), *coil()][k::n]:
        for variant, (O._COLD_SERIES_ROUNDS, few[0]) in VARIANTS.items():
            calls.clear()
            t = time.process_time()
            o, r = solve()
            f.write(json.dumps(dict(row=name, variant=variant, total=float(r.objective_value + r.dhw_breach_cost), evals=int(o._evaluations), descents=len(calls),
                                    cpu=time.process_time() - t)) + "\n")
            f.flush()
            if not calls:
                break
