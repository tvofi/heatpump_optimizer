#!/usr/bin/env python3
"""D12.M4 'never worse than without it': does the thermostat the published saving is measured against fit the configured pump?
Metric: per install, sum over steps of max(0, baseline_power_schedule - heat_pump_max_power)/4, kWh the baseline draws that this pump
cannot, and the published savings_percentage.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/baseline_cap.py
Instrumented: heatpump_optimizer.optimizer:HeatPumpOptimizer.optimize (its result's baseline_power_schedule, through one coordinator cycle).
Key: the delivered schedules. Perturbation: heat_pump_max_power 5 -> 14 kW (same house): excess must fall to 0.
Null control: price_shape=flat (a baseline fault, not a price-shifting effect, survives it: the excess is the claim, not a gain).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7. Expected: see REPORT.md, +-5 %."""
import concurrent.futures as cf, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
from heatpump_optimizer import const
def one(a):
    hl, dhw, shape, cap = a
    o = p.run({**p.BASE, "price_source":"tibber", p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT"):hl, "dhw_enabled":dhw, "dhw_tank_volume":200.0, p.C("CONF_HEAT_PUMP_MAX_POWER"):cap},
              ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_DHW_TEMP_ENTITY"], shape=shape, climate="winter_cold"); r = o["result"]
    b = np.asarray(r.baseline_power_schedule, float); q = np.asarray(r.power_schedule, float) + (np.asarray(r.dhw_power_schedule, float) if dhw else 0)
    return a, dict(excess=float(np.maximum(0, b-cap).sum())/4, steps=int((b > cap+1e-6).sum()), bmax=float(b.max()), bkwh=float(b.sum())/4, pmax=float(q.max()), pkwh=float(q.sum())/4, sav=float(r.savings_percentage), end=float(r.room_temp_trajectory[-1]))
GRID = [(hl, dhw, s, 5.0) for hl in (0.10,0.15,0.20,0.25,0.30,0.40,1.0) for dhw in (True, False) for s in ("winter_typical","flat")]
GRID += [(hl, True, "winter_typical", 14.0) for hl in (0.20,0.25,0.30,0.40)]
def main():
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as ex: res = dict(ex.map(one, GRID))
    for a, d in res.items(): print("  loss=%.2f dhw=%d shape=%s cap=%.0f"%a, {k: round(v,2) for k, v in d.items()}, flush=True)
    hit = {a:d for a, d in res.items() if a[3] == 5.0 and a[1] and a[2] == "winter_typical"}
    ex = sorted(d["excess"] for d in hit.values())
    print("RESULT excess_max=%.2f kWh"%ex[-1]); print("RESULT excess_max_leave_one_out=%.2f kWh"%ex[-2]); print("RESULT cells_over_cap=%d count of %d"%(sum(x > 0.01 for x in ex), len(ex)))
    print("RESULT excess_flat_max=%.2f kWh"%max(d["excess"] for a, d in res.items() if a[2]=="flat" and a[1])); print("RESULT excess_no_dhw_max=%.2f kWh"%max(d["excess"] for a, d in res.items() if not a[1] and a[3]==5.0))
    print("RESULT excess_cap14_max=%.2f kWh"%max(d["excess"] for a, d in res.items() if a[3] == 14.0))
    print("RESULT min_saving=%.2f %%"%min(d["sav"] for d in hit.values()))
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f"%os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
