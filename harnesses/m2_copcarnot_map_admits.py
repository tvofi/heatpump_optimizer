"""D2 round 12, step M2 carnot-band: the performance map's validation admits COPs above Carnot.

Metric: per climate, count of (step, supply) cells, step over the 96-step
  tests/profiles.py weather(climate) series and supply 35..65 C by 5 K, where
  the COP the plan prices through ThermalParameters.from_config ->
  cop_law.map_from_config -> ThermalModel.compute_cop_dhw exceeds
  COP_Carnot(supply, outdoor) = (S+273.15)/(S-T) by more than 1e-12, for
  (a) MAP_TYPO: docs/configuration.md's example map with one decimal slip,
      1.9 -> 9.1 at (-7 C, 55 C), and
  (b) MAP_DOC: the example as published (null control, must be 0).
  Also: share of the (outdoor -40..40 by 5 K) x (supply 20..80 by 5 K) cells
  where the admitted COP ceiling cop_law.MAP_COP_RANGE[1] exceeds Carnot.
  Count key: the COP compute_cop_dhw returns.
Command: PYTHONPATH=tests/hastub:. python3 dev/audit/rounds/round12/D2/m2_copcarnot_map_admits.py
Expected at baseline 20d2f3a9 (exact): see RESULT lines; MAP_DOC 0 in every climate.
Perturbation: one line added at the top of cop_law._grid_refusal refusing any
  cell above Carnot -> the typo map is refused, map_from_config returns None,
  every typo count -> 0 and admitted_ceiling_share unchanged (it reads the constant
  range; the refusal is what moves).
Machine: Intel Xeon 2.10GHz, 4 cores, numpy 2.5.5, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import time
from datetime import datetime, timezone

import numpy as np

sys.path[:0] = ["tests/hastub", ".", "tests"]
from custom_components.heatpump_optimizer import cop_law  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
import profiles  # noqa: E402

CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
MAP_DOC = "-15 -7 2 7\n35 2.3 2.8 3.4 4.1\n45 1.9 2.3 2.8 3.4\n55 1.6 1.9 2.3 2.7\n"
MAP_TYPO = "-15 -7 2 7\n35 2.3 2.8 3.4 4.1\n45 1.9 2.3 2.8 3.4\n55 1.6 9.1 2.3 2.7\n"
SUPPLIES = np.arange(35.0, 65.0 + 1e-9, 5.0)


def carnot(s, t):
    return (s + 273.15) / (s - t) if s > t else np.inf


def main():
    t0p, t0t = time.process_time(), time.thread_time()
    for tag, text in (("typo", MAP_TYPO), ("doc", MAP_DOC)):
        p = ThermalParameters.from_config(profiles.house(heat_pump_cop_map=text))
        print(f"RESULT map_{tag}_accepted={int(p.cop_map is not None)} bool")
        m = ThermalModel(p)
        for climate in CLIMATES:
            T, _w, _r, _s = profiles.weather(climate, START)
            n, eta_max = 0, 0.0
            for t in T:
                for s in SUPPLIES:
                    cop = m.compute_cop_dhw(float(t), float(s))
                    eta = cop / carnot(s, t)
                    eta_max = max(eta_max, eta)
                    n += int(eta > 1 + 1e-12)
            print(f"RESULT super_carnot_{tag}[{climate}]={n} count  (of {len(T) * len(SUPPLIES)}; eta_max {eta_max:.4f})")
    hi = cop_law.MAP_COP_RANGE[1]
    cells = [(o, s) for o in np.arange(-40.0, 40.0 + 1e-9, 5.0) for s in np.arange(20.0, 80.0 + 1e-9, 5.0)]
    share = sum(1 for o, s in cells if hi > carnot(s, o)) / len(cells)
    print(f"RESULT admitted_ceiling_share={share:.4f} ratio  (cells where COP {hi} is admitted above Carnot)")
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
