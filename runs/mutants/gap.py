import os, numpy as np, profiles
from heatpump_optimizer import const
o = profiles.solve_inputs; E = float(os.environ["EPS"])
def f(**k): k["outdoor_temps"] = np.asarray(k["outdoor_temps"], dtype=float) + E; return o(**k)
profiles.solve_inputs = f
