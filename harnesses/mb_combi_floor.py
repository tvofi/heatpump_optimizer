"""mb_combi_floor -- store-bounds on a combi store (buffer acting as the DHW store) under draws.

Metric: the lowest store temperature minus the cold-water floor, K:
  margin = min_i T_store[i] - min(dhw_inlet_reference, buffer_room_temp)
where T_store is the dhw (== buffer) trajectory ThermalModel.simulate_trajectory_with_dhw returns
on a combi configuration (ThermalParameters.combi_tank_active True), zero pump power, a constant
nominal draw D kW (dhw_draw_rates), from a cold start T0. The separate tank has this floor in
store_step (thermal_model.py:2168: floor = min(inlet, ambient), booked as injected heat); a
violation is margin < -1e-9 K. Count key: temperatures the production walk returns.
Grid (operating points): layout {single-zone, two-zone} x store volume {100, 300, 750 L} x
draw D {2, 10, 30, 60, 120 kW} x T0 {12, 20, 45 C}, 24 h at dt 0.25 h, inlet 10 C, tank room 15 C.
PERTURBATION (--perturb): the combi branch is routed through the separate tank's floor in memory:
ThermalModel.simulate_step is wrapped so that, on a combi model, the returned buffer temperature
is raised to min(inlet, buffer_room_temp) when below it (the store_step floor rule). Violations
must fall to 0.
NULL CONTROL: the same grid with combi off (separate DHW tank, store_step): 0 violations.
Command (repo root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/mb_combi_floor.py [--perturb]
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: 4-core linux sandbox, Python 3.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import dataclasses  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402

import mb_common as c  # noqa: E402,F401  (path setup)
import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

TOL = 1e-9
_STEP = tm.ThermalModel.simulate_step


def floored_step(self, state, *a, **k):
    out = _STEP(self, state, *a, **k)
    p = self.params
    if p.combi_tank_active:
        fl = min(p.dhw_inlet_reference, p.buffer_room_temp)
        if out.buffer_tank_temperature < fl:
            out = dataclasses.replace(out, buffer_tank_temperature=fl)
    return out


def build(two_zone, vol, combi):
    b = golden.make(two_zone=two_zone, dhw=True, config_overrides={
        "mixing_valve_mode": "manual", "buffer_tank_volume": vol, "buffer_max_temperature": 70.0,
        "dhw_combi_tank_enabled": combi, "dhw_inlet_temperature": 10.0, "tank_room_temperature": 15.0,
    })
    return b


def main():
    perturb = "--perturb" in sys.argv
    if perturb:
        tm.ThermalModel.simulate_step = floored_step
    tot = {True: 0, False: 0}
    worst = {True: np.inf, False: np.inf}
    try:
        for combi in (True, False):
            for two_zone in (False, True):
                for vol in (100.0, 300.0, 750.0):
                    b = build(two_zone, vol, combi)
                    model = b["optimizer"].model
                    p = model.params
                    assert p.combi_tank_active == combi, (combi, p.combi_tank_active)
                    n = 96
                    w = tm.WeatherSeries(outdoor_temps=b["outdoor"][:n], wind_speeds=b["wind"][:n],
                                         precipitation=b["rain"][:n], solar_radiation=b["solar"][:n])
                    floor = min(p.dhw_inlet_reference, p.buffer_room_temp, p.tank_room_temp)
                    for D in (2.0, 10.0, 30.0, 60.0, 120.0):
                        for T0 in (12.0, 20.0, 45.0):
                            st = dataclasses.replace(b["state"], buffer_tank_temperature=T0, dhw_temperature=T0)
                            out = model.simulate_trajectory_with_dhw(
                                st, np.zeros(n), np.zeros(n), w, dt_hours=0.25,
                                dhw_draw_rates=np.full(n, D))
                            store = np.asarray(out[4], float)
                            m = float(np.min(store) - floor)
                            v = int(np.sum(store < floor - TOL)) + int(np.sum(~np.isfinite(store)))
                            tot[combi] += v
                            worst[combi] = min(worst[combi], m)
                            if combi and (v or D in (10.0, 120.0)) and T0 == 12.0:
                                print(f"RESULT combi_case two_zone={two_zone} vol={vol:.0f}L D={D}kW T0={T0} "
                                      f"floor={floor:.2f}C min_store={np.min(store):.4f}C violations={v}", flush=True)
    finally:
        tm.ThermalModel.simulate_step = _STEP
    print(f"RESULT combi_floor_violations={tot[True]}")
    print(f"RESULT combi_floor_min_margin={worst[True]:.4f} K")
    print(f"RESULT separate_tank_floor_violations={tot[False]}")
    print(f"RESULT separate_tank_floor_min_margin={worst[False]:.4f} K")
    c.tail()


if __name__ == "__main__":
    main()
