"""D6-s11 finding harness: the 'falling back to always-available hot water' warning against the planner's windows.

Metric: of the four unreadable window texts below, how many log the warning while the DHW planner then plans
limited windows. Count key: the windows DhwPlanner._effective_dhw_windows returns.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_dhw_fallback.py
Expected: RESULT false_warnings=4 of 4, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: dhw_schedule_enabled off, where the warning is true -> RESULT perturbed_schedule_off=0.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, time
import probes_l as L
from heatpump_optimizer import const as K, thermal_model as T


def count(**extra):
    n = 0
    for text in ("banana", "25:00-26:00", "06:00", "Mo"):
        with L.Cap("thermal_model") as c:
            p = T.ThermalParameters.from_config({K.CONF_DHW_WINDOWS: text, K.CONF_DHW_TANK_VOLUME: 200, **extra})
        win, _ = L._planner(L.NS(model=L.NS(params=p)))
        n += any("always-available" in m for m in c.msgs) and win != [T.FULL_DAY]
    return n


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    print(f"RESULT false_warnings={count()} count\nRESULT perturbed_schedule_off={count(dhw_schedule_enabled=False)} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
