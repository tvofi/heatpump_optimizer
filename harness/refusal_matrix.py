"""Does the rule that admits a shortened plan answer for every install, and does the budgeted input stay inside its band?

usage (from the tree under test): PYTHONPATH=tests/hastub python3 refusal_matrix.py
Builder: the reviewer. Every row of the design's sets (rows, extra, crossed, groups, caps, silent) at 10, 30 and 120 minutes:
work.refusal and work.shortened run as solve_gate.paced runs them. RESULT raised= counts exceptions; above_target= admitted rows
whose raised floor passes the comfort target in a step where the row's own floor did not.
"""
import collections
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "play_shim.py"), encoding="utf-8").read().replace('"__name__": "__main__"', '"__name__": "shimmed"')
g = {}
src = src.replace("exec(compile(open(H", "NS = {'__name__': 'shimmed', '__file__': H}\nexec(compile(open(H").replace('{"__name__": "shimmed", "__file__": H})', "NS)")
exec(compile(src, "play_shim", "exec"), g)
h = g["NS"]
h["load_plant"]()
import warnings
warnings.simplefilter("ignore")
import numpy as np
from heatpump_optimizer import work, optimizer as O, thermal_model as TM
why, raised, above, n = collections.defaultdict(collections.Counter), [], [], 0
for name in ("rows", "extra", "crossed", "groups", "caps", "silent"):
    for kind, row, w in h["rows_of"](name):
        p, cfg, st, px, ot, wi, ra, so = h["problem"](kind, w)
        inp = h["solve_inputs"](initial_state=st, prices=px, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so,
                                start_time=h["START"], **h["given"](p, w, len(px)))
        for minutes in (10.0, 30.0, 120.0):
            n += 1
            try:
                r = work.refusal(p, cfg, inp, minutes)
                why[minutes][r or "admitted"] += 1
                if r:
                    continue
                cut = work.shortened(p, inp, 18750.0, minutes)
                opt = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg)
                hours = (np.arange(len(px)) / 4) % 24
                t0, lo0, hi0, _ = opt._build_comfort_bounds(hours, len(px), inp.limits.min_temp_margins, None)
                t1, lo1, hi1, _ = opt._build_comfort_bounds(hours, len(px), cut.limits.min_temp_margins, None)
                if not (np.isfinite(lo1).all() and (lo1 >= lo0 - 1e-9).all()):
                    raise ValueError("floor not finite or lowered")
                if ((lo1 > t1 + 1e-9) & ~(lo0 > t0 + 1e-9)).any():
                    above.append((name, row, minutes, round(float((lo1 - t1).max()), 2)))
            except Exception as err:  # noqa: BLE001 - counted
                raised.append((name, row, minutes, f"{type(err).__name__}: {err}"[:160]))
for minutes, c in why.items():
    print(f"every {minutes:g} min:", dict(c.most_common()))
for x in raised[:12]:
    print("RAISED", *x)
for x in above[:12]:
    print("ABOVE", *x)
print(f"RESULT asked={n} raised={len(raised)} above_target={len(above)}")
