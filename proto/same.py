"""same.py OUT ARM [NAMES]: golden scenarios solved on this tree; ARM one switches an unchanged tree onto the zone engine. Prints CPU seconds; OUT holds the plans."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import json, sys, time
import golden
from heatpump_optimizer import thermal_model as TM
out, name, *names = sys.argv[1:]
if name != "tree":
    from engines import arm
    init = TM.ThermalModel.__init__
    TM.ThermalModel.__init__ = lambda self, params, *a, **k: init(self, arm(params, name), *a, **k)
got = {}
for n in names or sorted(golden.SCENARIOS):
    t = time.process_time()
    try: got[n] = golden.capture(n, golden.SCENARIOS[n])
    except Exception as e: got[n] = f"{type(e).__name__}: {e}"[:200]
    print(n, round(time.process_time() - t, 2), got[n] if isinstance(got[n], str) else "", flush=True)
json.dump(got, open(out, "w"), default=str)
