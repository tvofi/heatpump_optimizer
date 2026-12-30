"""P09 under a part-load derate, one house per process. argv: worktree. Prints plan hash, objective, booked breach, walk's breach."""
import sys, os, hashlib, json, subprocess
from concurrent.futures import ThreadPoolExecutor
H = {  # house: (scenario, params)
 "one zone tank": ("extreme_prices", {}), "null no derate": ("extreme_prices", {"cop_partload_derate": 0.0}),
 "smart valve": ("extreme_prices", {"buffer_tank_volume": 300.0, "mixing_valve_mode": "smart_write"}),
 "no valve buffer": ("extreme_prices", {"buffer_tank_volume": 300.0, "mixing_valve_mode": "none"}),
 "combi store": ("extreme_prices", {"dhw_tank_type": "combi", "buffer_tank_volume": 500.0}),
 "small tank big draw": ("extreme_prices", {"dhw_tank_volume": 100.0, "dhw_daily_consumption": 400.0}),
 "two zones": ("extreme_prices", {"two_zone_mode": True}), "no hot water": ("extreme_prices", {"dhw_enabled": False}),
}
def child(wt, house):
    os.chdir(wt); sys.path[:0] = [wt + "/tests", wt + "/tests/hastub", wt + "/custom_components"]
    import numpy as np, golden
    from unittest import mock
    from heatpump_optimizer import optimizer as om, dhw_planner as dp
    sc, extra = H[house]; cfg = dict(golden.SCENARIOS[sc])
    from heatpump_optimizer.thermal_model import ThermalParameters
    miss = [k for k in extra if not hasattr(ThermalParameters(), k)]
    cfg["param_overrides"] = {**(cfg.get("param_overrides") or {}), "cop_partload_derate": 0.3, **{k: v for k, v in extra.items() if k not in miss}}
    kept = []; real = om.HeatPumpOptimizer.optimize
    def cap(self, *a, **k):
        r = real(self, *a, **k); kept.append((self, r)); return r
    with mock.patch.object(om.HeatPumpOptimizer, "optimize", cap):
        try: golden.capture(sc, cfg)
        except SystemExit: pass
    o, r = kept[-1]
    req = getattr(o, "_dhw_requirement", None)
    walk = dp.hot_water_breach_cost(req, r.dhw_temp_trajectory, r.prices) * o.config.price_weight if req is not None and r.dhw_temp_trajectory else 0.0
    h = hashlib.sha256(np.round(np.r_[np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [], float)], 7).tobytes()).hexdigest()[:10]
    print("@@" + json.dumps(dict(plan=h, obj=round(float(r.objective_value), 5), booked=round(float(r.dhw_breach_cost), 3), walk=round(walk, 3), floor=r.predictive_info.get("dhw_floor_breach_c"), causes=r.predictive_info.get("dhw_floor_breach_causes"), status=r.status, missing=miss)))
if len(sys.argv) > 2: child(sys.argv[1], sys.argv[2]); sys.exit()
def go(h):
    p = subprocess.run([sys.executable, __file__, sys.argv[1], h], capture_output=True, text=True)
    return h, next((l[2:] for l in p.stdout.splitlines() if l.startswith("@@")), "ERR " + p.stderr[-300:])
with ThreadPoolExecutor(3) as ex:
    for h, l in ex.map(go, H): print(f"{h:22s} {l}", flush=True)
