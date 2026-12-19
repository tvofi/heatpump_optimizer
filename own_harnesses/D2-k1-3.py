"""V2 own harness for D2-k1-3 (combi store falls below the cold-water floor).

Metric (own): deficit_kWh = sum over steps of C_store * max(0, floor - T_store[i]),
floor = min(dhw_inlet_reference, buffer_room_temp), C_store = DhwStore.capacity_kwh_per_c,
on the combi trajectory ThermalModel.simulate_trajectory_with_dhw returns (dhw == buffer),
zero pump power, constant nominal draw, 24 h at dt 0.25 h; plus the count of steps below floor
and the tap temperature (DhwStore.tap_temp_for_store) minimum.
Grid: realistic arm {1z,2z} x {300,500,750 L} x {5,15,25 kW} x T0 {15,30 C}; stress arm
{1z,2z} x 100 L x {2,30 kW} x T0 12 C.
Arms:  base  -- production.
       floorclamp -- the finder's perturbation re-implemented: simulate_step output buffer
                     raised to the floor on combi.
       exocap -- causal test of seam (a): combi_dhw_net_kw bounded below by the heat held
                 above the floor per outer step, -C*(T-floor)/dt; what remains is seam (b).
Run from WT: PYTHONPATH=tests/hastub python3 SCR/own/D2-k1-3.py
"""
import dataclasses
import os
import sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

STEP = tm.ThermalModel.simulate_step
NET = tm.combi_dhw_net_kw


def floorclamp(self, state, *a, **k):
    out = STEP(self, state, *a, **k)
    p = self.params
    fl = min(p.dhw_inlet_reference, p.buffer_room_temp)
    if p.combi_tank_active and out.buffer_tank_temperature < fl:
        out = dataclasses.replace(out, buffer_tank_temperature=fl)
    return out


def exocap(model, store, temp, *a, **k):
    net = NET(model, store, temp, *a, **k)
    fl = min(store.inlet_c, store.ambient_c)
    return max(net, -store.capacity_kwh_per_c * max(0.0, temp - fl) / 0.25)


def run(arm, two_zone, vol, D, T0):
    b = golden.make(two_zone=two_zone, dhw=True, config_overrides={
        "mixing_valve_mode": "manual", "buffer_tank_volume": vol, "buffer_max_temperature": 70.0,
        "dhw_combi_tank_enabled": True, "dhw_inlet_temperature": 10.0, "tank_room_temperature": 15.0})
    m = b["optimizer"].model
    p = m.params
    assert p.combi_tank_active
    store = p.dhw_store
    fl = min(p.dhw_inlet_reference, p.buffer_room_temp)
    n = 96
    w = tm.WeatherSeries(outdoor_temps=np.asarray(b["outdoor"])[:n])
    st = dataclasses.replace(b["state"], buffer_tank_temperature=T0, dhw_temperature=T0)
    if arm == "floorclamp":
        tm.ThermalModel.simulate_step = floorclamp
    if arm == "exocap":
        tm.combi_dhw_net_kw = exocap
    try:
        out = m.simulate_trajectory_with_dhw(st, np.zeros(n), np.zeros(n), w, dt_hours=0.25,
                                             dhw_draw_rates=np.full(n, D))
    finally:
        tm.ThermalModel.simulate_step = STEP
        tm.combi_dhw_net_kw = NET
    T = np.asarray(out[4], float)
    deficit = float(np.sum(store.capacity_kwh_per_c * np.maximum(0.0, fl - T)))
    cnt = int(np.sum(T < fl - 1e-9))
    return deficit, cnt, float(T.min()), float(store.tap_temp_for_store(T.min()))


grids = {
    "realistic": [(z, v, d, t) for z in (False, True) for v in (300.0, 500.0, 750.0)
                  for d in (5.0, 15.0, 25.0) for t in (15.0, 30.0)],
    "stress": [(z, 100.0, d, 12.0) for z in (False, True) for d in (2.0, 30.0)],
}
for arm in ("base", "floorclamp", "exocap"):
    for g, cells in grids.items():
        tot_def = tot_cnt = 0
        worst = (np.inf, None)
        for c in cells:
            dfc, cnt, tmin, tap = run(arm, *c)
            tot_def += dfc
            tot_cnt += cnt
            if tmin < worst[0]:
                worst = (tmin, c, tap)
            if g == "stress" or (arm == "base" and cnt):
                print(f"RESULT cell[{arm},{g}] 2z={c[0]} V={c[1]:g} D={c[2]:g} T0={c[3]:g} "
                      f"below={cnt} deficit={dfc:.4f}kWh min_store={tmin:.4f}C min_tap={tap:.4f}C")
        print(f"RESULT own[{arm},{g}] cells={len(cells)} steps_below_floor={tot_cnt} "
              f"deficit_kwh={tot_def:.4f} worst_min_store={worst[0]:.4f}C at {worst[1]}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
