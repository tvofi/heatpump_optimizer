"""D2 round 12, step M2 carnot-band: the part-load derate takes the delivered COP below the resistive floor.

Metric: per climate, over the 96 steps of tests/profiles.py weather(climate),
  count of (step, store) cells at max electrical power where the delivered COP
  -- heat / draw as production returns it -- is below 1.0 - 1e-12, the
  resistive floor thermal_model.py:_cop_law states.  Seams counted:
    sim_dhw   thermal_model:dhw_charge_kw(model, tank, p_max, T) / p_max, tank in {45, 55, 65} C
    sim_space thermal_model:delivered_heat_kw(params, compute_cop(T), p_max) / p_max
    pub_dhw   heat_price:dhw_heat_cops(result, params, partload_factor), result.dhw_cop =
              compute_cop_dhw(T, tank), draw p_max (the coordinator's heat-price input)
    pub_price heat_price:heat_prices over pub_dhw: steps whose published heat
              price exceeds the step's positive electricity price
  Count key: the delivered value (heat/draw, the published COP), never the
  configured derate.  Derate d in {0 (null), 0.05, 0.10, 0.15} -- strings.json's
  "typical air-to-water units lose 0.05 to 0.15" -- and 0.30, house() pump 1..6 kW.
Command: PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_copcarnot_partload_floor.py
Expected at baseline 20d2f3a9 (exact counts, of 288 cells): winter_cold sim_dhw
  d0.05=15, d0.10=29, d0.15=56, d0.30=184 (pub_dhw equal; pub_price 15/28/56/183);
  sim_space 0 everywhere; every d=0 arm 0; every other climate 0.
Perturbations (one line each, on disk in a private worktree, reverted after):
  A thermal_model.py partload_factor's return -> np.maximum(1.0 - d*x, 1.0): every count -> 0.
  B thermal_model.py dhw_charge_kw's return -> float(max(cop*heat_per_cop_kw(...), dhw_power_kw)):
    sim_dhw -> 0, pub_dhw unchanged (two seams, one mechanism).
Machine: Intel Xeon 2.10GHz, 4 cores, numpy 2.5.5, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from datetime import datetime, timezone
from types import SimpleNamespace

import numpy as np

sys.path[:0] = ["tests/hastub", ".", "tests"]
from custom_components.heatpump_optimizer import heat_price  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, delivered_heat_kw, dhw_charge_kw, partload_factor)
import profiles  # noqa: E402

CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
TANKS = (45.0, 55.0, 65.0)
DERATES = (0.0, 0.05, 0.10, 0.15, 0.30)
TOL = 1e-12


def main():
    t0p, t0t = time.process_time(), time.thread_time()
    for climate in CLIMATES:
        T, _w, _r, _s = profiles.weather(climate, START)
        prices = list(profiles.prices("winter_typical", START)) if hasattr(profiles, "prices") else [1.0] * len(T)
        for d in DERATES:
            cfg = profiles.house(heat_pump_cop_partload_derate=d)
            p = ThermalParameters.from_config(cfg)
            assert abs(p.cop_partload_derate - d) < 1e-15
            m = ThermalModel(p)
            pmax = p.max_electrical_power
            sim_dhw = sim_space = pub_dhw = pub_price = 0
            worst = np.inf
            for tank in TANKS:
                eff = np.array([dhw_charge_kw(m, tank, pmax, float(t)) / pmax for t in T])
                sim_dhw += int((eff < 1 - TOL).sum())
                worst = min(worst, float(eff.min()))
                res = SimpleNamespace(dhw_cop=[m.compute_cop_dhw(float(t), tank) for t in T],
                                      dhw_power_schedule=[pmax] * len(T), prices=prices)
                pub = heat_price.dhw_heat_cops(res, p, partload_factor)
                pub_dhw += sum(1 for c in pub if c < 1 - TOL)
                hp = heat_price.heat_prices(prices, pub, len(T), False)
                pub_price += sum(1 for e, h in zip(prices, hp) if h is not None and e > 0 and h > e + 1e-3)
            sp = np.array([float(delivered_heat_kw(p, m.compute_cop(float(t)), pmax)) / pmax for t in T])
            sim_space = int((sp < 1 - TOL).sum())
            tag = f"[{climate}]_d{d}"
            print(f"RESULT sim_dhw{tag}={sim_dhw} count  (of {len(T) * len(TANKS)}; min delivered COP {worst:.6f})")
            print(f"RESULT sim_space{tag}={sim_space} count  (min {float(sp.min()):.6f})")
            print(f"RESULT pub_dhw{tag}={pub_dhw} count")
            print(f"RESULT pub_price{tag}={pub_price} count")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        sw = "0"
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
