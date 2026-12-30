"""houses.py <checkout> <shard> <of>: the curated houses through the real coordinator; digest of every plan of the first two solves."""
import hashlib, sys
root, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.path[:0] = [root + "/tests", root + "/tests/hastub", root + "/custom_components"]
import numpy as np
import setup_outcomes as so
from heatpump_optimizer import optimizer as om
class Enough(BaseException): pass
def walk(x):
    if isinstance(x, dict) and "id" in x: yield x
    elif isinstance(x, (dict, list, tuple)):
        for y in (x.values() if isinstance(x, dict) else x): yield from walk(y)
real = om.HeatPumpOptimizer.optimize; got = []
def opt(self, *a, **kw):
    r = real(self, *a, **kw); p = self.model.params if hasattr(self, "model") else None
    b = np.asarray(r.power_schedule, float).tobytes() + np.asarray(r.dhw_power_schedule if r.dhw_power_schedule is not None else [], float).tobytes() + repr(float(r.predicted_cost)).encode() + np.asarray(r.room_temp_trajectory, float).tobytes()
    got.append((hashlib.sha256(b).hexdigest()[:14], round(float(np.sum(r.power_schedule)) / 4, 3), getattr(p, "valve_curve_shift_k", None)))
    if len(got) >= 2: raise Enough
    return r
om.HeatPumpOptimizer.optimize = opt
hs = sorted({h["id"]: h for h in walk(so.load_curated_fixtures()) if "config" in h}.items())
for i, (hid, h) in enumerate(hs):
    if i % n != k: continue
    got.clear(); c = h["config"]; err = ""
    try: so.run_curated_house(dict(h), do_twin=False)
    except Enough: pass
    except Exception as e: err = f"{type(e).__name__} {e}"[:120]
    print(f"{hid} | zones {'2' if str(c.get('two_zone_mode')) in ('on','True') else '1'} tank {c.get('buffer_tank_volume')} valve {c.get('mixing_valve_mode')} wood {bool([x for x in c if x.startswith('wood') and c[x]])} hybrid {bool(c.get('hybrid_source_enabled'))} combi {bool(c.get('dhw_combi_tank_enabled'))} | {got} {err}", flush=True)
