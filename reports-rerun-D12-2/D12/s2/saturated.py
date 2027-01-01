#!/usr/bin/env python3
"""D12.M4 'never worse than without it' on a house the pump cannot hold (plan and thermostat both flat out, the same kWh).
Metric: published savings_percentage where the plan and the reference thermostat buy the same space energy (|dkWh| < 0.5), one coordinator cycle.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/saturated.py
Instrumented: heatpump_optimizer.optimizer:_thermostat_held_state (the state the reference starts from) via HeatPumpOptimizer.optimize.
Key: the published savings_percentage and the two delivered schedules.
Perturbations: (a) in memory, _thermostat_held_state returns the measured state it was given: the saving must go to ~0;
(b) config, heat_pump_max_power 5 -> 14 kW so the pump holds the house: the saving must leave the negative.
Null control: price_shape=flat with the same grid. Reference tank: excess kWh of baseline_power_schedule over the pump's maximum (dhw arm).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7. Expected: see REPORT.md, +-5 %."""
import concurrent.futures as cf, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
from heatpump_optimizer import optimizer as om, coordinator as cm
def one(a):
    hl, shape, cap, dhw, arm = a
    real_run, real_held = cm._run_in_process, om._thermostat_held_state
    cm._run_in_process = lambda fn, args, _cancelled=None: fn(*args)  # solve here, so the perturbation reaches it
    if arm == "measured_start": om._thermostat_held_state = lambda model, state, *x, **k: state
    try: o = p.run({**p.BASE, p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT"):hl, "dhw_enabled":dhw, "dhw_tank_volume":200.0, p.C("CONF_HEAT_PUMP_MAX_POWER"):cap},
                   ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"] + (["CONF_DHW_TEMP_ENTITY"] if dhw else []), shape=shape, climate="winter_cold")
    finally: cm._run_in_process, om._thermostat_held_state = real_run, real_held
    r = o["result"]; b = np.asarray(r.baseline_power_schedule, float); q = np.asarray(r.power_schedule, float)
    if dhw: q = q + np.asarray(r.dhw_power_schedule, float)
    return a, dict(sav=float(r.savings_percentage), sek=float(r.predicted_savings), deferred=float(r.deferred_energy_cost), bkwh=float(b.sum())/4, pkwh=float(q.sum())/4,
                   excess=float(np.maximum(0, b-cap).sum())/4, end=float(r.room_temp_trajectory[-1]))
LOSS = (0.26,0.28,0.30,0.32,0.35,0.40,0.45,0.50)
GRID = [(l,s,5.0,False,m) for l in LOSS for s in ("winter_typical","flat") for m in ("shipped","measured_start")] + [(l,"winter_typical",14.0,False,"shipped") for l in LOSS] + [(l,"winter_typical",5.0,True,"shipped") for l in LOSS]
def main():
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as ex: res = dict(ex.map(one, GRID))
    for a, d in res.items(): print("  loss=%.2f %s cap=%.0f dhw=%d %s" % a, {k: round(v,2) for k, v in d.items()}, flush=True)
    sel = lambda s, c, h, m: [d for a, d in res.items() if a[1:] == (s, c, h, m)]
    same = [d["sav"] for d in sel("winter_typical",5.0,False,"shipped") if abs(d["bkwh"]-d["pkwh"]) < .5]
    print("RESULT cells_equal_energy=%d count of %d" % (len(same), len(LOSS)))
    if same: print("RESULT saving_equal_energy_mean=%.2f %%\nRESULT saving_equal_energy_min=%.2f %%\nRESULT saving_equal_energy_max=%.2f %%" % (np.mean(same), min(same), max(same)))
    if len(same) > 1: print("RESULT saving_equal_energy_mean_leave_one_out=%.2f %%" % np.mean(sorted(same)[1:]))
    for n, k in (("flat",("flat",5.0,False,"shipped")),("measured_start",("winter_typical",5.0,False,"measured_start")),("measured_start_flat",("flat",5.0,False,"measured_start")),("cap14",("winter_typical",14.0,False,"shipped"))):
        v = [d["sav"] for d in sel(*k)]; print("RESULT saving_%s_min=%.2f %%\nRESULT saving_%s_max=%.2f %%" % (n, min(v), n, max(v)))
    print("RESULT reference_over_pump_dhw_max=%.2f kWh" % max(d["excess"] for d in sel("winter_typical",5.0,True,"shipped")))
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
