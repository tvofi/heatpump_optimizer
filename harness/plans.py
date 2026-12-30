"""plans.py <tree> <shard k> <n shards> <outfile> [ids,comma] ; configs: cfg_base.json + hand.json beside this file."""
import sys, os, json, time, hashlib, traceback
from dataclasses import replace
from datetime import datetime
H = os.path.dirname(os.path.abspath(__file__))
tree, k, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4])
os.chdir(tree); sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from harness import FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import const
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

HOURS, STEP = int(os.environ.get("HOURS", "24")), 30
START = datetime(2026, 1, 15, 0, 0)
ARRS = ("power_schedule", "dhw_power_schedule", "room_temp_trajectory", "slab_temp_trajectory", "upper_temp_trajectory",
        "lower_temp_trajectory", "upper_slab_temp_trajectory", "dhw_temp_trajectory", "buffer_temp_trajectory",
        "wood_temp_trajectory", "valve_target_schedule", "displace_schedule")

def plan(cfg, warm=False):
    merged = dict(FakeEntry(data=cfg).data)
    params = ThermalParameters.from_config(merged)
    oc = replace(OptimizationConfig.from_mapping(merged), horizon_hours=HOURS, time_step_minutes=STEP)
    opt = HeatPumpOptimizer(ThermalModel(params), oc)
    m = HOURS * 60 // STEP
    h = np.arange(m) * STEP / 60.0
    price = 1.2 + 0.6 * np.sin((h - 9) / 24 * 2 * np.pi) + 0.45 * np.sin(h / 5 * 2 * np.pi) + 0.9 * ((h >= 17) & (h < 20))
    outdoor = (18.0 if warm else -2.0) + 3.0 * np.sin((h - 9) / 24 * 2 * np.pi)
    solar = np.clip(120 * np.sin((h - 8.5) / 7.0 * np.pi), 0, None) * ((h >= 8.5) & (h <= 15.5))
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
                      dhw_temperature=50.0, dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0,
                      lower_floor_temperature=21.0, buffer_tank_temperature=40.0,
                      wood_tank_temperature=45.0 if params.wood_tank_configured else None)
    t = time.perf_counter()
    res = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor,
                       wind_speeds=np.full(m, 3.0), precipitation=np.zeros(m), solar_radiation=solar, start_time=START))
    return params, res, time.perf_counter() - t

def axes(cfg, p):
    g = len(p.zone_groups or ())
    return {"hot_water": "on" if p.dhw_enabled else "off", "valve": p.mixing_valve_mode,
            "emitter": f"{cfg.get(const.CONF_UPPER_EMITTER, '-')}/{cfg.get(const.CONF_LOWER_EMITTER, '-')}",
            "zones": f"groups{g}" if cfg.get("zone_groups") else ("two" if p.two_zone_enabled else "one"),
            "wood_tank": bool(p.wood_tank_configured), "layout": p.topology_layout,
            "dhw_vol": p.dhw_tank_volume, "buffer_vol": p.buffer_tank_volume}

if __name__ == "__main__":
    rows = [r for r in json.load(open(f"{H}/cfg_base.json")) if not r["combi"]] + json.load(open(f"{H}/hand.json"))
    if len(sys.argv) > 5:
        ids = sys.argv[5].split(",")
        rows = [r for r in rows if str(r["i"]) in ids]
    with open(out, "w") as f:
        for r in rows[k::n]:
            rec = {"id": str(r["i"]), "hours": HOURS}
            try:
                p, res, secs = plan(r["cfg"], r.get("warm", False))
                arrs = {a: [float(x) for x in (getattr(res, a, None) or [])] for a in ARRS}
                for z, v in (getattr(res, "zone_temps", None) or {}).items():
                    arrs[f"zone:{z}"] = [float(x) for x in v]
                sha = {a: hashlib.sha256(np.asarray(v, dtype="<f8").tobytes()).hexdigest() for a, v in arrs.items()}
                rec.update(axes=axes(r["cfg"], p), sha=sha, arrays=arrs, cost=float(res.predicted_cost),
                           status=str(res.status), secs=round(secs, 3))
            except Exception:
                rec["error"] = traceback.format_exc().strip().splitlines()[-1]
            f.write(json.dumps(rec) + "\n"); f.flush()
            print(rec["id"], rec.get("secs"), rec.get("status"), rec.get("error", ""), flush=True)
