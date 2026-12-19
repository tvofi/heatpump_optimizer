"""V2 own harness for D2-k1-1 (unplanned hot-water run under 1 K booked as space heat into the slab).

Metric (own): for one 15-minute unobserved interval, plan split space-only, a running draw P
of which a fraction f went to a hot-water run, the tank rises
rise = f*P*cop*dt / C_store (C_store = ThermalParameters.dhw_store.capacity_kwh_per_c);
production decides heat_energy.unplanned_charge(Attribution(1,0,False), rise) and then
draw_range.space_draw_kw(None, P, (1,0), shared=False, space_served=not detected).
misbooked_kWh_th = (booked_space_kw - (1-f)*P) * cop * dt where positive (hot-water heat put in
the slab), and slab_err_K = ThermalModel.simulate_step(booked) slab - simulate_step((1-f)*P) slab.
Grid: plant golden winter_single_dhw (no valve, separate tank) at dhw tank volumes
{150, 200, 300, 500 L}, P in {2, 4, 6} kW, f in {0.05..1.0}.
Arms: base (production, 1.0 K); perturbed (heat_energy.UNPLANNED_CHARGE_RISE_K = 0.25 in memory).
Run from WT: PYTHONPATH=tests/hastub python3 SCR/own/D2-k1-1.py
"""
import os
import sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import copy  # noqa: E402
import numpy as np  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import draw_range, heat_energy  # noqa: E402

DT = 0.25
FRACS = (0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0)


def sweep(threshold):
    heat_energy.UNPLANNED_CHARGE_RISE_K = threshold
    rows = []
    for vol in (150.0, 200.0, 300.0, 500.0):
        spec = golden.SCENARIOS["winter_single_dhw"]
        b = golden.make(**dict(spec, config_overrides=dict(spec.get("config_overrides") or {},
                                                            dhw_tank_volume=vol)))
        m = b["optimizer"].model
        p = m.params
        C = p.dhw_store.capacity_kwh_per_c
        out = float(b["outdoor"][0])
        cop = float(m.compute_cop(out))
        for P in (2.0, 4.0, 6.0):
            for f in FRACS:
                rise = f * P * cop * DT / C
                det = heat_energy.unplanned_charge(heat_energy.Attribution(1.0, 0.0, False), rise)
                booked = draw_range.space_draw_kw(None, P, (1.0, 0.0), shared=False, space_served=not det)
                true_space = (1.0 - f) * P
                mis = max(0.0, (booked - true_space) * cop * DT)
                s_b = m.simulate_step(copy.deepcopy(b["state"]), booked, out, dt_hours=DT).slab_temperature
                s_t = m.simulate_step(copy.deepcopy(b["state"]), true_space, out, dt_hours=DT).slab_temperature
                rows.append((vol, C, P, f, rise, det, mis, s_b - s_t))
    return rows


for arm, th in (("base", 1.0), ("perturbed", 0.25)):
    rows = sweep(th)
    leak = [r for r in rows if r[6] > 1e-12]
    drop = [r for r in rows if r[7] < -1e-9]
    print(f"RESULT own[{arm}] threshold={th}K leak_points={len(leak)}/{len(rows)} "
          f"leak_kwh_max={max((r[6] for r in rows), default=0):.4f} slab_err_max={max(r[7] for r in rows):.4f}K "
          f"drop_points={len(drop)} slab_err_min={min(r[7] for r in rows):.4f}K")
    for vol in (150.0, 200.0, 300.0, 500.0):
        sub = [r for r in rows if r[0] == vol]
        lk = [r for r in sub if r[6] > 1e-12]
        print(f"RESULT own[{arm},V={vol:g}] C={sub[0][1]:.3f}kWh/K hidden_kwh_cap={sub[0][1] * th:.3f} "
              f"leak_points={len(lk)}/{len(sub)} leak_kwh_max={max((r[6] for r in sub), default=0):.4f} "
              f"slab_err_max={max(r[7] for r in sub):.4f}K leak_frac_of_run=1.000" if lk else
              f"RESULT own[{arm},V={vol:g}] C={sub[0][1]:.3f}kWh/K leak_points=0/{len(sub)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
