"""claims_arms.py <out.json> [noanchor]: run from a tree's root with PYTHONPATH=tests:tests/hastub. Captures the two claimed golden scenarios.
`noanchor` makes HeatPumpOptimizer._start_anchor hand back the anchor it was given (what the head does), everything else as the tree has it."""
import json, sys
import golden
from heatpump_optimizer import optimizer as o
if "noanchor" in sys.argv:
    assert hasattr(o.HeatPumpOptimizer, "_start_anchor")
    o.HeatPumpOptimizer._start_anchor = lambda self, anchor, *a, **k: anchor
names = ("valve_storage_flat_prices", "valve_storage_small_tank")
spec = next(v for v in vars(golden).values() if isinstance(v, dict) and all(n in v for n in names))
json.dump({n: golden._jsonable(golden.capture(n, spec[n])) for n in names}, open(sys.argv[1], "w"), sort_keys=True)
