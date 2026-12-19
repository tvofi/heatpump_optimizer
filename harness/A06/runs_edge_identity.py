"""runs module docstring: on an off-or-at-floor plan start_count equals edge_count. Count random plans where it does not."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
import numpy as np
from custom_components.heatpump_optimizer import runs
rng = np.random.default_rng(0); bad = n = 0
for floor in (0.0, 0.5, 1.0):
    arm = 0
    for _ in range(500):
        fl = runs.floor_kw(floor)
        q = np.where(rng.random(24) < 0.5, 0.0, fl + rng.random(24) * 3 * rng.integers(0, 2, 24))
        run = bool(rng.integers(0, 2)); n += 1
        assert runs.realizable(q, floor)
        miss = abs(runs.start_count(q, floor, run) - runs.edge_count(q, run)) > 1e-9
        bad += miss; arm += miss
    print(f"RESULT mismatches_at_floor_{floor}={arm}")
print(f"RESULT plans={n}")
print(f"RESULT start_count_ne_edge_count={bad}")
