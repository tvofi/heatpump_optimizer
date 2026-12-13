import sys, os
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import golden
from heatpump_optimizer import optimizer as om
got = []
real = om.HeatPumpOptimizer.optimize
def wrap(self, *a, **k):
    r = real(self, *a, **k); got.append(r); return r
om.HeatPumpOptimizer.optimize = wrap
spec = golden.SCENARIOS["start_below_band"] if hasattr(golden, "SCENARIOS") else None
if spec is None:
    import inspect; print([n for n in dir(golden) if n.isupper()]); sys.exit(2)
golden.capture("start_below_band", spec)
r = got[-1]
print({k: getattr(r, k) for k in dir(r) if "obj" in k.lower() or "cost" in k.lower() and not callable(getattr(r, k))} if not isinstance(r, dict) else {k: v for k, v in r.items() if "obj" in k or "cost" in k})
