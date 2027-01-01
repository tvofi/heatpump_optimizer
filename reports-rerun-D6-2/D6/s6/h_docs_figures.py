#!/usr/bin/env python3
"""D6-s6 harness: the worked figures docs/how-it-works.md prints, recomputed at the baseline (non-finding evidence).

Metric: (1) cost and mean room temperature of scenario winter_single_no_dhw at the shipped comfort pull, twice and half of it (lines 164-172);
  (2) usable kWh the settlement credits for a 750 L buffer going 45 to 70 degC, under its own cap and under the slab's (line 278);
  (3) the two-zone slab cap when only the other floor's loss changes (line 272);
  (4) the mould-safe room floor at 52-53 % humidity, 1 to 5 degC outdoors, rooms of 20.5 to 22.5 degC (line 1129).
Key: HeatPumpOptimizer.optimize, optimizer._COMFORT_PULL, zone_solver.zone_caps, thermal_model.mold_safe_room_floor.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_docs_figures.py
Expected: pull_double_extra_share=17.8 +-1 %, pull_double_extra_k=0.30 +-0.05, pull_half_saves=0.0 +-0.1 SEK (the plateau),
  buffer_kwh=21.7 +-0.2, buffer_kwh_under_slab_cap=0.0, slab_cap_moved_by_other_floor=0.0, mold_floor_min/max cover 19.2 to 20.9.
Perturbation: --perturb makes twice the pull equal to the shipped one; pull_double_extra_share 0.0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
import numpy as np
import golden
from stress import solve_inputs
from heatpump_optimizer import const, optimizer, thermal_model, zone_solver
SHIPPED = optimizer._COMFORT_PULL


def solve(pull):
    optimizer._COMFORT_PULL = pull
    sc = golden.SCENARIOS["winter_single_no_dhw"]
    sc = sc() if callable(sc) else golden.make(**sc)
    r = sc["optimizer"].optimize(inputs=solve_inputs(
        initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"], wind_speeds=sc["wind"],
        precipitation=sc["rain"], solar_radiation=sc["solar"], start_time=golden.START))
    optimizer._COMFORT_PULL = SHIPPED
    return float(r.predicted_cost), float(np.mean(r.room_temp_trajectory))


factor = 1.0 if "--perturb" in sys.argv else 2.0
(base, warm), (dear, warmer), (half, _) = solve(SHIPPED), solve(SHIPPED * factor), solve(SHIPPED / 2)
print(f"INFO cost shipped {base:.2f} doubled {dear:.2f} halved {half:.2f}")
print(f"RESULT pull_double_extra_share={100 * (dear - base) / dear:.1f} %")
print(f"RESULT pull_double_extra_k={warmer - warm:.2f} K")
print(f"RESULT pull_half_saves={base - half:.2f} SEK")


def two_zone(**extra):
    p = thermal_model.ThermalParameters.from_config({
        "two_zone_mode": "on", "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 8.0, **extra})
    return p, zone_solver.zone_caps(p, 21.0, 0.0)["slab"]


p, slab = two_zone()
c = 750.0 * const.WATER_KG_PER_L * const.WATER_SPECIFIC_HEAT
credit = lambda cap: c * (min(70.0, cap) - min(45.0, cap))
print(f"RESULT buffer_kwh={credit(p.buffer_max_temp):.1f} kWh")
print(f"RESULT buffer_kwh_under_slab_cap={credit(slab):.1f} kWh")
print(f"RESULT slab_cap_moved_by_other_floor={two_zone(upper_floor_heat_loss=0.3)[1] - slab:.2f} K")
floors = [thermal_model.mold_safe_room_floor(t, rh, out, const.DEFAULT_THERMAL_BRIDGE_FRSI, const.MOLD_SURFACE_RH_LIMIT)
          for t in (20.5, 21.5, 22.5) for rh in (52.0, 53.0) for out in (1.0, 5.0)]
print(f"RESULT mold_floor_min={min(floors):.1f} degC")
print(f"RESULT mold_floor_max={max(floors):.1f} degC")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
