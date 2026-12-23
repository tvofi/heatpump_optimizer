"""start_trim.py <tree> <variant> [label ...]: solver work and shipped plan of the start-trim variants, one JSON row per scenario.

<tree> is a checkout of a585cd63b7 (or of main with variant `main`). The meter is tests/stress.py's own SolverWork.
"""
import json, os, sys, time
tree, variant, labels = sys.argv[1], sys.argv[2], sys.argv[3:]
for d in ("tests", "tests/hastub", "custom_components"):
    sys.path.insert(0, os.path.join(tree, d))
os.chdir(tree)
import numpy as np  # noqa: E402
import stress  # noqa: E402
import variants  # noqa: E402

om = stress.optimizer_module
SIX = ["light_new/shoulder", "summer/1z/dhw", "summer/2z/dhw", "summer/2z/dhw/pin-off",
       "summer_negative/1z/dhw", "summer_negative/2z/dhw"]
CONTROLS = ["winter/1z/dhw", "winter/1z/space"]
specs = {c["label"]: c for c in stress.sweep_combinations()}
# ceiling in reach of the shipped plan: a cool heating flow under a cold week
BIND = []
for season in ("winter", "summer_negative"):
    for z in (False, True):
        for f in (28.0, 32.0, 36.0):
            BIND.append(f"bind/{season}/{'2z' if z else '1z'}/{f:.0f}")
            specs[BIND[-1]] = dict(season=season, two_zone=z, dhw=False, config={"flow_heat_c": f}, label=BIND[-1])
SWEEP = [c["label"] for c in stress.sweep_combinations()]
labels = [x for l in labels for x in (BIND if l == "bind" else SWEEP[int(l[6:])::3] if l.startswith("sweep:") else [l])]
runs = []
real = om._scoped_minimize


def traced(fun, x0, *a, **k):
    r = real(fun, x0, *a, **k)
    runs.append([round(float(np.sum(x0)) / 4, 2), int(r.nfev), int(r.nit), round(float(r.fun), 6), round(float(np.sum(r.x)) / 4, 2)])
    return r


stress.SolverWork._wrapped = staticmethod(traced)
variants.install(variant, om, stress)
for lab in labels or SIX + CONTROLS:
    spec = dict(specs[lab]); spec.pop("label")
    runs.clear(); variants.reset()
    t = time.process_time()
    c = stress.build_case(**spec)
    r = c["result"]
    print(json.dumps(dict(
        label=lab, variant=variant, steps=c["solver_simulate_steps"], evals=c["solver_evals"], calls=c["solver_calls"],
        cpu=round(time.process_time() - t, 2), objective=float(r.objective_value),
        space=[float(v) for v in r.power_schedule],
        dhw=[float(v) for v in r.dhw_power_schedule],
        note=variants.report(), runs=list(runs), slab=float(np.max(r.slab_temp_trajectory)) if hasattr(r, "slab_temp_trajectory") else sorted(vars(r)))), flush=True)
