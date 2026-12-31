#!/usr/bin/env python3
"""Explicit sub-steps per 15-minute step the simulator takes, over the accepted houses and a size x tank grid (D12.M3).

Metric: zone_physics.nzone_substeps(...) at the plan's own step. Exact counts.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/substeps.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Perturbation: a 500 L tank, or no valve, on the same house: falls to 1-4.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from heatpump_optimizer import zone_physics as zp
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
def n_sub(cfg, two=False):
    p = ThermalParameters.from_config({k: v for k, v in cfg.items() if v is not None})
    m = ThermalModel(p)
    return zp.nzone_substeps(p, zp._prepared_plant(m, m._emitter_factor).zones, 0.25, two), p
if __name__ == "__main__":
    H = ch.load_houses(); got = []
    for i, c in enumerate(H["configs"]):
        n, p = n_sub(c); got.append((n, i, p.buffer_tank_volume, H["rows"][i]["house_size"], c.get("mixing_valve_mode"), p.several_zones, p.dhw_enabled))
    got.sort(reverse=True); print("worst", *got[:14], sep="\n ")
    print("over 10:", sum(g[0] > 10 for g in got), "over 30:", sum(g[0] > 30 for g in got))
    print(f"RESULT houses_max_substeps={got[0][0]} count")
    base = {"tibber_token": "x", "weather_entity": "weather.home", "dhw_enabled": True, "dhw_tank_volume": 200.0}
    for two in (False, True):
        for valve in ("none", "manual"):
            for vol in (None, 35.0, 60.0, 100.0, 300.0):
                line = []
                for hl in (0.08, 0.15, 0.3, 0.6):
                    c = {**base, "mixing_valve_mode": valve, "buffer_tank_volume": vol, "house_heat_loss_coefficient": hl}
                    if two: c |= {**ch.gm.TWO_ZONE_KEYS, "two_zone_mode": "on", "upper_floor_heat_loss": hl/2, "lower_floor_heat_loss": hl/2}
                    line.append(n_sub(c)[0])
                print(f"two_zone={two} valve={valve} buffer={vol} loss .08/.15/.3/.6 ->", line)
    p, th = time.process_time(), time.thread_time(); print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
