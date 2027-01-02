"""What draw_range.fold keeps of an interval whose ask was copied from the draw, and of the same interval as the plan's own ask."""
import sys
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
from profiles import house
from heatpump_optimizer import draw_range as d
from heatpump_optimizer.thermal_model import ThermalParameters
p = ThermalParameters.from_config(house())
for copied in (False, True):
    dr = d.DrawRange()
    for i in range(60):
        kw = 3.2 + 0.05 * (i % 3)
        d.fold(dr, kw, (kw, 0.0), p, frozen=False, distorted=False, defrost=False, command=None, ceiling_frozen=False,
               span=d.Span(1e9 + 900 * i, 1e9 + 900 * (i + 1), False, False, True, copied))
    print("copied" if copied else "own ask", "samples", len(dr.samples), "floor", dr.floor_kw, "idle", len(dr.idle), {k: v for k, v in dr.summary().items() if v not in (None, 0, [], {})})
