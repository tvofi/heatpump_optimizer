"""Heat-loss scale and gains at day 45, gains learning on or off, by the house's true gain (0.3 kW is the model's)."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness  # noqa
import numpy as np
from learnloop import run
on, g = sys.argv[1] == "on", float(sys.argv[2])
h, l = run(days=45, plant_error=1.25, true_gains=g, swing=10.0, seed=7, gains_learning=on)
print(f"RESULT learning={sys.argv[1]} true_gain={g} scale_err={(h['scale'][-1]/1.25-1)*100:+.2f} pct gains_err={h['gains_mean'][-1]-g:+.3f} kW samples={h['samples'][-1]}")
