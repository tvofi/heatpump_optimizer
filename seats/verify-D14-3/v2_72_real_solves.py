"""V2+V3 for D14-s2-72. Real solves over every golden SCENARIO: does a rejected re-plan leave a requirement/availability that differs in VALUE, and does restoring it change the plan?
Run from the worktree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D14-3/v2_72_real_solves.py <shard> <nshards> [--stress]
Metric: _co_optimize calls handing back the incumbent with a state not value-equal to the entry state; scenarios whose captured payload differs with the restore in place."""
import logging, sys, time
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / "custom_components"), str(Path.cwd() / "tests")]
import numpy as np, golden
from heatpump_optimizer import optimizer as O
sh, n = int(sys.argv[1]), int(sys.argv[2])
class H(logging.Handler):
    c = 0
    def emit(self, r): H.c += "co-optimization pass skipped" in str(r.msg)
O._LOGGER.addHandler(H()); O._LOGGER.setLevel(logging.DEBUG); O._LOGGER.propagate = False
orig = O.HeatPumpOptimizer._co_optimize; FIX = False; S = {}
def same(a, b):
    if a is b: return True
    if a is None or b is None: return False
    return np.array_equal(a, b) and np.array_equal(getattr(a, "owed", 0), getattr(b, "owed", 0))
def wrap(self, *a, **k):
    av, rq = self._space_avail, self._dhw_requirement
    out = orig(self, *a, **k); S["calls"] = S.get("calls", 0) + 1
    if out[1] is k["dhw_power"]:
        S["incumbent"] = S.get("incumbent", 0) + 1
        if self._dhw_requirement is not rq or self._space_avail is not av: S["stale_object"] = S.get("stale_object", 0) + 1
        if not (same(self._dhw_requirement, rq) and same(self._space_avail, av)):
            S["stale_value"] = S.get("stale_value", 0) + 1
            if rq is not None: S["max_dK"] = max(S.get("max_dK", 0.0), float(np.max(np.abs(np.asarray(self._dhw_requirement) - np.asarray(rq)))))
        if FIX: self._space_avail, self._dhw_requirement = av, rq
    return out
O.HeatPumpOptimizer._co_optimize = wrap
TOT = {}
if "--stress" in sys.argv:  # a legionella cycle due (its step is the one requirement term that reads the space plan) and PV surplus, over prices x weather
    golden.SCENARIOS = {f"st_{p}_{w}_{hs}_{r}": dict(price_profile=p, weather_profile=w, state_overrides=dict(dhw_hours_since_legionella=float(hs), room_temperature=r))
        for p in ("winter_typical", "winter_extreme", "shoulder", "summer_typical") for w in ("winter_cold", "shoulder") for hs in (120, 200) for r in (19.5, 21.0)}
    golden.PV_SCENARIOS = set(golden.SCENARIOS)
for i, (name, spec) in enumerate(golden.SCENARIOS.items()):
    if i % n != sh: continue
    S.clear(); H.c = 0; FIX = False; t = time.time(); p = golden.capture(name, spec); s = dict(S); ex = H.c
    diff = None
    if s.get("stale_object"):
        FIX = True; q = golden.capture(name, spec); FIX = False
        diff = [x for x in p if "time" not in x.lower().replace("temp", "") and p[x] != q.get(x)] + ([] if p.keys() == q.keys() else ["keys"])
    print("SCEN", name, s, "exceptions", ex, "diff_with_fix", diff, f"{time.time()-t:.1f}s", flush=True)
    for x in s: TOT[x] = max(TOT.get(x, 0), s[x]) if x == "max_dK" else TOT.get(x, 0) + s[x]
    TOT["exceptions"] = TOT.get("exceptions", 0) + ex; TOT["scen"] = TOT.get("scen", 0) + 1; TOT["plans_changed"] = TOT.get("plans_changed", 0) + bool(diff)
print("RESULT", TOT)
