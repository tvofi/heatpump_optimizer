#!/usr/bin/env python3
"""Log-slopes of the COP law the plan record quotes (seat D6-s7, part 2).

Metric: number of charge-water temperatures for which the plan's '-0.01429/K at 0 C, -0.04667/K at 20 C' holds,
        of the three tried (45, 55, 70 C); the sentence says 'any ratio'.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s7/cop_slopes.py   (from the tree to measure)
Expected: base slope 0.03030 at 0 C and 0 above 27 C; matching_flows=1 of 3, exact.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; same figures at f7b58811cf, where the sentence was written.
Hooks: thermal_model.py:ThermalModel.compute_cop.   Perturbation: --flows 70,70,70 -> matching_flows=3.
"""
import math, sys
sys.path[:0] = ["custom_components"]
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
base, hot = ThermalModel(P()), ThermalModel(P(cop_flow_carnot=True))
d = lambda f, t, h=1e-4: (math.log(f(t + h)) - math.log(f(t - h))) / (2 * h)
flows = [float(x) for x in (sys.argv[sys.argv.index("--flows") + 1] if "--flows" in sys.argv else "45,55,70").split(",")]
print(f"RESULT base_slope_0C={d(base.compute_cop, 0):.5f} 1/K\nRESULT base_slope_27.1C={d(base.compute_cop, 27.1):.5f} 1/K")
n = 0
for fl in flows:
    r = lambda t: hot.compute_cop(t, flow_temp=fl) / base.compute_cop(t)
    a, b = d(r, 0), d(r, 20)
    hit = abs(a + 0.01429) < 5e-5
    n += hit
    print(f"flow {fl:g} C: {a:.5f}/K at 0 C, {b:.5f}/K at 20 C {'as stated' if hit else 'not as stated'}")
print(f"RESULT matching_flows={n} flows\nRESULT flows={len(flows)} flows\nRESULT thread_factor=1.00")
