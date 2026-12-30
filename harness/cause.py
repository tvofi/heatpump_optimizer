"""cause.py <out.json> [noanchor]: capture valve_storage_low_target from a tree's root; `noanchor` hands _start_anchor's input back, as the head does."""
import json, sys
import golden
from heatpump_optimizer import optimizer as o
if "noanchor" in sys.argv:
    assert hasattr(o.HeatPumpOptimizer, "_start_anchor")
    o.HeatPumpOptimizer._start_anchor = lambda self, anchor, *a, **k: anchor
n = "valve_storage_low_target"
spec = next(v for v in vars(golden).values() if isinstance(v, dict) and n in v)
json.dump(golden._jsonable(golden.capture(n, spec[n])), open(sys.argv[1], "w"), sort_keys=True)
