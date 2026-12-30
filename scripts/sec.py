"""sec.py <label> <test file> <first draw> <last draw> [house]: the whole why-now section of <test file> in the tree of the current
directory, every solve's prices and room moved by one draw (as m.py; draw 0 unmoved). One JSON line per draw: the checks that failed."""
import json, re, sys, time
import numpy as np
import scipy.linalg  # noqa: F401
import threadpoolctl
import harness
from heatpump_optimizer import dhw_charges as _br_charges, thermal_model as _br_tm
import heatpump_optimizer.optimizer as O
label, path, lo, hi = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
src = open(path).read(); a = src.index('R.section("R12-OUTSIDE-REPORT-LEARN-WHY'); b = src.index('R.section("R12-NZONE-CARD-DOCS')
line = src[:a].count("\n"); code = compile("\n" * line + src[a:b], "section", "exec")
real = O.HeatPumpOptimizer.optimize
kern = sorted({x["architecture"] for x in threadpoolctl.threadpool_info() if x.get("internal_api") == "openblas"})
for draw in range(lo, hi + 1):
    eps = np.random.default_rng(1000 + draw).uniform(-1, 1, 97) if draw else np.zeros(97)

    def moved(self, *, inputs, _eps=eps):
        from dataclasses import replace
        if not draw:
            return real(self, inputs=inputs)
        f, st = inputs.forecast, inputs.state
        n = len(f.prices); d = 0.01 * float(_eps[96])
        st = replace(st, room_temperature=st.room_temperature + d, upper_floor_temperature=st.upper_floor_temperature + d,
                     lower_floor_temperature=st.lower_floor_temperature + d)
        out = real(self, inputs=replace(inputs, state=st, forecast=replace(f, prices=np.asarray(f.prices) * (1 + 1e-6 * _eps[:n]))))
        out.prices = [float(round(p, 3)) for p in out.prices]  # the check reads the unmoved price
        return out

    O.HeatPumpOptimizer.optimize = moved
    got = []

    class R:
        section = staticmethod(lambda *a: None)
        check = staticmethod(lambda name, ok, detail="": got.append((name[:90], bool(ok), str(detail)[:400])))
    t = time.time(); err = None; ns = {"R": R, "_br_charges": _br_charges, "_br_tm": _br_tm, "__name__": "sec"}
    try:
        exec(code, ns)
    except Exception as e:  # a check that cannot read its house raises: that is a red script
        err = f"{type(e).__name__}: {e} after {len(got)} checks"
    pick = {}
    for k in ("_why_far", "_why_cheap", "_why_cold", "_why_under"):
        if k in ns:
            r = ns[k]; pick[k] = [round(float(r.power_schedule[0]), 4), round(float(r.objective_value), 4)]
    print(json.dumps(dict(run=label, kern=kern, draw=draw, checks=len(got), red=[g for g in got if not g[1]], err=err, plans=pick, s=round(time.time() - t, 1))), flush=True)
