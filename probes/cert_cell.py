#!/usr/bin/env python3
"""The seven hot-water houses of the certificate in tests/optimality.py, one tree against another: what each tree's plan costs and holds.

  python3 cert_cell.py OUT.json              in each tree, from its root (CELL=part of a name picks some; MORE=1 adds nine tanks and rooms to start from)
  python3 cert_cell.py --against BASE HEAD   both, line by line
"""
import json
import os
import sys
from datetime import datetime

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub"]
import numpy as np  # noqa: E402

CELLS = ((False, "winter_narrow", "shoulder"), (False, "summer_negative", "shoulder"), (False, "winter_typical", "winter_cold"), (False, "shoulder", "winter_cold"),
         (True, "winter_typical", "winter_cold"), (True, "winter_moderate", "winter_cold"), (True, "winter_extreme", "winter_cold"))


def solved(two, pp, wp, tank=50.0, room=21.0):
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from profiles import house, prices, solve_inputs, weather, DT, N
    start = datetime(2026, 1, 15)
    p = ThermalParameters.from_config(house(two_zone=two, dhw=True))
    p.dhw_enabled = True
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0))
    pr, (ot, wi, ra, so) = prices(pp, start), weather(wp, start)
    st = ThermalState(room_temperature=room, slab_temperature=22.0, outdoor_temperature=float(ot[0]), upper_floor_temperature=room, lower_floor_temperature=room,
                      buffer_tank_temperature=40.0, dhw_temperature=tank)
    res = o.optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start))
    space, dhw = np.asarray(res.power_schedule, dtype=float), np.asarray(res.dhw_power_schedule, dtype=float)
    walk = o.model.simulate_trajectory_with_dhw(
        st, space, dhw, WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so), step_hours=np.arange(N) * DT % 24, dt_hours=DT)
    rooms = np.minimum(walk[2], walk[3])[1:] if two else np.asarray(walk[0])[1:]
    need = np.asarray(res._dhw_requirement, dtype=float)
    short = np.maximum(need - np.asarray(walk[4])[1:] - 0.05, 0.0)
    return dict(name=f"{'two' if two else 'one'}|{pp}|{wp}|{tank:.0f}|{room:.1f}", objective=float(res.objective_value), breach=float(getattr(res, "_ranked_dhw_breach_cost", 0.0)),
                space_sek=float(np.sum(pr * space) * DT), dhw_sek=float(np.sum(pr * dhw) * DT), space_kwh=float(space.sum() * DT), dhw_kwh=float(dhw.sum() * DT),
                cold=float(np.maximum(20.5 - rooms, 0.0).sum() * DT), mean_room=float(rooms.mean()), coldest=float(rooms.min()), end_room=float(rooms[-1]),
                end_buffer=float(np.asarray(walk[1])[-1]), missed=float(short.sum() * DT), starts=int(np.sum((dhw[1:] > 0) & ~(dhw[:-1] > 0)) + (dhw[0] > 0)))


def main():
    if sys.argv[1] == "--against":
        old, new = (json.load(open(f)) for f in sys.argv[2:4])
        keys = ("objective", "space_sek", "dhw_sek", "space_kwh", "dhw_kwh", "missed", "cold", "mean_room", "coldest", "end_room", "end_buffer", "starts")
        for a, b in zip(old, new, strict=True):
            assert a["name"] == b["name"]
            print(f"{a['name']:44s} " + "; ".join(f"{k} {a[k]:.3f} {b[k] - a[k]:+.3f}" for k in keys))
        d = np.array([[b[k] - a[k] for k in keys] for a, b in zip(old, new)])
        print(f"RESULT houses={len(d)} objective higher in {int(np.sum(d[:, 0] > 0.02))}, lower in {int(np.sum(d[:, 0] < -0.02))}; mean " + "; ".join(f"{k} {v:+.4f}" for k, v in zip(keys, d.mean(axis=0))))
        return
    part, rows = os.environ.get("CELL", ""), []
    more = [(50.0, 21.0)] + ([(tank, room) for tank in (44.0, 47.0, 53.0) for room in (20.5, 21.0, 21.5)] if os.environ.get("MORE") else [])
    for cell in CELLS:
        if part not in f"{'two' if cell[0] else 'one'}|{cell[1]}|{cell[2]}":
            continue
        for tank, room in more:
            rows.append(solved(*cell, tank=tank, room=room))
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
            json.dump(rows, open(sys.argv[1], "w"))


if __name__ == "__main__":
    main()
