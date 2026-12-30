"""scen_seeds.py LABEL FROM TO: one scenario of tests/stress.py with every price moved by up to a thousandth, seed by seed (cwd = tree): objective, breach."""
import sys, json, dataclasses
sys.path[:0] = ['custom_components', 'tests/hastub', 'tests']
import numpy as np, stress as S
from heatpump_optimizer import optimizer as om
real = om.HeatPumpOptimizer.optimize; seed = [0]
def optimize(self, *a, **k):
    i = k["inputs"]; f = i.forecast; pr = np.asarray(f.prices, float); k["inputs"] = dataclasses.replace(i, forecast=dataclasses.replace(f, prices=pr * (1 + 1e-3 * np.random.default_rng(seed[0]).uniform(-1, 1, len(pr))))); return real(self, *a, **k)
om.HeatPumpOptimizer.optimize = optimize
c = dict(next(c for c in S.sweep_combinations() if c["label"] == sys.argv[1])); c.pop("label")
for seed[0] in range(int(sys.argv[2]), int(sys.argv[3])):
    x = S.build_case(**c)["result"]; print(json.dumps([seed[0], round(float(x.objective_value), 3), round(float(x.dhw_breach_cost or 0), 1), round(float(x.predicted_cost), 2)]), flush=True)
