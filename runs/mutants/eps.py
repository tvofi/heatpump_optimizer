import os, numpy as np, profiles
o = profiles.solve_inputs
def f(**k): k["prices"] = np.asarray(k["prices"], dtype=float) * (1. + float(os.environ["EPS"])); return o(**k)
profiles.solve_inputs = f
